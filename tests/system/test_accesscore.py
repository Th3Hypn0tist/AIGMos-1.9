# deps: ["HC.CS", "HC.STATE", "IAM", "AC", "BOOT", "MEM"]
# libs: ["ERROR", "LOGGING"]
# target: CP
"""Native AccessCore candidate boundary tests; run on the target."""
import json
from system.accesscore.engine import AccessCore
from system.accesscore.boundary import AccessBoundary
from system.iam.engine import IAM
from system.cs.command_registry import CommandRegistry
from system.cs.outcome import success
from system.lib.contracts.errors import ErrorSystem, Error
from system.lib.contracts.logging import LogSystem
from system.lib.adapter_registry import AdapterRegistry
from system.lib.mount_registry import MountRegistry
from system.state.engine import State
from system.library.adapters.mem import create_adapter as mem
from system.boot import Boot


def fixture():
    errors = ErrorSystem()
    logging = LogSystem()
    iam = IAM({"users": {"u": {"groups": ["g"]}, "v": {"groups": []}},
               "groups": {"g": {}}},
              lambda token: {"session-u": "u", "session-v": "v"}.get(token),
              lambda snapshot: True)
    policy = {
        "commands": {name: {"execute": {"all": True}}
                     for name in ("get", "set", "ls", "delete")},
        "resources": {"#STORE:public": {"read": {"all": True}},
                      "#STORE:public:value": {"write": {"group": ["g"]}},
                      "#STORE": {"read": {"all": True}}}}
    # Exact fixture lineage deliberately excludes the private child from
    # the public grant; root grant is removed for that separate test.
    policy["resources"].pop("#STORE")
    ac = AccessCore("local", policy, iam.resolve, lambda resource: (resource,),
                    lambda *args: "allow")
    adapters = AdapterRegistry(errors)
    adapters.register("mem", mem, interfaces=("storage", "navigation"))
    adapters.seal()
    mounts = MountRegistry(errors, adapters, ("$MEM", "#STORE"), ("$MEM", "#STORE"))
    mounts.configure({name: {"adapter": "mem", "config": {}}
                      for name in ("$MEM", "#STORE")})
    state = State(errors, mounts, "$MEM", True)
    state.set("#STORE:public:value", 1)
    state.set("#STORE:public:private", 2)
    boundary = AccessBoundary(ac, errors)
    guarded = boundary.guarded_state(state, lambda mount, key:
                                     mount + ":" + key if key else mount)
    registry = CommandRegistry()
    registry.register("get", lambda raw, ctx: success(guarded.get_entry(raw)))
    registry.register("set", lambda raw, ctx: success(guarded.set(raw, 9)))
    registry.register("ls", lambda raw, ctx: success(guarded.list_entries(raw)))
    registry.register("delete", lambda raw, ctx: success(guarded.delete(raw)))
    registry.register("hidden", lambda raw, ctx: success("secret"))
    registry.seal()
    boundary.bind(registry, logging)
    return boundary, iam, ac, state, mounts


def test_commands():
    b, iam, ac, state, mounts = fixture()
    try:
        assert b.execute("get #STORE:public:value").is_failure()
        assert b.execute("hidden", "session-u").is_failure()
        assert b.execute("hidden", "session-u").error.record["code"] == "AC_DENIED"
        assert b.execute("unknown", "session-u").error.record["code"] == "AC_DENIED"
        assert "hidden" not in b.visible_commands("session-u")
        assert b.visible_commands("u") == ()
    finally:
        mounts.close()


def test_resources():
    b, iam, ac, state, mounts = fixture()
    try:
        policy = ac.snapshot()
        policy["resources"]["#STORE:public:value"]["read"] = {"all": True}
        ac.replace_policy(policy)
        assert b.execute("get #STORE:public:value", "session-u").value == (True, 1)
        assert b.execute("get #STORE:public:private", "session-u").is_failure()
        assert b.execute("set #STORE:public:value", "session-v").is_failure()
        assert state.get_entry("#STORE:public:value") == (True, 1)
        assert not b.execute("set #STORE:public:value", "session-u").is_failure()
        assert state.get_entry("#STORE:public:value") == (True, 9)
        assert b.execute("ls #STORE:public", "session-u").value == ["value"]
        assert b.execute("delete #STORE:public:value", "session-u").is_failure()
        assert b.execute("get #STORE:public:value").is_failure()
    finally:
        mounts.close()


def test_revocation():
    b, iam, ac, state, mounts = fixture()
    try:
        assert not b.execute("set #STORE:public:value", "session-u").is_failure()
        iam.delete_group("g")
        assert b.execute("set #STORE:public:value", "session-u").is_failure()
        iam.remove_user("u")
        assert b.visible_commands("session-u") == ()
    finally:
        mounts.close()


def test_ancestor():
    ac = AccessCore("local", {"commands": {"get": {"execute": {"all": True}}},
                              "resources": {}},
                    lambda token: ("u", ()) if token == "valid" else None,
                    lambda resource: (resource,), lambda *args: "allow",
                    (lambda *args: "deny",))
    assert ac.command("valid", "get") == "deny"


def test_boot_required():
    config = {"state": {"bindings": {"$MEM": {"adapter": "mem", "config": {}}},
                        "backend": "mem"},
              "event": {"capacity": 4}, "runner": {"capacity": 4},
              "ac": {"enabled": True}}
    boot = Boot("CP", ".", ("$MEM",), (), "$MEM",
                {"mem": (mem, ("storage", "navigation"))},
                lambda *args: (), lambda *args: ({}, {}, {}),
                lambda *args: True, reader=lambda path: json.dumps(config),
                script_reader=lambda root: None)
    try:
        boot.start()
    except Error as error:
        assert error.record["code"] == "BOOT_AC_REQUIRED"
        assert boot.status() == "failed"
    else:
        raise AssertionError("Required AC silently omitted")


AC_CASES = (("AC.commands", test_commands),
            ("AC.resources", test_resources),
            ("AC.revocation", test_revocation),
            ("AC.ancestor", test_ancestor),
            ("AC.boot_required", test_boot_required))
