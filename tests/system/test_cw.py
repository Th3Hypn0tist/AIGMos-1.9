# deps: ["BOOT", "HC.CS", "DWH", "AC", "MEM"]
# libs: ["ERROR", "MOUNT_REGISTRY"]
# target: CP
"""Native CW capability tests using a selected adapter double.

No database mutation or external dependency. The actual SQL adapter is
tested separately against a scripted connection; live KE acceptance
requires the owner to provision the selected database and role.
"""
import json
from system.boot import Boot
from system.hc.cs.command_registry import CommandRegistry
from system.cm.dwh.cw import CWAccess, CW_INTERFACE
from system.library.commands.cw import register as register_cw
from system.library.commands.basic import register
from system.library.adapters.mem import create_adapter as mem
from system.library.adapters.psql_cw import CWPostgreSQLAdapter, batch, PIN
from system.lib.contracts.errors import ErrorSystem
from system.cm.accesscore.engine import AccessCore
from system.cm.accesscore.boundary import AccessBoundary


class Adapter:
    def __init__(self, database, model_id, writable):
        self.database, self.model_id = database, model_id
        self.writable = writable
        self.calls = []
        self.closed = False

    def revision(self):
        self.calls.append(("revision",))
        return 7

    def entity(self, expected, address):
        self.calls.append(("entity", expected, address))
        return {"id": address, "properties": []}

    def property(self, expected, address, key):
        self.calls.append(("property", expected, address, key))
        return {"id": key, "value": False}

    def list(self, expected, after, limit):
        self.calls.append(("list", expected, after, limit))
        return ["#ABS:x"]

    def apply(self, expected, request_id, operations):
        if not self.writable:
            raise PermissionError("Read only")
        self.calls.append(("apply", expected, request_id, operations))
        return {"revision": expected + 1, "reused": False}

    def close(self):
        self.closed = True


def fixture():
    index, knowledge = "#KE:index", "#KE:knowledge"
    instances = {}
    bindings = {"$MEM": {"adapter": "mem", "config": {}}}
    for mount, db, writable in ((index, "index", False), (knowledge, "knowledge", True)):
        bindings[mount] = {"adapter": "psql_cw", "config": {
            "database": db, "model_id": 1, "writable": writable}}

    def factory(database, model_id, writable):
        obj = Adapter(database, model_id, writable)
        instances[database] = obj
        return obj

    config = {"state": {"backend": "mem", "structured": True, "bindings": bindings},
              "event": {"capacity": 4}, "runner": {"capacity": 4},
              "ac": {"enabled": True}}
    validations = []

    def access(root, components, state, errors):
        policy = {"commands": {name: {"execute": {"all": True}}
                  for name in ("get", "cw.revision", "cw.entity", "cw.property", "cw.list", "cw.apply")},
                  "resources": {name: {"read": {"all": True}}
                  for name in ("index:revision", "index:property", "knowledge:revision",
                               "knowledge:entity", "knowledge:list")}}
        policy["resources"]["knowledge:entity.update"] = {"write": {"all": True}}
        engine = AccessCore("local", policy,
            lambda credential: ("u", ()) if credential == "valid" else None,
            lambda resource: (resource,), lambda *args: "allow")
        boundary = AccessBoundary(engine, errors)
        return boundary, boundary.guarded_state(state, lambda mount, key: key)

    def declaration(mount, db, mid, op, address, prop):
        if mid != 1 or mount != "#KE:" + db:
            return None
        if address not in (None, "#ABS:x") or prop not in (None, "VALUE"):
            return None
        if db == "index" and op not in ("revision", "entity", "property", "list"):
            return None
        return db + ":" + op

    def validate(mount, db, mid, expected, request_id, operations):
        validations.append(request_id)
        return db == "knowledge" and request_id == "allowed"

    def mounted(registry, mounts, errors, authorize, restricted):
        caps = {name: CWAccess(mounts, name, declaration, authorize, restricted,
                               errors, validate) for name in (index, knowledge)}
        register_cw(registry, errors, caps)

    def commands(registry, state, ter, expose, root, components, errors, execute, authorize):
        return register(registry, errors, state, ter, expose)

    boot = Boot("CP", ".", ("$MEM", index, knowledge), (index, knowledge), "$MEM",
                {"mem": (mem, ("storage", "navigation")),
                 "psql_cw": (factory, ("cw",))}, None,
                lambda *args: ({}, {}, {}), lambda *args: True,
                reader=lambda path: json.dumps(config), script_reader=lambda root: None,
                access_setup=access, contextual_command_setup=commands,
                mounted_command_setup=mounted, adapter_interfaces={"cw": CW_INTERFACE})
    boot.start()
    return boot, instances, validations


def execute(boot, cmd, mount, args=None, credential="valid"):
    line = cmd + " " + mount
    if args is not None:
        line += " " + json.dumps(args)
    return boot.execute(line, credential)


def test_scoped_reads():
    boot, adapters, _ = fixture()
    try:
        index, knowledge = "#KE:index", "#KE:knowledge"
        args = {"expected": 7, "address": "#ABS:x"}
        assert execute(boot, "cw.revision", index).value == 7
        assert execute(boot, "cw.revision", index, credential=None).is_failure()
        assert execute(boot, "cw.entity", index, args).is_failure()
        assert execute(boot, "cw.property", index, dict(args, key="VALUE")).value["value"] is False
        assert execute(boot, "cw.property", index, dict(args, key="PRIVATE")).is_failure()
        assert execute(boot, "cw.list", index, {"expected": 7}).is_failure()
        assert execute(boot, "cw.entity", knowledge, args).value["id"] == "#ABS:x"
        assert execute(boot, "cw.list", knowledge, {"expected": 7}).value == ["#ABS:x"]
        assert execute(boot, "cw.revision", "#KE:unknown").is_failure()
        assert boot.execute("get #KE:index:item", "valid").is_failure()
        assert adapters["index"].calls == [("revision",), ("property", 7, "#ABS:x", "VALUE")]
    finally:
        boot.close()
    assert all(a.closed for a in adapters.values())


def test_scoped_apply():
    boot, adapters, validations = fixture()
    try:
        op = {"op": "entity.update", "address": "#ABS:x",
              "data": {"id": "#ABS:x", "name": "updated", "status": "unlocked",
                       "entity_type_ref": "abs"}}
        args = {"expected": 7, "request_id": "allowed", "operations": [op]}
        assert execute(boot, "cw.apply", "#KE:index", args).is_failure()
        assert execute(boot, "cw.apply", "#KE:knowledge",
                       dict(args, request_id="denied")).is_failure()
        assert execute(boot, "cw.apply", "#KE:knowledge",
                       dict(args, operations=[op, {"op": "entity.delete", "address": "#ABS:x"}])).is_failure()
        assert execute(boot, "cw.apply", "#KE:knowledge",
                       dict(args, operations=[dict(op, address="#ABS:y")])).is_failure()
        assert adapters["knowledge"].calls == []
        assert execute(boot, "cw.apply", "#KE:knowledge", args).value == {"revision": 8, "reused": False}
        assert validations == ["denied", "allowed"]
        assert len(adapters["knowledge"].calls) == 1
        assert adapters["index"].calls == []
    finally:
        boot.close()


def test_batch_validation():
    for value in ([], [{"op": "sql", "address": "x"}],
                  [{"op": "entity.delete", "address": "x", "data": {}}],
                  [{"op": "entity.create", "address": "x", "data": {"id": "y"}}],
                  [{"op": "property.set", "address": "x", "data": {"id": ""}}],
                  [{"op": "entity.delete", "address": "x"}] * 1001):
        try:
            batch(value)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid batch accepted")
    assert json.loads(batch([{"op": "property.delete", "address": "x",
                              "property_id": "p"}]))[0]["property_id"] == "p"


def test_source_bindings():
    registry = CommandRegistry()
    register_cw(registry, ErrorSystem(), {})
    registry.seal()
    expected = ("cw.apply", "cw.entity", "cw.list", "cw.property", "cw.revision")
    assert registry.names() == expected
    for name in expected:
        assert registry.source_path(name) == (
            "/system/library/commands/" + name.replace(".", "/") + ".py")
        assert registry.effect(name) == ("write" if name == "cw.apply" else "read")
    assert registry.resolve("cw") is None


CW_CASES = (("CW.source_bindings", test_source_bindings),
            ("CW.scoped_reads", test_scoped_reads),
            ("CW.scoped_apply", test_scoped_apply),
            ("CW.batch_validation", test_batch_validation))
