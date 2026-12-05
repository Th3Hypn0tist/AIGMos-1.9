# deps: ["BOOT", "HC.STATE", "DWH", "MEM", "PSQL"]
# libs: ["ERROR"]
# target: CP
"""Native PostgreSQL adapter regressions using a scripted driver double.

No external driver or database required by test all. Separate opt-in
owner smoke test exercises the actual PostgreSQL driver and server.
"""
import json
from system.boot import Boot
from system.cm.dwh.state import DWHState
from system.library.adapters.mem import create_adapter as mem
from system.library.adapters.psql import PostgreSQLAdapter
from system.library.commands.basic import register
from system.lib.contracts.errors import ErrorSystem


class Connection:
    def __init__(self, database, compatible=True):
        self.database = database
        self.compatible = compatible
        self.autocommit = False
        self.committed = {}
        self.pending = {}
        self.commands = []
        self.closed = False
        self.fail_commit = False
        self.fail_rollback = False
        self.fail_write = False
        self.commits = self.rollbacks = 0

    def cursor(self):
        if self.closed:
            raise RuntimeError("Closed")
        self.pending = dict(self.committed)
        return Cursor(self)

    def commit(self):
        self.commits += 1
        self.committed = dict(self.pending)
        if self.fail_commit:
            raise RuntimeError("Uncertain commit")

    def rollback(self):
        self.rollbacks += 1
        self.pending = dict(self.committed)
        if self.fail_rollback:
            raise RuntimeError("Rollback failed")

    def close(self):
        self.closed = True


class Cursor:
    def __init__(self, connection):
        self.connection = connection
        self.rows = []
        self.rowcount = -1

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, sql, params=()):
        c = self.connection
        c.commands.append((sql, params))
        self.rows = []
        if sql == "SET TRANSACTION READ ONLY":
            return
        if sql == "SELECT current_database()":
            self.rows = [(c.database,)]
        elif "FROM pg_catalog.pg_class c" in sql:
            self.rows = [(True, True, True, True, True, c.compatible)]
        elif sql.endswith(" LIMIT 0"):
            return
        elif sql.startswith('SELECT "payload"::text FROM '):
            if params[0] in c.pending:
                self.rows = [(c.pending[params[0]],)]
        elif sql.startswith("INSERT INTO "):
            key, value = params
            c.pending[key] = value
            self.rowcount = 1
            if c.fail_write:
                raise RuntimeError("Write rejected")
        elif sql.startswith("DELETE FROM "):
            self.rowcount = int(params[0] in c.pending)
            c.pending.pop(params[0], None)
        elif sql.startswith('SELECT "item" FROM '):
            self.rows = [(key,) for key in sorted(c.pending)[:params[0]]]
        else:
            raise AssertionError("Unexpected SQL")

    def fetchone(self):
        return self.rows.pop(0) if self.rows else None

    def fetchall(self):
        result, self.rows = self.rows, []
        return result


def adapter(connection, writable=False, max_items=10000, database=None):
    return PostgreSQLAdapter(lambda: connection,
        connection.database if database is None else database,
        "public", "entries", "item", "payload", writable, max_items)


def rejects(fn, expected):
    try:
        fn()
    except expected:
        return
    raise AssertionError("Expected failure")


def test_typed_values():
    conn = Connection("index")
    psql = adapter(conn, True)
    try:
        assert psql.get_entry("0001") == (False, None)
        for value in (None, False, 0, "ERROR", "OK", [], {"x": ["ää", 1]}):
            psql.set("0001", value)
            present, actual = psql.get_entry("0001")
            assert present and type(actual) is type(value) and actual == value
        assert psql.list_symbols() == ["0001"]
        assert psql.list_entries("0001") == []
        psql.delete("0001")
        assert psql.get_entry("0001") == (False, None)
        assert not any(sql.startswith(("CREATE", "ALTER", "DROP")) for sql, _ in conn.commands)
    finally:
        psql.close()
    assert conn.closed
    rejects(lambda: psql.get_entry("0001"), RuntimeError)


def test_constraints():
    conn = Connection("index")
    psql = adapter(conn, True, 1)
    try:
        key = "x';DROP_TABLE--"
        psql.set(key, {"command": "set $value 9"})
        assert psql.get_entry(key)[0]
        assert all(key not in sql for sql, _ in conn.commands)
        for bad in ("", "a:b", "*", "x y", "x\x00"):
            rejects(lambda: psql.get_entry(bad), ValueError)
        for bad in (float("nan"), {1: "x"}, object()):
            rejects(lambda: psql.set(key, bad), ValueError)
        assert psql.get_entry(key)[1] == {"command": "set $value 9"}
        psql.set("second", 2)
        rejects(psql.list_symbols, ValueError)
    finally:
        psql.close()
    for c, database in ((Connection("wrong"), "index"),
                        (Connection("index", False), "index")):
        rejects(lambda: adapter(c, database=database), ValueError)
        assert c.closed
    c = Connection("index")
    rejects(lambda: PostgreSQLAdapter(lambda: c, "index", "public",
            'x";DROP TABLE x;', "item", "payload"), ValueError)
    assert c.commands == []


def test_read_only():
    conn = Connection("index")
    psql = adapter(conn)
    try:
        conn.committed["item"] = "null"
        assert psql.get_entry("item") == (True, None)
        before = len(conn.commands)
        rejects(lambda: psql.set("item", 1), PermissionError)
        rejects(lambda: psql.delete("item"), PermissionError)
        assert len(conn.commands) == before
        assert psql.get_entry("item") == (True, None)
    finally:
        psql.close()


def test_transaction_failure():
    c = Connection("knowledge")
    psql = adapter(c, True)
    psql.set("item", 1)
    c.fail_write = True
    rejects(lambda: psql.set("item", 2), RuntimeError)
    assert c.rollbacks == 1 and psql.get_entry("item") == (True, 1)
    c.fail_write = False
    c.fail_commit = True
    rejects(lambda: psql.set("item", 3), RuntimeError)
    assert c.closed and c.committed["item"] == "3"
    rejects(lambda: psql.get_entry("item"), RuntimeError)
    psql.close()
    c = Connection("knowledge")
    psql = adapter(c, True)
    c.fail_write = c.fail_rollback = True
    rejects(lambda: psql.set("item", 2), RuntimeError)
    assert c.closed
    rejects(lambda: psql.set("item", 3), RuntimeError)


def test_mount_integration():
    index = Connection("index")
    knowledge = Connection("knowledge")
    index.committed["0001"] = "false"
    knowledge.committed["0001"] = "0"
    connections = {"index": index, "knowledge": knowledge}
    mounts = ("$MEM", "#PSQL:index:entries", "#PSQL:knowledge:entries")
    config = {"state": {"backend": "mem", "structured": True,
                        "bindings": {"$MEM": {"adapter": "mem", "config": {}}}},
              "event": {"capacity": 4}, "runner": {"capacity": 4}}
    for name in connections:
        config["state"]["bindings"]["#PSQL:" + name + ":entries"] = {
            "adapter": "psql", "config": {"database": name, "writable": name == "knowledge"}}

    def factory(database, writable):
        return adapter(connections[database], writable)

    def setup(root, components, state, errors):
        def declare(mount, key):
            if mount not in mounts[1:] or key not in ("", "0001"):
                return None
            return (mount + (":" + key if key else ""), ("storage", "navigation"),
                    ("read", "write") if mount == mounts[2] else ("read",))
        return DWHState(state, declare, errors)

    boot = Boot("CP", ".", mounts, mounts[1:], "$MEM",
                {"mem": (mem, ("storage", "navigation")),
                 "psql": (factory, ("storage", "navigation"))},
                lambda registry, state, ter, expose:
                    register(registry, ErrorSystem(), state, ter, expose),
                lambda *args: ({}, {}, {}), lambda *args: True,
                reader=lambda path: json.dumps(config), script_reader=lambda root: None,
                state_setup=setup)
    try:
        boot.start()
        assert boot.execute("get " + mounts[1] + ":0001").value is False
        assert boot.execute("get " + mounts[2] + ":0001").value == 0
        assert boot.execute("set " + mounts[1] + ":0001 9").is_failure()
        boot.execute("set " + mounts[2] + ":0001 null").require_success()
        assert boot.execute("get " + mounts[2] + ":0001").value is None
        assert index.committed["0001"] == "false"
        assert boot.execute("ls " + mounts[2]).value == ["0001"]
        assert boot.execute("get #PSQL:unknown:entries:0001").is_failure()
        boot.execute("set $value 7").require_success()
        assert boot.execute("get $value").value == 7
    finally:
        boot.close()
    assert index.closed and knowledge.closed


PSQL_CASES = (("PSQL.typed_values", test_typed_values),
              ("PSQL.constraints", test_constraints),
              ("PSQL.read_only", test_read_only),
              ("PSQL.transaction_failure", test_transaction_failure),
              ("PSQL.mount_integration", test_mount_integration))
