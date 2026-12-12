from security import fail


def existing(db, table, ident):
    row = db.one(f'SELECT * FROM {table} WHERE {table}_ID = ?', [ident])
    if not row:
        fail(404, f'{table} not found')
    return row
