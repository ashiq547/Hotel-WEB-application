from fastapi import APIRouter, Body, Depends, Request
from pydantic import BaseModel
from typing import Literal

from audit import audit
from db import get_db
from security import account, fail, permit, require_admin, revoke_all, user_type
from services.records import existing

router = APIRouter(prefix='/api', tags=['Accounts'], dependencies=[Depends(require_admin)])


class RoleChange(BaseModel):
    role: Literal['User', 'Admin']


@router.get('/users')
def users(user=Depends(permit('user:read:all')), db=Depends(get_db, scope="function")):
    return {'users': db.query('''SELECT ua.User_Account_ID, ua.User_Type, ua.User_Ref_ID, ua.Role, ua.Banned,
      ua.Banned_At, ua.Ban_Reason, COALESCE(g.Full_Name, e.Full_Name) AS Name,
      COALESCE(g.Email, e.Email) AS Email FROM User_Account ua
      LEFT JOIN Guest g ON ua.User_Type = 'Guest' AND ua.User_Ref_ID = g.Guest_ID
      LEFT JOIN Employee e ON ua.User_Type = 'Employee' AND ua.User_Ref_ID = e.Employee_ID
      ORDER BY ua.User_Account_ID DESC''')}

def target(type, id, db):
    if type not in ('guest', 'employee'):
        fail(400, 'Invalid user type')
    typ = 'Guest' if type == 'guest' else 'Employee'
    row = existing(db, typ, id)
    account(db, typ, id, 'Admin' if typ == 'Employee' and row.get('Role') == 'Admin' else 'User')
    return typ, db.one('SELECT * FROM User_Account WHERE User_Type = ? AND User_Ref_ID = ? FOR UPDATE', [typ, id])

@router.put('/users/{type}/{id}/role')
def set_role(type: str, id: int, request: Request, body: RoleChange, user=Depends(permit('user:set:role')), db=Depends(get_db, scope="function")):
    role = body.role
    typ, a = target(type, id, db)
    if a['Banned'] and role == 'Admin':
        fail(400, 'Unban this account before assigning the admin role')
    if typ == user_type(user) and int(user['id']) == id:
        fail(403, 'You cannot change your own role')
    db.query('UPDATE User_Account SET Role = ? WHERE User_Type = ? AND User_Ref_ID = ?', [role, typ, id])
    revoke_all(db, typ, id)
    if typ == 'Employee':
        db.update('Employee', 'Employee_ID', id, {'Role': role})
    audit(db, request, 'role_change', user, f'{typ}:{id} -> {role}')
    return {'message': f'Role updated to {role}'}

@router.post('/users/{type}/{id}/ban')
def ban_user(type: str, id: int, request: Request, body: dict = Body(default={}), user=Depends(permit('user:ban')), db=Depends(get_db, scope="function")):
    reason = body.get('reason')
    if not isinstance(reason, str) or not 1 <= len(reason.strip()) <= 200:
        fail(400, 'A reason of 1-200 characters is required')
    typ, a = target(type, id, db)
    if a['Role'] == 'Admin':
        fail(403, 'An admin cannot ban another admin')
    if a['Banned']:
        fail(409, 'User is already banned')
    db.query('UPDATE User_Account SET Banned = 1, Banned_At = NOW(), Ban_Reason = ?, Banned_By = ? WHERE User_Type = ? AND User_Ref_ID = ?', [body.get('reason'), user['id'], typ, id])
    revoke_all(db, typ, id)
    audit(db, request, 'ban', user, f'{typ}:{id} {reason}')
    return {'message': 'User banned'}

@router.post('/users/{type}/{id}/unban')
def unban_user(type: str, id: int, request: Request, user=Depends(permit('user:unban')), db=Depends(get_db, scope="function"), body: dict = Body(default={})):
    typ, a = target(type, id, db)
    if not a['Banned']:
        fail(409, 'User is not banned')
    db.query('UPDATE User_Account SET Banned = 0, Banned_At = NULL, Ban_Reason = NULL, Banned_By = NULL WHERE User_Type = ? AND User_Ref_ID = ?', [typ, id])
    reason = body.get('reason', 'Account restored')
    if not isinstance(reason, str) or not 1 <= len(reason.strip()) <= 200:
        fail(400, 'A reason of 1-200 characters is required')
    audit(db, request, 'unban', user, f'{typ}:{id} {reason}')
    return {'message': 'User unbanned'}
