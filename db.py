import os
from pathlib import Path
from engine import Query


def connect():
    import psycopg
    from psycopg.rows import dict_row
    return psycopg.connect(os.environ['DATABASE_URL'], connect_timeout=10, row_factory=dict_row)


def initialize():
    with connect() as conn:
        conn.execute('SET LOCAL statement_timeout = 10000')
        conn.execute('SELECT pg_advisory_xact_lock(7832026)')
        conn.execute(Path(__file__).with_name('schema.sql').read_text(encoding='utf-8'), prepare=False)


def execute(query: Query, authorized=False):
    if query.write and not authorized:
        raise PermissionError('Se requiere autorizacion de escritura.')
    with connect() as conn:
        if not query.write:
            conn.execute('SET TRANSACTION READ ONLY')
        conn.execute('SET LOCAL statement_timeout = 5000')
        return conn.execute(query.sql, query.params).fetchall()


if __name__ == '__main__':
    initialize()
    print('Base de datos inicializada correctamente.')
