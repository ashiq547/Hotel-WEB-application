"""JWT, bcrypt, authoritative roles and compatible session tables."""
import hashlib
import hmac
import os
import re
import secrets
import threading
from datetime import datetime, timedelta, timezone
import bcrypt
import jwt
from fastapi import Depends, HTTPException, Request
from db import get_db

PRODUCTION = os.getenv('NODE_ENV') == 'production' or os.getenv('VERCEL_ENV') in ('production', 'preview')
SECRET = os.getenv('JWT_SECRET')
PEPPER = os.getenv('PEPPER')
if PRODUCTION and (len(SECRET or '') < 32 or len(PEPPER or '') < 32 or SECRET == PEPPER):
    raise RuntimeError('Configure distinct JWT_SECRET and PEPPER values of at least 32 characters')
SECRET = SECRET or secrets.token_hex(32)
PEPPER = PEPPER or SECRET
LEGACY_PEPPER = os.getenv('LEGACY_PEPPER') or PEPPER
COOKIE = 'hms_refresh'

def fail(status, message):
    raise HTTPException(status, message)

def password_input(plain):
    return hmac.new(PEPPER.encode(), plain.encode(), hashlib.sha256).hexdigest().encode()

def hash_password(plain):
    return 'v2:' + bcrypt.hashpw(password_input(plain), bcrypt.gensalt(int(os.getenv('BCRYPT_ROUNDS', '10')))).decode()

def verify_password(plain, stored):
    if not isinstance(plain, str) or not stored:
        return False
    try:
        if stored.startswith('v2:'):
            return bcrypt.checkpw(password_input(plain), stored[3:].encode())
        if re.match(r'^\$2[aby]\$', stored):
            return bcrypt.checkpw((plain + LEGACY_PEPPER).encode()[:72], stored.encode())
    except ValueError:
        return False
    return False

def validate_password(value):
    if not isinstance(value, str) or not 8 <= len(value) <= 128 or not any(c.isalpha() for c in value) or not any(c.isdigit() for c in value):
        fail(400, 'Password must contain 8-128 characters, including a letter and a number')

def token(user):
    ttl = os.getenv('JWT_EXPIRES_IN', '15m')
    match = re.fullmatch(r'(\d+)([smhd]?)', ttl)
    if not match:
        raise RuntimeError('JWT_EXPIRES_IN must be seconds or a duration such as 15m')
    seconds = int(match[1]) * {'': 1, 's': 1, 'm': 60, 'h': 3600, 'd': 86400}[match[2]]
    now = datetime.now(timezone.utc)
    return jwt.encode({**user, 'iat': now, 'exp': now + timedelta(seconds=max(1, min(seconds, 900)))}, SECRET, algorithm='HS256')

_tables_ready = False
_members_ready = False
_schema_lock = threading.RLock()

def ensure_tables(db):
    global _tables_ready
    with _schema_lock:
        if _tables_ready:
            return
        _create_tables(db)
        _tables_ready = True

def _create_tables(db):
    db.query('''CREATE TABLE IF NOT EXISTS User_Account (
      User_Account_ID INT AUTO_INCREMENT PRIMARY KEY, User_Type VARCHAR(20) NOT NULL,
      User_Ref_ID INT NOT NULL, Role VARCHAR(30) NOT NULL DEFAULT 'User', Banned TINYINT(1) NOT NULL DEFAULT 0,
      Banned_At DATETIME NULL, Ban_Reason VARCHAR(255) NULL, Banned_By INT NULL, Created_At TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
      UNIQUE KEY uniq_account (User_Type, User_Ref_ID)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''')
    db.query('''CREATE TABLE IF NOT EXISTS Refresh_Token (
      Token_ID INT AUTO_INCREMENT PRIMARY KEY, User_Type VARCHAR(20) NOT NULL, User_ID INT NOT NULL,
      Token_Hash CHAR(64) NOT NULL UNIQUE, User_Agent VARCHAR(255), IP_Address VARCHAR(64),
      Created_At TIMESTAMP DEFAULT CURRENT_TIMESTAMP, Last_Used_At TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      Expires_At DATETIME NOT NULL, Revoked_At DATETIME NULL, Replaced_By CHAR(64) NULL,
      INDEX idx_user (User_Type, User_ID), INDEX idx_hash (Token_Hash)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''')

def ensure_members(db):
    global _members_ready
    with _schema_lock:
        if _members_ready:
            return
        _create_members(db)
        _members_ready = True

def _create_members(db):
    db.query('''CREATE TABLE IF NOT EXISTS Hotel_Member (
      Member_ID INT AUTO_INCREMENT PRIMARY KEY, Hotel_ID INT NOT NULL, Employee_ID INT NOT NULL,
      Member_Role VARCHAR(30) NOT NULL DEFAULT 'Member', Added_By INT NULL,
      Added_At TIMESTAMP DEFAULT CURRENT_TIMESTAMP, UNIQUE KEY uniq_member (Hotel_ID, Employee_ID)
      ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''')

def user_type(user):
    return user['type']

def account(db, typ, ident, default=None):
    ensure_tables(db)
    if default:
        db.query('INSERT IGNORE INTO User_Account (User_Type, User_Ref_ID, Role, Created_At) VALUES (?, ?, ?, NOW())', [typ, ident, default])
    return db.one('SELECT * FROM User_Account WHERE User_Type = ? AND User_Ref_ID = ?', [typ, ident])

import json
from pathlib import Path
ROLES = json.loads(Path(__file__).with_name('permissions.json').read_text())

def decode_access(raw):
    try:
        user = jwt.decode(raw, SECRET, algorithms=['HS256'], options={'require': ['exp', 'iat', 'id', 'role', 'sid']})
        if type(user['id']) is not int or type(user['sid']) is not int or user.get('type') not in ('Guest', 'Employee'):
            return None
        return user
    except (jwt.PyJWTError, ValueError):
        return None

def require_access_token(request: Request):
    auth = request.headers.get('authorization', '')
    if not auth.startswith('Bearer ') or not auth[7:].strip():
        fail(401, 'Access token required')
    user = decode_access(auth[7:].strip())
    if not user:
        fail(401, 'Invalid, tampered or expired token')
    return user

def current_user(user=Depends(require_access_token), db=Depends(get_db, scope="function")):
    typ = user_type(user)
    row = account(db, typ, user['id'])
    if row and row['Banned']:
        fail(403, 'Your account is banned')
    if not row or not db.one('''SELECT Token_ID FROM Refresh_Token WHERE Token_ID = ?
        AND User_Type = ? AND User_ID = ? AND Revoked_At IS NULL AND Expires_At > NOW()''',
        [user['sid'], typ, user['id']]):
        fail(401, 'Session revoked or expired')
    user['role'] = row['Role']
    return user

def permissions_for(user):
    granted = ROLES.get(user['role'], [])
    if user['role'] == 'User' and user_type(user) == 'Employee':
        return [p for p in granted if p.startswith(('profile:', 'session:'))]
    return granted

def require_admin(user=Depends(current_user)):
    # current_user reloads the account role from MySQL on each request.
    if user['role'] != 'Admin':
        fail(403, 'Administrator access required')
    return user


def permit(*permissions):
    def check(user=Depends(current_user)):
        granted = permissions_for(user)
        if not set(permissions).intersection(granted):
            fail(403, 'Access forbidden: insufficient permissions')
        return user
    return check

def own(user, ident, label='Not found'):
    if user['role'] == 'User' and (user_type(user) != 'Guest' or str(user['id']) != str(ident)):
        fail(404, label)

def hotel_guard(db, user, hotel_id, manager=False):
    if user['role'] == 'Admin':
        return
    if user_type(user) != 'Employee':
        fail(403, 'Staff access required')
    ensure_members(db)
    row = db.one('SELECT Member_Role FROM Hotel_Member WHERE Hotel_ID = ? AND Employee_ID = ?', [hotel_id, user['id']])
    if not row:
        fail(404, 'Hotel not found')
    if manager and row['Member_Role'] != 'Manager':
        fail(403, 'Only the hotel owner or a manager-member can perform this action')

def digest(raw):
    return hashlib.sha256(raw.encode()).hexdigest()

def new_session(db, typ, ident, request, response, session_id=None, expires_at=None):
    ensure_tables(db)
    raw = secrets.token_hex(32)
    expires = datetime.now(timezone.utc) + timedelta(days=int(os.getenv('REFRESH_TTL_DAYS', '7')))
    if expires_at is not None:
        expires = expires_at.replace(tzinfo=timezone.utc)
    if session_id is None:
        session_id = db.insert('Refresh_Token', {'User_Type': typ, 'User_ID': ident, 'Token_Hash': digest(raw),
          'User_Agent': request.headers.get('user-agent', '')[:255], 'IP_Address': (request.client.host if request.client else '')[:64],
          'Expires_At': expires.replace(tzinfo=None)})
    else:
        db.query('UPDATE Refresh_Token SET Token_Hash = ?, Last_Used_At = NOW() WHERE Token_ID = ?', [digest(raw), session_id])
    response.set_cookie(COOKIE, raw, expires=expires, httponly=True, secure=PRODUCTION, samesite='lax', path='/api/auth')
    return session_id

def clear_cookie(response):
    response.delete_cookie(COOKIE, path='/api/auth')

def revoke_all(db, typ, ident):
    ensure_tables(db)
    return db.query('UPDATE Refresh_Token SET Revoked_At = NOW() WHERE User_Type = ? AND User_ID = ? AND Revoked_At IS NULL', [typ, ident])['affectedRows']
