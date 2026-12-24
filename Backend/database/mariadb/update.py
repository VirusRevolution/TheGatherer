def update_row(cursor, table, keys, values):
    where = ' AND '.join(f'{column} = %s' for column in keys)
    params = tuple(keys.values())
    cursor.execute(f'SELECT 1 FROM {table} WHERE {where} FOR UPDATE', params)
    if cursor.fetchone() is None:
        raise LookupError(params)
    assignments = ', '.join(f'{column} = %s' for column in values)
    cursor.execute(f'UPDATE {table} SET {assignments} WHERE {where}', (*values.values(), *params))


def save_row(connection, table, keys, values):
    try:
        with connection.cursor() as cursor:
            update_row(cursor, table, keys, values)
        connection.commit()
    except Exception:
        connection.rollback()
        raise
