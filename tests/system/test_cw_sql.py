# deps: ["BOOT", "HC.CS", "DWH", "AC", "IAM", "MEM", "SQLITE"]
# libs: ["ERROR", "EXP", "REST"]
# target: CP
"""Native scripted PostgreSQL CW adapter and selected foundation integration.

Synthetic artifacts exercise byte verification with test-only pins.
The production module's pinned CW closure is never replaced on disk.
No live database, IAM server, TLS certificate or third-party driver needed.
"""
import json
import os
import tempfile
from unittest.mock import patch
from system.library.adapters import psql_cw as cw
from system.library import foundation_cp
from system.library.adapters.sqlite import create_adapter as sqlite
from system.lib.private_store import PrivateStore
from system.library.security.composition import SecurityComposition
from system.library.expose.rest import AuthenticatedRest
from system.lib.contracts.errors import Error


MANIFEST_TEXT = '{"fixture":true}'
ARTIFACT_TEXTS = ("fixture ccf", "fixture types", "fixture rules")
MANIFEST_PIN = cw.blob_sha(MANIFEST_TEXT)
ARTIFACT_PINS = tuple(cw.blob_sha(text) for text in ARTIFACT_TEXTS)
OP = {"op": "property.set", "address": "#ABS:x", "data": {
    "id": "VALUE", "property_type_ref": "data", "ruleset_ref": "RULESET_DATA",
    "status": "unlocked", "value": False}}


class Connection:
    def __init__(self, database):
        self.database = database
        self.autocommit = False
        self.closed = False
        self.commands = []
        self.revision = 7
        self.requests = {}
        self.pending = None
        self.rollbacks = 0
        self.commits = 0
        self.fail_commit = False
        self.fail_rollback = False
        self.bad_result = False
        self.identity = "#MODEL:fixture"
        self.artifacts = dict(zip((MANIFEST_PIN,) + ARTIFACT_PINS,
                                  (MANIFEST_TEXT,) + ARTIFACT_TEXTS))

    def cursor(self):
        if self.closed:
            raise RuntimeError("Closed")
        self.pending = (self.revision, dict(self.requests))
        return Cursor(self)

    def commit(self):
        self.commits += 1
        self.revision, self.requests = self.pending
        if self.fail_commit:
            raise RuntimeError("Uncertain commit")

    def rollback(self):
        self.rollbacks += 1
        self.pending = None
        if self.fail_rollback:
            raise RuntimeError("Rollback failed")

    def close(self):
        self.closed = True


class Cursor:
    def __init__(self, connection):
        self.c = connection
        self.row = None
        self.read_only = False
        self.snapshot = False

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, sql, params=()):
        c = self.c
        c.commands.append((sql, params))
        self.row = None
        if sql == "SET TRANSACTION READ ONLY":
            self.read_only = True
        elif sql == "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ":
            assert self.read_only
            self.snapshot = True
        elif sql == "SELECT current_database()":
            self.row = (c.database,)
        elif sql.startswith("SELECT m.canonical_identity"):
            assert params == (1,)
            self.row = (c.identity, "1", cw.PIN, cw.PIN)
        elif sql.startswith("SELECT manifest::text"):
            assert params == (cw.PIN,)
            self.row = (MANIFEST_TEXT,) + ARTIFACT_PINS
        elif sql.startswith("SELECT content FROM cw.specification_artifacts"):
            self.row = (c.artifacts[params[0]],) if params[0] in c.artifacts else None
        elif sql == "SELECT cw.read_revision(%s::bigint)":
            assert self.read_only and params == (1,)
            self.row = (c.revision,)
        elif sql == "SELECT cw.read_entity(%s::bigint,%s::text)::text":
            assert self.read_only and self.snapshot
            self.row = (json.dumps({"id": params[1], "properties": []})
                        if params[1] != "missing" else None,)
        elif sql == "SELECT cw.read_property(%s::bigint,%s::text,%s::text)::text":
            assert self.read_only and self.snapshot
            self.row = (json.dumps({"id": params[2], "value": False}),)
        elif sql == "SELECT cw.list_entities(%s::bigint,%s::text,%s::integer)::text":
            assert self.read_only and self.snapshot
            self.row = ('["#ABS:x"]',)
        elif sql == "SELECT cw.apply(%s::bigint,%s::bigint,%s::text,%s::jsonb)::text":
            assert not self.read_only
            mid, expected, req, data = params
            assert mid == 1
            rev, requests = c.pending
            if req in requests:
                previous, payload = requests[req]
                if (previous, payload) != (expected, data):
                    raise RuntimeError("Request conflict")
                self.row = (json.dumps({"revision": expected + 1, "reused": True}),)
                return
            if rev != expected:
                raise RuntimeError("Revision conflict")
            requests[req] = (expected, data)
            c.pending = (rev + 1, requests)
            self.row = (json.dumps({"revision": rev + (2 if c.bad_result else 1),
                                    "reused": False}),)
        else:
            raise AssertionError("Unexpected SQL")

    def fetchone(self):
        row, self.row = self.row, None
        return row


def adapter(connection, writable=False, database=None):
    with patch.multiple(cw, MANIFEST=MANIFEST_PIN, ARTIFACTS=ARTIFACT_PINS):
        return cw.CWPostgreSQLAdapter(lambda: connection,
            connection.database if database is None else database,
            1, "#MODEL:fixture", "1", writable)


def rejects(fn, expected):
    try:
        fn()
    except expected:
        return
    raise AssertionError("Expected failure")


def test_pins():
    for mutation in ("database", "identity", "artifact", "manifest"):
        connection = Connection("index")
        database = "index"
        if mutation == "database":
            database = "other"
        elif mutation == "identity":
            connection.identity = "#MODEL:other"
        elif mutation == "artifact":
            connection.artifacts[ARTIFACT_PINS[1]] += " altered"
        else:
            connection.artifacts[MANIFEST_PIN] = '{"fixture":false}'
        rejects(lambda: adapter(connection, database=database), ValueError)
        assert connection.closed and connection.rollbacks == 1
    connection = Connection("index")
    obj = adapter(connection)
    obj.close()
    assert connection.closed
    assert cw.MANIFEST != MANIFEST_PIN and cw.ARTIFACTS != ARTIFACT_PINS


def test_reads():
    connection = Connection("index")
    obj = adapter(connection)
    try:
        assert obj.revision() == 7
        address = "#ABS:x';DROP"
        assert obj.entity(7, address)["id"] == address
        assert obj.entity(7, "missing") is None
        assert obj.property(7, "#ABS:x", "VALUE")["value"] is False
        assert obj.list(7, None, 100) == ["#ABS:x"]
        assert all(address not in sql for sql, _ in connection.commands)
        before = len(connection.commands)
        rejects(lambda: obj.entity(6, "#ABS:x"), ValueError)
        assert not any("cw.read_entity" in sql for sql, _ in connection.commands[before:])
        rejects(lambda: obj.apply(7, "r", [OP]), PermissionError)
        assert not any("cw.apply(" in sql for sql, _ in connection.commands)
        connection.identity = "#MODEL:changed"
        rejects(obj.revision, ValueError)
    finally:
        obj.close()


def test_transactions():
    connection = Connection("knowledge")
    obj = adapter(connection, True)
    try:
        assert obj.apply(7, "r", [OP]) == {"revision": 8, "reused": False}
        assert obj.apply(7, "r", [OP]) == {"revision": 8, "reused": True}
        rejects(lambda: obj.apply(7, "other", [OP]), RuntimeError)
        assert obj.revision() == 8
        connection.bad_result = True
        rejects(lambda: obj.apply(8, "bad", [OP]), ValueError)
        assert obj.revision() == 8 and "bad" not in connection.requests
        connection.bad_result = False
        connection.fail_commit = True
        rejects(lambda: obj.apply(8, "uncertain", [OP]), RuntimeError)
        assert connection.closed and connection.revision == 9
        rejects(obj.revision, RuntimeError)
    finally:
        obj.close()
    connection = Connection("knowledge")
    obj = adapter(connection, True)
    connection.fail_rollback = True
    rejects(lambda: obj.apply(6, "stale", [OP]), RuntimeError)
    assert connection.closed


def test_foundation():
    with tempfile.TemporaryDirectory() as root:
        private = os.path.join(root, "security.sqlite")
        basic = os.path.join(root, "state.sqlite")
        store = sqlite(private)
        try:
            PrivateStore(store, "iam", "fixture").provision(
                {"users": {"u": {"groups": []}}, "groups": {}})
            PrivateStore(store, "ac", "fixture").provision({
                "commands": {name: {"execute": {"all": True}}
                             for name in ("get", "set", "cw.entity", "cw.revision", "cw.apply")},
                "resources": {name: {"read": {"all": True}}
                              for name in ("$value", "?REST:item", "?REST:cart", "index:entity",
                                           "knowledge:revision", "#REST:cart")} |
                             {"knowledge:property.set": {"write": {"all": True}},
                              "#REST:cart": {"read": {"all": True}, "write": {"all": True}}}})
        finally:
            store.close()
        sessions = {"token": "u"}
        index, knowledge = Connection("index"), Connection("knowledge")
        mounts = ("$SQLITE", "#REST", "#KE:index", "#KE:knowledge")
        config = {"state": {"backend": "sqlite", "structured": True, "bindings": {
            "$SQLITE": {"adapter": "sqlite", "config": {"path": basic}},
            "#REST": {"adapter": "mem", "config": {}},
            "#KE:index": {"adapter": "psql_cw", "config": {"database": "index"}},
            "#KE:knowledge": {"adapter": "psql_cw", "config": {"database": "knowledge"}}}},
            "event": {"capacity": 4}, "runner": {"capacity": 4},
            "ac": {"enabled": True}, "exp": {"source": "fixture", "path": "definitions"}}
        definitions = {"REST:item": 'cw.entity #KE:index {"expected":7,"address":"#ABS:x"}',
                       "REST:cart": "get #REST:cart"}
        result = {}
        resources = {"$value", "?REST:item", "?REST:cart", "index:entity",
                     "knowledge:revision", "#REST:cart", "knowledge:property.set"}
        security = SecurityComposition("fixture", lambda: sqlite(private),
            lambda mount, key: key if mount == "$SQLITE" else mount + ":" + key,
            lambda resource: (resource,), lambda *args: "allow",
            lambda resource, action: resource in resources and action in ("read", "write"),
            verify_local=sessions.get)

        def declare_state(mount, key):
            if (mount, key) == ("#REST", "cart"):
                return "#REST:cart", ("storage",), ("read", "write")
            return None

        def declare_cw(mount, db, mid, operation, address, prop):
            if mount != "#KE:" + db or mid != 1:
                return None
            if operation == "entity" and db == "index" and address == "#ABS:x":
                return "index:entity"
            if operation == "revision" and db == "knowledge":
                return "knowledge:revision"
            if operation == "property.set" and db == "knowledge" and address == "#ABS:x" and prop == "VALUE":
                return "knowledge:property.set"
            return None

        def expose(config, components, errors, execute, restricted, authenticated, admit_post):
            result["rest"] = AuthenticatedRest("#", restricted, errors, authenticated,
                execute, lambda address: address[1:] in definitions)
            return {}

        def factory(database):
            return adapter(index if database == "index" else knowledge,
                           writable=database == "knowledge")

        def restore(state, components):
            state.set("$value", False)
            return {}, {}, {}

        with patch.object(foundation_cp, "psql_cw", factory):
            boot = foundation_cp.build(root, mounts, (), "$SQLITE", security=security,
                declare_state=declare_state, restore=restore, check_dependencies=lambda *args: True,
                cw_mounts=mounts[2:], declare_cw=declare_cw,
                validate_batch=lambda mount, db, mid, rev, req, ops: db == "knowledge" and ops == [OP],
                expression_sources={"fixture": lambda path: definitions.get},
                expression_resource=lambda address: address,
                authenticated_expose_setup=expose, reader=lambda path: json.dumps(config),
                script_reader=lambda root: None)
        try:
            boot.start()
            rest = result["rest"]
            assert boot.execute("get $value", "token").value is False
            status, body = rest.handle("GET", "/rest/item", credential="token")
            assert status == 200 and json.loads(body)["id"] == "#ABS:x"
            assert rest.handle("POST", "/rest/cart", b"false", "application/json", "token") == (200, b"false")
            assert boot.execute("get #KE:index:item", "token").is_failure()
            args = json.dumps({"expected": 7, "request_id": "r", "operations": [OP]})
            assert boot.execute("cw.apply #KE:index " + args, "token").is_failure()
            assert boot.execute("cw.apply #KE:knowledge " + args, "token").value["revision"] == 8
            assert boot.execute("cw.revision #KE:knowledge", "token").value == 8
            assert index.revision == 7 and knowledge.revision == 8
            sessions.clear()
            assert rest.handle("GET", "/rest/item", credential="token")[0] == 401
            assert boot.execute("cw.revision #KE:knowledge", "token").is_failure()
        finally:
            boot.close()
        assert index.closed and knowledge.closed
        assert result["rest"].handle("GET", "/rest/item", credential="token")[0] == 401
        reopened = sqlite(basic)
        try:
            assert reopened.get_entry("$value") == (True, False)
        finally:
            reopened.close()


CW_SQL_CASES = (("CW_SQL.pins", test_pins), ("CW_SQL.reads", test_reads),
                ("CW_SQL.transactions", test_transactions),
                ("FOUNDATION.secured_composition", test_foundation))
