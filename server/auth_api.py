from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Request, Response, Body
from fastapi.responses import JSONResponse
from db import get_db
from security import (account, current_user, permit, user_type, fail, hash_password,
                      verify_password, token, new_session, clear_cookie, revoke_all, digest, COOKIE, ensure_tables, validate_password, decode_access)
from audit import audit, rate_limited

router = APIRouter(prefix='/api/auth', tags=['Authentication'])

def public_user(db, typ, row):
    ident = row[typ + '_ID']
    a = account(db, typ, ident, 'Admin' if typ == 'Employee' and row.get('Role') == 'Admin' else 'User')
    if a and a['Banned']:
        fail(403, 'Your account is banned')
    role = a['Role'] if a else 'User'
    return {'id': ident, 'role': role, 'type': typ, 'name': row['Full_Name'],
            'username': (row.get('Email') or row.get('Phone_Number')) if typ == 'Guest' else (row.get('Username') or row.get('Email'))}

def login_impl(body, request, response, db, typ):
    key = 'emailOrUsername' if typ == 'Guest' else 'username'
    if not isinstance(body.get(key), str) or not 1 <= len(body[key].strip()) <= 254 or not isinstance(body.get('password'), str) or not 1 <= len(body['password']) <= 128:
        fail(400, 'Email ID / Username and Password are required' if typ == 'Guest' else 'Username and password are required')
    username = str(body[key]).strip()
    if rate_limited(db, request, 'failed_login', username):
        fail(429, 'Too many failed attempts. Try again in 15 minutes.')
    columns = ['Email', 'Phone_Number', 'Username'] if typ == 'Guest' else ['Username', 'Email']
    row = db.one(f'SELECT * FROM {typ} WHERE ' + ' OR '.join(f'LOWER({c}) = LOWER(?)' for c in columns), [username] * len(columns))
    if not row or not verify_password(body['password'], row.get('Password')):
        audit(db, request, 'failed_login', {'type': typ, 'id': row[typ + '_ID']} if row else None, username.lower())
        return JSONResponse({'error': 'Invalid credentials'}, status_code=401)
    user = public_user(db, typ, row)
    if not row['Password'].startswith('v2:'):
        db.update(typ, typ + '_ID', user['id'], {'Password': hash_password(body['password'])})
    session_id = new_session(db, typ, user['id'], request, response)
    audit(db, request, 'login', user)
    return {'message': 'Login successful', 'token': token({**user, 'sid': session_id}), 'user': user}

@router.post('/login')
def login(request: Request, response: Response, body: dict = Body(...), db=Depends(get_db, scope="function")):
    return login_impl(body, request, response, db, 'Employee')

@router.post('/guest-login')
def guest_login(request: Request, response: Response, body: dict = Body(...), db=Depends(get_db, scope="function")):
    return login_impl(body, request, response, db, 'Guest')

@router.post('/refresh')
def refresh(request: Request, response: Response, db=Depends(get_db, scope="function")):
    raw = request.cookies.get(COOKIE)
    ensure_tables(db)
    row = db.one('SELECT * FROM Refresh_Token WHERE Token_Hash = ? FOR UPDATE', [digest(raw)]) if raw else None
    if not row or row['Revoked_At'] or row['Expires_At'] <= datetime.now(timezone.utc).replace(tzinfo=None):
        result = JSONResponse({'error': 'Invalid or expired session'}, status_code=401)
        clear_cookie(result)
        return result
    typ = row['User_Type']
    u = db.one(f'SELECT * FROM {typ} WHERE {typ}_ID = ?', [row['User_ID']])
    if not u:
        db.query('UPDATE Refresh_Token SET Revoked_At = NOW() WHERE Token_ID = ?', [row['Token_ID']])
        result = JSONResponse({'error': 'Account no longer exists'}, status_code=401)
        clear_cookie(result)
        return result
    a = account(db, typ, row['User_ID'])
    if a and a['Banned']:
        revoke_all(db, typ, row['User_ID'])
        result = JSONResponse({'error': 'Your account is banned'}, status_code=403)
        clear_cookie(result)
        return result
    user = public_user(db, typ, u)
    session_id = new_session(db, typ, row['User_ID'], request, response, row['Token_ID'], row['Expires_At'])
    return {'token': token({**user, 'sid': session_id}), 'user': user}

@router.post('/logout')
def logout(request: Request, response: Response, db=Depends(get_db, scope="function")):
    raw = request.cookies.get(COOKIE)
    if raw:
        ensure_tables(db)
        row = db.one('SELECT * FROM Refresh_Token WHERE Token_Hash = ? FOR UPDATE', [digest(raw)])
        if row and not row['Revoked_At']:
            db.query('UPDATE Refresh_Token SET Revoked_At = NOW() WHERE Token_ID = ?', [row['Token_ID']])
            audit(db, request, 'logout', {'id': row['User_ID'], 'type': row['User_Type']})
    auth = request.headers.get('authorization', '')
    actor = decode_access(auth[7:]) if auth.startswith('Bearer ') else None
    if actor:
        revoked = db.query('''UPDATE Refresh_Token SET Revoked_At = NOW() WHERE Token_ID = ?
            AND User_Type = ? AND User_ID = ? AND Revoked_At IS NULL''', [actor['sid'], user_type(actor), actor['id']])
        if revoked['affectedRows']:
            audit(db, request, 'logout', actor)
    clear_cookie(response)
    return {'message': 'Logged out successfully'}

@router.get('/me')
def me(user=Depends(current_user)):
    return {'user': user}

def image_columns(db):
    for table in ('Employee', 'Guest'):
        if not db.one(f"SHOW COLUMNS FROM {table} LIKE 'Profile_Image'"):
            db.query(f'ALTER TABLE {table} ADD COLUMN Profile_Image LONGTEXT')

@router.get('/profile/{id}')
def profile(id: int, user=Depends(current_user), db=Depends(get_db, scope="function")):
    if id != user["id"]:
        fail(404, "Profile not found")
    typ = user_type(user)
    image_columns(db)
    row = db.one(f'SELECT * FROM {typ} WHERE {typ}_ID = ?', [id])
    if not row:
        return {'profile': None}
    row.pop('Password', None)
    return {'profile': {**row, 'id': id, 'name': row['Full_Name'], 'role': user['role'],
                       'phone': row.get('Phone_Number'), 'joined': row.get('Registration_Date', row.get('Joining_Date')),
                       'identification': row.get('Identification_Number')}}

def self_target(body, user):
    if str(body.get('id')) != str(user['id']):
        fail(403, 'You can only update your own account')
    typ = user_type(user)
    return typ

@router.post('/update-profile')
def update_profile(body: dict = Body(...), user=Depends(current_user), db=Depends(get_db, scope="function")):
    typ = self_target(body, user)
    if not body.get('name') and 'image' not in body:
        fail(400, 'Nothing to update')
    values = {}
    if 'name' in body:
        name = body['name']
        if not isinstance(name, str) or not 1 <= len(name.strip()) <= 100:
            fail(400, 'Name must contain 1-100 characters')
        values['Full_Name'] = name.strip()
    if 'image' in body:
        if body['image'] and (not isinstance(body['image'], str) or len(body['image']) > 3000000 or not body['image'].startswith(('data:image/jpeg;base64,', 'data:image/png;base64,', 'data:image/webp;base64,', 'data:image/gif;base64,'))):
            fail(400, 'Image is too large. Please use an image under ~2MB.')
        image_columns(db)
        values['Profile_Image'] = body['image'] or None
    db.update(typ, typ + '_ID', user['id'], values)
    return {'message': 'Profile updated successfully'}

@router.post('/change-password')
def change_password(request: Request, response: Response, body: dict = Body(...), user=Depends(current_user), db=Depends(get_db, scope="function")):
    typ = self_target(body, user)
    old, new = body.get('oldPassword'), body.get('newPassword')
    validate_password(new)
    key = f"{typ}:{user['id']}"
    if rate_limited(db, request, 'failed_password_change', key):
        fail(429, 'Too many failed attempts. Try again in 15 minutes.')
    row = db.one(f'SELECT Password FROM {typ} WHERE {typ}_ID = ? FOR UPDATE', [user['id']])
    if not row or not verify_password(old, row['Password']):
        audit(db, request, 'failed_password_change', user, key)
        return JSONResponse({'error': 'Current password is incorrect'}, status_code=400)
    if new == old:
        fail(400, 'New password must be different from the current password')
    audit(db, request, 'password_change', user)
    db.update(typ, typ + '_ID', user['id'], {'Password': hash_password(new)})
    count = revoke_all(db, typ, user['id'])
    clear_cookie(response)
    return {'message': 'Password updated successfully. Please log in again.', 'sessionsRevoked': count}

@router.get('/sessions')
def sessions(request: Request, user=Depends(permit('session:read:self')), db=Depends(get_db, scope="function")):
    rows = db.query('SELECT * FROM Refresh_Token WHERE User_Type = ? AND User_ID = ? AND Revoked_At IS NULL AND Expires_At > NOW() ORDER BY Token_ID DESC', [user_type(user), user['id']])
    return {'sessions': [{'id': r['Token_ID'], 'device': r['User_Agent'], 'ip': r['IP_Address'],
      'created': r['Created_At'], 'lastUsed': r['Last_Used_At'], 'expires': r['Expires_At'],
      'current': r['Token_ID'] == user.get('sid')} for r in rows]}

@router.delete('/sessions/{id}')
def revoke_session(id: int, request: Request, response: Response, user=Depends(permit('session:revoke:self')), db=Depends(get_db, scope="function")):
    row = db.one('SELECT * FROM Refresh_Token WHERE Token_ID = ? AND User_Type = ? AND User_ID = ? AND Revoked_At IS NULL', [id, user_type(user), user['id']])
    if not row:
        fail(404, 'Session not found or already revoked')
    db.query('UPDATE Refresh_Token SET Revoked_At = NOW() WHERE Token_ID = ?', [id])
    if request.cookies.get(COOKIE) and digest(request.cookies[COOKIE]) == row['Token_Hash']:
        clear_cookie(response)
    return {'message': 'Session revoked'}

@router.post('/sessions/revoke-all')
def revoke_everywhere(response: Response, user=Depends(permit('session:revoke:self')), db=Depends(get_db, scope="function")):
    count = revoke_all(db, user_type(user), user['id'])
    clear_cookie(response)
    return {'message': f'Revoked {count} session(s)'}
