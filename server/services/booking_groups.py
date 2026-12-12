from security import fail

member_actions = {
    'viewer': {'read'},
    'creator': {'read', 'create'},
    'editor': {'read', 'create', 'update'},
    'coordinator': {'read', 'create', 'update', 'assign'},
}


def group_guard(db, user, group_id, action, lock=False):
    row = db.one('''SELECT g.*, m.Permission FROM Booking_Group g
        LEFT JOIN Booking_Member m ON m.Group_ID = g.Group_ID AND m.Guest_ID = ?
        WHERE g.Group_ID = ?''' + (' FOR UPDATE' if lock else ''), [user['id'], group_id])
    if not row:
        fail(404, 'Booking group not found')
    if row['Owner_ID'] == user['id']:
        return row
    if not row['Permission']:
        fail(404, 'Booking group not found')
    if action == 'manage' or action not in member_actions.get(row['Permission'], ()):
        fail(403, 'Your booking group permissions do not allow this action')
    return row
