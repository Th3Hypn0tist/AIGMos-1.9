# deps: []
# libs: []
# target: CP
"""Explicit external PostgreSQL adapter, DB-01 / A19-058, UNLOCKED.

One connection and one pre-provisioned table per mount. The selected
external psycopg driver is imported only by create_adapter. No driver
dependency in AIGMos or HardCore. No SQL supplied by a caller, DDL,
schema migration, connection fallback, or implicit CW persistence.

Candidate storage layout: single text primary key and NOT NULL jsonb
value. Other domain schemas require their own explicit interface.
"""
import json
import math
import os


def _identifier(name):
    if (type(name) is not str or not 1 <= len(name) <= 63
            or name[0] not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_"
            or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_0123456789"
                   for c in name)):
        raise ValueError("Invalid PostgreSQL identifier")
    return '"' + name + '"'


def _item(key):
    if (type(key) is not str or not key
            or any(c.isspace() or c in "\x00:*>"
                   for c in key)):
        raise ValueError("Invalid PostgreSQL item identity")
    return key


def _validate(value, active=None):
    kind = type(value)
    if value is None or kind in (bool, int, str):
        return
    if kind is float and math.isfinite(value):
        return
    if kind not in (dict, list):
        raise ValueError("Unsupported PostgreSQL storage value")
    if active is None:
        active = set()
    marker = id(value)
    if marker in active:
        raise ValueError("Cyclic PostgreSQL storage value")
    active.add(marker)
    try:
        if kind is dict:
            if any(type(key) is not str for key in value):
                raise ValueError("Non-string JSON key")
            values = value.values()
        else:
            values = value
        for item in values:
            _validate(item, active)
    finally:
        active.remove(marker)


def _encode(value):
    _validate(value)
    return json.dumps(value, ensure_ascii=True, allow_nan=False,
                      separators=(",", ":"))


class _Transaction:
    """Private shared synchronous PostgreSQL connection lifecycle."""

    def _transaction(self, write, operation):
        conn = self._conn
        if conn is None or self._busy:
            raise RuntimeError("PostgreSQL adapter unavailable")
        if write and not self._writable:
            raise PermissionError("PostgreSQL mount is read-only")
        self._busy = True
        try:
            try:
                with conn.cursor() as cur:
                    if not write:
                        cur.execute("SET TRANSACTION READ ONLY")
                    result = operation(cur)
            except BaseException:
                try:
                    conn.rollback()
                except BaseException:
                    self._invalidate()
                raise
            try:
                conn.commit()
            except BaseException:
                # The server may already have committed. Never retry.
                self._invalidate()
                raise
            return result
        finally:
            self._busy = False

    def _invalidate(self):
        try:
            self.close()
        except BaseException:
            pass

    def close(self):
        conn, self._conn = self._conn, None
        if conn is not None:
            conn.close()


class PostgreSQLAdapter(_Transaction):
    """Private, synchronous, table-scoped JSON storage adapter.

    connect is a trusted external provider returning a fresh psycopg
    connection. The real factory below binds it; mount config never
    selects executable code. Every operation ends its transaction.
    Failed rollback or uncertain commit latches the adapter closed.
    """

    def __init__(self, connect, database, schema, table, key_column,
                 value_column, writable=False, max_items=10000):
        if (not callable(connect) or type(database) is not str or not database
                or "\x00" in database or type(writable) is not bool
                or type(max_items) is not int or not 1 <= max_items <= 100000
                or key_column == value_column):
            raise ValueError("Invalid PostgreSQL composition")
        self._relation = _identifier(schema) + "." + _identifier(table)
        self._key = _identifier(key_column)
        self._value = _identifier(value_column)
        self._writable = writable
        self._limit = max_items
        self._conn = None
        self._busy = False
        try:
            self._conn = connect()
            if self._conn.autocommit is not False:
                raise ValueError("Transactional PostgreSQL connection required")
            def verify(cur):
                cur.execute("SELECT current_database()")
                if cur.fetchone() != (database,):
                    raise ValueError("PostgreSQL database mismatch")
                # Exact existing relation, column types, deterministic text
                # equality and single-column primary key. Never create it.
                cur.execute(
                    "SELECT k.attnotnull, v.attnotnull, "
                    "k.atttypid = 'pg_catalog.text'::regtype, "
                    "v.atttypid = 'pg_catalog.jsonb'::regtype, "
                    "co.collisdeterministic, EXISTS ("
                    "SELECT 1 FROM pg_catalog.pg_index i "
                    "WHERE i.indrelid = c.oid AND i.indisprimary "
                    "AND i.indisvalid AND i.indnkeyatts = 1 "
                    "AND i.indkey[0] = k.attnum) "
                    "FROM pg_catalog.pg_class c "
                    "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
                    "JOIN pg_catalog.pg_attribute k ON k.attrelid = c.oid "
                    "AND k.attname = %s AND k.attnum > 0 AND NOT k.attisdropped "
                    "JOIN pg_catalog.pg_attribute v ON v.attrelid = c.oid "
                    "AND v.attname = %s AND v.attnum > 0 AND NOT v.attisdropped "
                    "JOIN pg_catalog.pg_collation co ON co.oid = k.attcollation "
                    "WHERE n.nspname = %s AND c.relname = %s "
                    "AND c.relkind IN ('r','p')",
                    (key_column, value_column, schema, table))
                if cur.fetchone() != (True, True, True, True, True, True):
                    raise ValueError("Incompatible PostgreSQL storage schema")
                cur.execute("SELECT " + self._key + ", " + self._value +
                            " FROM " + self._relation + " LIMIT 0")
            self._transaction(False, verify)
        except BaseException:
            self.close()
            raise

    def get_entry(self, key):
        key = _item(key)
        def read(cur):
            cur.execute("SELECT " + self._value + "::text FROM " +
                        self._relation + " WHERE " + self._key + " = %s",
                        (key,))
            row = cur.fetchone()
            if row is None:
                return False, None
            value = json.loads(row[0])
            _validate(value)
            if cur.fetchone() is not None:
                raise ValueError("Ambiguous PostgreSQL item")
            return True, value
        return self._transaction(False, read)

    def set(self, key, value):
        key, encoded = _item(key), _encode(value)
        def write(cur):
            cur.execute("INSERT INTO " + self._relation +
                        " (" + self._key + ", " + self._value + ") "
                        "VALUES (%s, %s::jsonb) ON CONFLICT (" + self._key +
                        ") DO UPDATE SET " + self._value + " = EXCLUDED." +
                        self._value, (key, encoded))
            if cur.rowcount != 1:
                raise RuntimeError("PostgreSQL write affected unexpected rows")
        self._transaction(True, write)

    def delete(self, key):
        key = _item(key)
        def write(cur):
            cur.execute("DELETE FROM " + self._relation + " WHERE " +
                        self._key + " = %s", (key,))
            if cur.rowcount not in (0, 1):
                raise RuntimeError("PostgreSQL delete affected unexpected rows")
        self._transaction(True, write)

    def list_symbols(self):
        def read(cur):
            cur.execute("SELECT " + self._key + " FROM " + self._relation +
                        " ORDER BY " + self._key + ' COLLATE "C" LIMIT %s',
                        (self._limit + 1,))
            rows = cur.fetchall()
            if len(rows) > self._limit:
                raise ValueError("PostgreSQL navigation bound exceeded")
            return sorted(_item(row[0]) for row in rows)
        return self._transaction(False, read)

    def list_entries(self, address):
        if address == "":
            return self.list_symbols()
        _item(address)
        # One table mount owns flat item identities, not a second tree.
        if self._conn is None or self._busy:
            raise RuntimeError("PostgreSQL adapter unavailable")
        return []



def create_adapter(dsn_env, database, schema, table, key_column,
                   value_column, writable=False, max_items=10000):
    """External adapter factory; protected DSN comes from named environment.

    Explicit libpq configuration (including TLS/host/role as appropriate)
    is an operator responsibility. Do not log DSNs or driver errors.
    """
    if (type(dsn_env) is not str or not dsn_env
            or any(c not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_"
                   for c in dsn_env)):
        raise ValueError("Invalid PostgreSQL secret binding")
    dsn = os.environ.get(dsn_env)
    if not dsn:
        raise ValueError("PostgreSQL secret unavailable")
    import psycopg
    return PostgreSQLAdapter(lambda: psycopg.connect(dsn, autocommit=False),
                             database, schema, table, key_column, value_column,
                             writable, max_items)
