from security import user_type


def ensure_audit(db):
    db.query('''CREATE TABLE IF NOT EXISTS Audit_Event (
      Event_ID BIGINT AUTO_INCREMENT PRIMARY KEY, Event VARCHAR(40) NOT NULL,
      Actor_Type VARCHAR(20), Actor_ID INT, Subject VARCHAR(255),
      IP_Address VARCHAR(64), Browser VARCHAR(255),
      Created_At TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      INDEX event_ip (Event, IP_Address, Created_At),
      INDEX event_subject (Event, Subject, Created_At),
      INDEX actor (Actor_Type, Actor_ID, Created_At)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4''')


def client_ip(request):
    return (request.client.host if request.client else '')[:64]


def audit(db, request, event, actor=None, subject=None):
    db.insert('Audit_Event', {'Event': event, 'Actor_Type': user_type(actor) if actor else None,
        'Actor_ID': actor['id'] if actor else None, 'Subject': subject,
        'IP_Address': client_ip(request), 'Browser': request.headers.get('user-agent', '')[:255]})


def rate_limited(db, request, event, subject):
    row = db.one('''SELECT COALESCE(SUM(IP_Address = ?), 0) AS ip,
        COALESCE(SUM(Subject = ?), 0) AS account
        FROM Audit_Event WHERE Event = ? AND Created_At > NOW() - INTERVAL 15 MINUTE
          AND (IP_Address = ? OR Subject = ?)''',
        [client_ip(request), subject, event, client_ip(request), subject])
    return row and (row['ip'] >= 20 or row['account'] >= 5)
