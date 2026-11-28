from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field, PositiveInt
from typing import Literal

from audit import audit
from db import get_db
from security import fail, permit


router = APIRouter(prefix='/api/booking-groups', tags=['Booking groups'])
booking_user = permit('booking-group:use')
member_actions = {
    'viewer': {'read'},
    'creator': {'read', 'create'},
    'editor': {'read', 'create', 'update'},
    'coordinator': {'read', 'create', 'update', 'assign'},
}


class GroupInput(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class MemberInput(BaseModel):
    permission: Literal['viewer', 'creator', 'editor', 'coordinator']


class Assignment(BaseModel):
    guestId: PositiveInt | None = None


def group_guard(db, user, group_id, action, lock=False):
    row = db.one('''SELECT g.*, m.Permission FROM Booking_Group g
        LEFT JOIN Booking_Member m ON m.Group_ID = g.Group_ID AND m.Guest_ID = ?
        WHERE g.Group_ID = ?''' + (' FOR UPDATE' if lock else ''), [user['id'], group_id])
    if not row or (row['Owner_ID'] != user['id'] and not row['Permission']):
        fail(404, 'Booking group not found')
    if row['Owner_ID'] != user['id'] and action not in member_actions[row['Permission']]:
        fail(403, 'Your booking group permissions do not allow this action')
    return row


def group_name(body):
    if not body.name.strip():
        fail(400, 'Group name is required')
    return body.name.strip()


@router.get('')
def groups(user=Depends(booking_user), db=Depends(get_db, scope='function')):
    return db.query('''SELECT g.*, m.Permission FROM Booking_Group g
        LEFT JOIN Booking_Member m ON m.Group_ID = g.Group_ID AND m.Guest_ID = ?
        WHERE g.Owner_ID = ? OR m.Guest_ID IS NOT NULL ORDER BY g.Group_ID DESC''',
        [user['id'], user['id']])


@router.post('', status_code=201)
def create_group(body: GroupInput, user=Depends(booking_user), db=Depends(get_db, scope='function')):
    return {'Group_ID': db.insert('Booking_Group', {'Name': group_name(body), 'Owner_ID': user['id']})}


@router.get('/{id}')
def group(id: int, user=Depends(booking_user), db=Depends(get_db, scope='function')):
    row = group_guard(db, user, id, 'read')
    return {**row, 'members': db.query('''SELECT m.Guest_ID, m.Permission, g.Full_Name
        FROM Booking_Member m JOIN Guest g ON g.Guest_ID = m.Guest_ID WHERE m.Group_ID = ?''', [id]),
        'reservations': db.query('''SELECT r.Reservation_ID, r.Room_ID, r.Guest_ID, r.Check_In_Date,
            r.Check_Out_Date, r.Reservation_Status, s.Assignee_ID FROM Shared_Reservation s
            JOIN Reservation r ON r.Reservation_ID = s.Reservation_ID WHERE s.Group_ID = ?''', [id])}


@router.put('/{id}')
def rename_group(id: int, body: GroupInput, user=Depends(booking_user), db=Depends(get_db, scope='function')):
    group_guard(db, user, id, 'manage', lock=True)
    db.update('Booking_Group', 'Group_ID', id, {'Name': group_name(body)})
    return {'message': 'Group renamed'}


@router.delete('/{id}')
def delete_group(id: int, request: Request, user=Depends(booking_user), db=Depends(get_db, scope='function')):
    group_guard(db, user, id, 'manage', lock=True)
    db.query('DELETE FROM Booking_Group WHERE Group_ID = ?', [id])
    audit(db, request, 'delete_group', user, str(id))
    return {'message': 'Group deleted'}


@router.put('/{id}/members/{guest_id}')
def set_member(id: int, guest_id: PositiveInt, body: MemberInput, user=Depends(booking_user), db=Depends(get_db, scope='function')):
    row = group_guard(db, user, id, 'manage', lock=True)
    if guest_id == row['Owner_ID']:
        fail(400, 'The owner already has full permissions')
    if not db.one('SELECT Guest_ID FROM Guest WHERE Guest_ID = ?', [guest_id]):
        fail(404, 'Guest not found')
    db.query('''INSERT INTO Booking_Member (Group_ID, Guest_ID, Permission) VALUES (?, ?, ?)
        ON DUPLICATE KEY UPDATE Permission = VALUES(Permission)''', [id, guest_id, body.permission])
    return {'message': 'Membership saved'}


@router.delete('/{id}/members/{guest_id}')
def remove_member(id: int, guest_id: PositiveInt, user=Depends(booking_user), db=Depends(get_db, scope='function')):
    group_guard(db, user, id, 'manage', lock=True)
    db.query('UPDATE Shared_Reservation SET Assignee_ID = NULL WHERE Group_ID = ? AND Assignee_ID = ?', [id, guest_id])
    db.query('DELETE FROM Booking_Member WHERE Group_ID = ? AND Guest_ID = ?', [id, guest_id])
    return {'message': 'Membership removed'}


@router.put('/{id}/reservations/{reservation_id}/assignee')
def assign(id: int, reservation_id: PositiveInt, body: Assignment, user=Depends(booking_user), db=Depends(get_db, scope='function')):
    row = group_guard(db, user, id, 'assign', lock=True)
    if not db.one('SELECT Reservation_ID FROM Shared_Reservation WHERE Reservation_ID = ? AND Group_ID = ?', [reservation_id, id]):
        fail(404, 'Shared reservation not found')
    if body.guestId and body.guestId != row['Owner_ID'] and not db.one(
        'SELECT Guest_ID FROM Booking_Member WHERE Group_ID = ? AND Guest_ID = ?', [id, body.guestId]
    ):
        fail(400, 'Assignee must be a group member')
    db.update('Shared_Reservation', 'Reservation_ID', reservation_id, {'Assignee_ID': body.guestId})
    return {'message': 'Assignment saved'}
