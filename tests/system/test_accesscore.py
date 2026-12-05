# deps: ["HC.CS", "HC.STATE", "IAM", "AC", "BOOT", "MEM"]
# libs: ["ERROR", "LOGGING"]
# target: CP
"""Native AccessCore candidate boundary tests; run on the target."""
import json
import os
import tempfile
from system.accesscore.activation_cp import persist_activation
from system.library.commands.basic import register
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


def activation_boot(root, writer=persist_activation):
    def setup(config, components, state, errors):
        ac = AccessCore("local", {
            "commands": {"get": {"execute": {"all": True}}},
            "resources": {"$value": {"read": {"all": True}}}},
            lambda token: ("u", ()) if token == "valid" else None,
            lambda resource: (resource,), lambda *args: "allow")
        boundary = AccessBoundary(ac, errors)
        state.set("$value", 7)
        return boundary, boundary.guarded_state(state, lambda mount, key: key)
    return Boot("CP", root, ("$MEM",), (), "$MEM",
                {"mem": (mem, ("storage", "navigation"))},
                lambda registry, state, ter, expose: register(
                    registry, ErrorSystem(), state, ter, expose),
                lambda *args: ({}, {}, {}), lambda *args: True,
                script_reader=lambda root: None, access_setup=setup,
                persist_activation=writer)


def activation_config(root):
    config = {"state": {"bindings": {"$MEM": {"adapter": "mem", "config": {}}},
                        "backend": "mem"},
              "event": {"capacity": 4}, "runner": {"capacity": 4},
              "ac": {"enabled": False}}
    with open(os.path.join(root, "config.json"), "w") as stream:
        json.dump(config, stream)
    return config


def test_activation_restart():
    with tempfile.TemporaryDirectory() as root:
        expected = activation_config(root)
        boot = activation_boot(root)
        try:
            boot.start()
            assert boot.execute("get $value").value == 7
            assert boot.execute("ac.activate extra").is_failure()
            assert not boot.execute("ac.activate").is_failure()
            assert boot.execute("get $value").is_failure()
            assert boot.execute("get $value", "valid").value == 7
            assert boot.execute("ac.activate", "valid").is_failure()
            assert boot.execute("ac.deactivate", "valid").is_failure()
            assert boot.execute("run.start r", "valid").is_failure()
        finally:
            boot.close()
        expected["ac"]["enabled"] = True
        with open(os.path.join(root, "config.json")) as stream:
            assert json.load(stream) == expected
        boot = activation_boot(root)
        try:
            boot.start()
            assert boot.execute("get $value").is_failure()
            assert boot.execute("get $value", "valid").value == 7
        finally:
            boot.close()


def test_activation_failure():
    with tempfile.TemporaryDirectory() as root:
        activation_config(root)
        boot = activation_boot(root, lambda *args: False)
        try:
            boot.start()
            assert boot.execute("get $value").value == 7
            assert boot.execute("ac.activate").is_failure()
            assert boot.execute("get $value", "valid").is_failure()
            assert boot.execute("ac.activate").is_failure()
        finally:
            boot.close()


def test_activation_stale_config():
    with tempfile.TemporaryDirectory() as root:
        expected = activation_config(root)
        changed = dict(expected)
        changed["event"] = {"capacity": 8}
        path = os.path.join(root, "config.json")
        with open(path, "w") as stream:
            json.dump(changed, stream)
        assert persist_activation(root, expected) is False
        with open(path) as stream:
            assert json.load(stream) == changed


AC_CASES += (("AC.activation_restart", test_activation_restart),
             ("AC.activation_failure", test_activation_failure),
             ("AC.activation_stale_config", test_activation_stale_config))



def test_nested_scope():
    errors = ErrorSystem()
    ac = AccessCore("local", {"commands": {
        "outer": {"execute": {"all": True}},
        "inner": {"execute": {"user": ["u"]}}}, "resources": {}},
        lambda token: (token, ()) if token in ("u", "v") else None,
        lambda resource: (resource,), lambda *args: "allow")
    b = AccessBoundary(ac, errors)
    registry = CommandRegistry()
    saved = []
    def outer(raw, ctx):
        saved.append(b.nested_executor())
        return saved[-1](raw)
    registry.register("outer", outer)
    registry.register("inner", lambda raw, ctx: success("ok"))
    registry.seal()
    b.bind(registry, LogSystem())
    assert b.execute("outer inner", "u").value == "ok"
    assert b.execute("outer inner", "v").is_failure()
    try:
        saved[0]("inner")
    except Error as error:
        assert error.record["code"] == "AC_CONTEXT"
    else:
        raise AssertionError("Expired nested executor accepted")


def test_nested_activation():
    errors = ErrorSystem()
    b = AccessBoundary(None, errors)
    registry = CommandRegistry()
    writes = []
    b.prepare_activation(registry, False, lambda: writes.append(True) or True)
    registry.register("outer", lambda raw, ctx: b.nested_executor()(raw))
    registry.seal()
    b.bind(registry, LogSystem())
    assert b.execute("outer ac.activate").is_failure()
    assert writes == []
    assert not b.execute("ac.activate").is_failure()
    assert writes == [True]


def ter_boot(root, live, trigger=True):
    def setup(config, components, state, errors):
        ac = AccessCore("local", {"commands": {
            name: {"execute": {"all": True}}
            for name in ("get", "set", "state.eq", "run.start", "event.emit")},
            "resources": {
                "$flag": {"read": {"all": True}, "write": {"all": True}},
                "$value": {"read": {"all": True}, "write": {"user": ["u"]}},
                "$second": {"read": {"all": True}, "write": {"user": ["u"]}},
                "#TER:event:e": {"write": {"all": True}},
                "#TER:runner:r": {"write": {"all": True}}}},
            lambda token: (token, ()) if token in live else None,
            lambda resource: (resource,), lambda *args: "allow")
        state.set("$flag", False)
        state.set("$value", 0)
        state.set("$second", 0)
        b = AccessBoundary(ac, errors)
        return b, b.guarded_state(state, lambda mount, key: key)
    return Boot("CP", root, ("$MEM",), (), "$MEM",
                {"mem": (mem, ("storage", "navigation"))},
                lambda registry, state, ter, expose: register(
                    registry, ErrorSystem(), state, ter, expose),
                lambda *args: ({"t": ("state.eq $flag true", "e")} if trigger else {},
                               {"e": "r"}, {"r": ["set $value 1", "set $second 2"]}),
                lambda *args: True, script_reader=lambda root: None,
                access_setup=setup, ter_context_setup=lambda b, root, components:
                    b.ter_context(lambda name: "u", lambda kind, name:
                                  "#TER:" + kind + ":" + name))


def active_config(root):
    config = activation_config(root)
    config["ac"]["enabled"] = True
    with open(os.path.join(root, "config.json"), "w") as stream:
        json.dump(config, stream)


def test_ter_actor():
    with tempfile.TemporaryDirectory() as root:
        active_config(root)
        boot = ter_boot(root, {"u", "v"})
        try:
            boot.start()
            assert boot.execute("run.start r").is_failure()
            assert not boot.execute("run.start r", "u").is_failure()
            assert not boot.execute("event.emit e", "v").is_failure()
            for _ in range(8):
                boot.step()
            assert boot.execute("get $value", "u").value == 0
            assert not boot.execute("set $flag true", "v").is_failure()
            for _ in range(12):
                boot.step()
            assert boot.execute("get $value", "v").value == 1
            assert boot.execute("get $second", "v").value == 2
        finally:
            boot.close()


def test_ter_revocation():
    with tempfile.TemporaryDirectory() as root:
        active_config(root)
        live = {"u", "v"}
        boot = ter_boot(root, live, trigger=False)
        try:
            boot.start()
            assert not boot.execute("run.start r", "v").is_failure()
            assert not boot.execute("event.emit e", "u").is_failure()
            for _ in range(4):
                boot.step()
            assert boot.execute("get $value", "v").value == 1
            live.remove("u")
            for _ in range(8):
                boot.step()
            assert boot.execute("get $second", "v").value == 0
        finally:
            boot.close()


AC_CASES += (("AC.nested_scope", test_nested_scope),
             ("AC.nested_activation", test_nested_activation),
             ("AC.ter_actor", test_ter_actor),
             ("AC.ter_revocation", test_ter_revocation))
