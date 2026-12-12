import csv
from io import StringIO
from typing import Literal

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import Response
from pydantic import BaseModel, Field, PositiveInt

from api import delete_reservation
from accounts_api import ban_user, unban_user
from audit import audit
from db import get_db
from security import fail, permit, require_admin, revoke_all

router = APIRouter(prefix='/api/admin', tags=['Administration'], dependencies=[Depends(require_admin)])
Collection = Literal['users', 'records', 'groups', 'activity']
sources = {
    'users': ("""SELECT ua.User_Type AS type, ua.User_Ref_ID AS id, ua.Role AS role,
        ua.Banned AS banned, ua.Ban_Reason AS reason, COALESCE(g.Full_Name, e.Full_Name) AS name,
        COALESCE(g.Email, e.Email) AS email, COALESCE(g.Username, e.Username) AS username FROM User_Account ua
        LEFT JOIN Guest g ON ua.User_Type = 'Guest' AND ua.User_Ref_ID = g.Guest_ID
        LEFT JOIN Employee e ON ua.User_Type = 'Employee' AND ua.User_Ref_ID = e.Employee_ID
        WHERE COALESCE(g.Full_Name, e.Full_Name) IS NOT NULL""", ['name', 'email', 'username', 'id'], {'role': 'role', 'status': 'banned'}),
    'records': ("""SELECT r.Reservation_ID AS id, g.Full_Name AS guest, r.Guest_ID AS guestId,
        r.Room_ID AS roomId, r.Booking_Date AS booked, r.Reservation_Status AS status,
        s.Group_ID AS groupId FROM Reservation r JOIN Guest g ON g.Guest_ID = r.Guest_ID
        LEFT JOIN Shared_Reservation s ON s.Reservation_ID = r.Reservation_ID""", ['id', 'guest'], {'status': 'status', 'groupId': 'groupId', 'guestId': 'guestId'}),
    'groups': ("""SELECT b.Group_ID AS id, b.Name AS name, b.Owner_ID AS ownerId,
        g.Full_Name AS owner, b.Created_At AS created FROM Booking_Group b
        JOIN Guest g ON g.Guest_ID = b.Owner_ID""", ['id', 'name', 'owner'], {'ownerId': 'ownerId'}),
    'activity': ("""SELECT Event_ID AS id, Event AS event, Actor_Type AS actorType,
        Actor_ID AS actorId, Subject AS subject, IP_Address AS ip, Browser AS browser,
        Created_At AS time FROM Audit_Event""", ['subject', 'ip', 'actorId', 'browser', 'event'],
        {'event': 'event', 'ip': 'ip', 'actorId': 'actorId', 'actorType': 'actorType'}),
}


def filtered(collection, request):
    source, search_columns, filters = sources[collection]
    clauses, params = [], []
    search = request.query_params.get('search', request.query_params.get('q', '')).strip()[:255]
    if search:
        clauses.append('(' + ' OR '.join(f'LOCATE(?, CAST({column} AS CHAR)) > 0' for column in search_columns) + ')')
        params.extend([search] * len(search_columns))
    for key, column in filters.items():
        value = request.query_params.get(key)
        if value:
            if column == 'banned':
                if value not in ('active', 'banned'):
                    fail(400, 'Invalid account status')
                value = int(value == 'banned')
            clauses.append(f'{column} = ?')
            params.append(value)
    if collection == 'activity':
        for key, operator in (('from', '>='), ('to', '<=')):
            if request.query_params.get(key):
                clauses.append(f'time {operator} ?')
                params.append(request.query_params[key])
    sql = f'SELECT * FROM ({source}) AS filtered'
    return sql + (' WHERE ' + ' AND '.join(clauses) if clauses else ''), params


@router.get('/overview')
def overview(user=Depends(permit('admin:overview')), db=Depends(get_db, scope='function')):
    return db.one("""SELECT
        (SELECT COUNT(*) FROM User_Account) AS users,
        (SELECT COUNT(*) FROM User_Account WHERE Banned = 1) AS banned,
        (SELECT COUNT(*) FROM Reservation) AS records,
        (SELECT COUNT(*) FROM Booking_Group) AS `groups`,
        (SELECT COUNT(*) FROM User_Account WHERE Created_At >= NOW() - INTERVAL 7 DAY) AS newUsers,
        (SELECT COUNT(*) FROM Reservation WHERE Booking_Date >= CURRENT_DATE - INTERVAL 7 DAY) AS newRecords,
        (SELECT COUNT(*) FROM Booking_Group WHERE Created_At >= NOW() - INTERVAL 7 DAY) AS newGroups""")


@router.get('/security')
def security(user=Depends(permit('admin:audit')), db=Depends(get_db, scope='function')):
    result = {}
    for key, column in (('byIp', 'IP_Address'), ('byAccount', 'Subject')):
        result[key] = db.query(f"""SELECT {column} AS value, COUNT(*) AS failures, MAX(Created_At) AS latest
            FROM Audit_Event WHERE Event = 'failed_login' AND Created_At >= NOW() - INTERVAL 7 DAY
            GROUP BY {column} ORDER BY failures DESC LIMIT 100""")
    return result


@router.get('/accounts/{kind}/{id}')
def account_detail(kind: Literal['Guest', 'Employee'], id: PositiveInt,
                   user=Depends(permit('user:read:all')), db=Depends(get_db, scope='function')):
    source = sources['users'][0]
    account = db.one(f'SELECT * FROM ({source}) AS accounts WHERE type = ? AND id = ?', [kind, id])
    if not account:
        fail(404, 'Account not found')
    return {
        'account': account,
        'records': db.query('SELECT * FROM Reservation WHERE Guest_ID = ? ORDER BY Reservation_ID DESC LIMIT 50', [id]) if kind == 'Guest' else [],
        'groups': db.query('''SELECT DISTINCT g.* FROM Booking_Group g LEFT JOIN Booking_Member m ON m.Group_ID = g.Group_ID
            WHERE g.Owner_ID = ? OR m.Guest_ID = ? LIMIT 50''', [id, id]) if kind == 'Guest' else [],
        'sessions': db.query('''SELECT Token_ID, User_Agent, IP_Address, Created_At, Last_Used_At, Expires_At, Revoked_At
            FROM Refresh_Token WHERE User_Type = ? AND User_ID = ? ORDER BY Token_ID DESC LIMIT 50''', [kind, id]),
        'activity': db.query('''SELECT * FROM Audit_Event WHERE (Actor_Type = ? AND Actor_ID = ?)
            OR Subject = ? OR LOCATE(?, Subject) = 1 ORDER BY Event_ID DESC LIMIT 50''',
            [kind, id, f'{kind}:{id}', f'{kind}:{id} ']),
    }


@router.post('/accounts/{kind}/{id}/revoke')
def revoke(kind: Literal['Guest', 'Employee'], id: PositiveInt, request: Request,
           user=Depends(permit('admin:sessions')), db=Depends(get_db, scope='function')):
    count = revoke_all(db, kind, id)
    audit(db, request, 'revoke_sessions', user, f'{kind}:{id}')
    return {'revoked': count}


class Accounts(BaseModel):
    ids: list[tuple[Literal['guest', 'employee'], PositiveInt]] = Field(min_length=1, max_length=100)
    reason: str = Field(min_length=1, max_length=200)


@router.post('/accounts/bulk/{action}')
def bulk_accounts(action: Literal['ban', 'unban'], body: Accounts, request: Request,
                  user=Depends(permit('user:ban')), db=Depends(get_db, scope='function')):
    for kind, ident in sorted(set(body.ids)):
        if action == 'ban':
            ban_user(kind, ident, request, {'reason': body.reason}, user, db)
        else:
            unban_user(kind, ident, request, user, db, {'reason': body.reason})
    return {'message': 'Accounts updated'}


class ContentSelection(BaseModel):
    ids: list[PositiveInt] = Field(min_length=1, max_length=100)


@router.post('/moderate/{collection}')
def delete_content(collection: Literal['records', 'groups'], body: ContentSelection, request: Request,
                   user=Depends(permit('admin:content')), db=Depends(get_db, scope='function')):
    for ident in sorted(set(body.ids)):
        if collection == 'records':
            delete_reservation(ident, request, user, db)
        else:
            if not db.query('DELETE FROM Booking_Group WHERE Group_ID = ?', [ident])['affectedRows']:
                fail(404, 'Group not found')
            audit(db, request, 'delete_group', user, str(ident))
    return {'message': 'Content deleted'}


@router.get('/export/{collection}')
def export(collection: Literal['users', 'records', 'activity'], request: Request,
           user=Depends(permit('admin:export')), db=Depends(get_db, scope='function')):
    sql, params = filtered(collection, request)
    rows = db.query(sql + ' ORDER BY id DESC', params)
    output = StringIO()
    writer = csv.writer(output)
    if rows:
        writer.writerow(rows[0].keys())
        for row in rows:
            writer.writerow([f"'{value}" if isinstance(value, str) and value.lstrip().startswith(('=', '+', '-', '@', '\t', '\r', '\n')) else value for value in row.values()])
    audit(db, request, 'export', user, collection)
    return Response(output.getvalue(), media_type='text/csv',
                    headers={'Content-Disposition': f'attachment; filename="{collection}.csv"'})


@router.get('/list/{collection}')
def listing(collection: Collection, request: Request, page: int = Query(1, ge=1, le=100000),
            user=Depends(permit('admin:overview')), db=Depends(get_db, scope='function')):
    sql, params = filtered(collection, request)
    total = db.one(f'SELECT COUNT(*) AS total FROM ({sql}) AS counted', params)['total']
    # Guest and employee IDs can overlap. Keep page boundaries deterministic.
    order = 'id DESC, type' if collection == 'users' else 'id DESC'
    rows = db.query(sql + f' ORDER BY {order} LIMIT 25 OFFSET ?', [*params, (page - 1) * 25])
    return {'rows': rows, 'total': total, 'page': page}
