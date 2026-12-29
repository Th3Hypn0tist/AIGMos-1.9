# deps: ["HC.CS", "HC.STATE", "IAM", "AC", "BOOT", "MEM", "SQLITE"]
# libs: ["ERROR", "LOGGING"]
# target: CP
"""Native AccessCore candidate boundary tests; run on the target."""
import json
import os
import tempfile
from system.cm.accesscore.activation_cp import persist_activation
from system.library.commands.basic import register
from system.cm.accesscore.engine import AccessCore
from system.cm.accesscore.boundary import AccessBoundary
from system.cm.iam.engine import IAM
from system.hc.cs.command_registry import CommandRegistry
from system.hc.cs.outcome import success
from system.lib.contracts.errors import ErrorSystem, Error
from system.lib.contracts.logging import LogSystem
from system.lib.adapter_registry import AdapterRegistry
from system.lib.mount_registry import MountRegistry
from system.hc.state.engine import State
from system.library.adapters.mem import create_adapter as mem
from system.boot import Boot


def fixture(basic=False):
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
    if not basic:
        policy["commands"]["complete"] = {"execute": {"all": True}}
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
    if basic:
        register(registry, errors, guarded, None, None)
        boundary.prepare_activation(registry, True, None)
    else:
        registry.register("get", lambda raw, ctx: success(guarded.get_entry(raw)))
        registry.register("set", lambda raw, ctx: success(guarded.set(raw, 9)))
        registry.register("ls", lambda raw, ctx: success(guarded.list_entries(raw)))
        registry.register("complete", lambda raw, ctx: success(guarded.list_entries_complete(raw)))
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
        denied = b.execute("complete #STORE:public", "session-u")
        assert denied.is_failure() and denied.error.record["code"] == "AC_DENIED"
        assert "private" not in denied.error.record["message"]
        policy = ac.snapshot()
        policy["resources"]["#STORE:public:private"] = {"read": {"user": ["u"]}}
        ac.replace_policy(policy)
        assert set(b.execute("complete #STORE:public", "session-u").value) == {"value", "private"}
        assert b.execute("complete #STORE:public", "session-v").is_failure()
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
    os.makedirs(os.path.join(root, "config"), exist_ok=True)
    with open(os.path.join(root, "config", "config.json"), "w") as stream:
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
        with open(os.path.join(root, "config", "config.json")) as stream:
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
        path = os.path.join(root, "config", "config.json")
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
    with open(os.path.join(root, "config", "config.json"), "w") as stream:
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



def management_fixture(authority, writer=None, iam_writer=None, ancestors=(),
                       policy=None, identities=None):
    from system.cm.accesscore.resources import ResourceRegistry
    from system.library.commands.security import register as security_register
    errors = ErrorSystem()
    if identities is None:
        identities = {"users": {"admin": {"groups": []}, "u": {"groups": []}},
                      "groups": {"g": {}}}
    iam = IAM(identities, lambda token: token if token in ("admin", "u") else None,
              iam_writer if iam_writer is not None else lambda data: True)
    declarations = ResourceRegistry()
    declarations.register("#DATA", ("read",))
    declarations.register("#DATA:child", ("read",))
    declarations.seal()
    saved = []
    if policy is None:
        policy = {"commands": {name: {"execute": {"all": True}}
                   for name in ("ac.grant", "ac.revoke", "iam.memberships.set",
                                "read", "outer")}, "resources": {}}
    ac = AccessCore("local", policy, iam.resolve,
        lambda resource: ("#DATA", resource) if resource == "#DATA:child" else (resource,),
        lambda *args: "allow", ancestors,
        resource_actions=declarations.allows,
        persist=writer if writer is not None else lambda data: saved.append(data) or True)
    boundary = AccessBoundary(ac, errors)
    registry = CommandRegistry()
    registry.register("read", lambda raw, ctx:
                      success(boundary._resource_allowed("read", raw)))
    registry.register("outer", lambda raw, ctx: boundary.nested_executor()(raw))
    security_register(registry, errors, boundary, ac, iam, authority)
    registry.seal()
    boundary.bind(registry, LogSystem())
    return boundary, ac, iam, saved


def test_resource_declarations():
    from system.cm.accesscore.resources import ResourceRegistry
    r = ResourceRegistry()
    r.register("#DATA", ("read",))
    assert not r.allows("#DATA", "read")
    r.seal()
    assert r.allows("#DATA", "read")
    assert not r.allows("#DATA", "write")
    assert not r.allows("#DATA:child", "read")
    try:
        r.register("#OTHER", ("read",))
    except ValueError:
        pass
    else:
        raise AssertionError("Sealed declarations changed")
    b, ac, iam, saved = management_fixture(lambda *args: True)
    assert b.execute("read #DATA", "u").value is False
    assert b.execute("ac.grant resources #DATA write user u", "admin").is_failure()
    assert b.execute("ac.grant resources #DATA:missing read user u", "admin").is_failure()
    assert b.execute("ac.grant commands missing execute user u", "admin").is_failure()
    assert b.execute("ac.grant resources #DATA read user missing", "admin").is_failure()
    assert saved == []


def test_management_grants():
    def authority(actor, command, details):
        return actor == "admin" and details == ("resources", "#DATA", "read", "user", "u")
    b, ac, iam, saved = management_fixture(authority)
    assert b.execute("ac.grant resources #DATA read user u", "u").is_failure()
    assert b.execute("ac.grant resources #DATA read all", "admin").is_failure()
    assert b.execute("ac.grant resources #DATA read user u").is_failure()
    assert not b.execute("ac.grant resources #DATA read user u", "admin").is_failure()
    assert b.execute("read #DATA", "u").value is True
    assert b.execute("read #DATA:child", "u").value is True
    assert b.execute("read #DATA:missing", "u").value is False
    assert b.execute("read #DATA", "admin").value is False
    assert saved[-1] == ac.snapshot()
    assert not b.execute("ac.revoke resources #DATA read user u", "admin").is_failure()
    assert b.execute("read #DATA", "u").value is False
    assert b.execute("read #DATA:child", "u").value is False
    assert saved[-1]["resources"] == {}


def test_management_membership():
    def authority(actor, command, details):
        return actor == "admin" and (
            (command == "iam.memberships.set" and details[0] == "u")
            or details == ("resources", "#DATA", "read", "group", "g"))
    b, ac, iam, saved = management_fixture(authority)
    assert not b.execute("ac.grant resources #DATA read group g", "admin").is_failure()
    assert b.execute("read #DATA", "u").value is False
    assert b.execute('iam.memberships.set u ["g"]', "u").is_failure()
    assert b.execute('iam.memberships.set admin ["g"]', "admin").is_failure()
    assert b.execute('iam.memberships.set u ["missing"]', "admin").is_failure()
    assert not b.execute('iam.memberships.set u ["g"]', "admin").is_failure()
    assert iam.resolve("u") == ("u", ("g",))
    assert b.execute("read #DATA", "u").value is True
    assert not b.execute('iam.memberships.set u []', "admin").is_failure()
    assert iam.resolve("u") == ("u", ())
    assert b.execute("read #DATA", "u").value is False


def test_management_uncertain():
    b, ac, iam, saved = management_fixture(lambda *args: True, writer=lambda data: False)
    assert b.execute("ac.grant resources #DATA read user u", "admin").is_failure()
    assert b.execute("read #DATA", "admin").is_failure()
    b, ac, iam, saved = management_fixture(lambda *args: True, iam_writer=lambda data: False)
    assert b.execute('iam.memberships.set u ["g"]', "admin").is_failure()
    assert iam.resolve("u") is None
    assert b.execute("read #DATA", "admin").is_failure()


def test_management_parent():
    b, ac, iam, saved = management_fixture(lambda *args: True,
                                         ancestors=(lambda *args: "allow",))
    assert b.execute("ac.grant resources #DATA read user u", "admin").is_failure()
    assert saved == []


def test_management_nested():
    b, ac, iam, saved = management_fixture(lambda *args: True)
    assert b.execute("outer ac.grant resources #DATA read user u", "admin").is_failure()
    assert b.execute('outer iam.memberships.set u ["g"]', "admin").is_failure()
    assert saved == []
    assert iam.resolve("u") == ("u", ())


def test_management_command():
    b, ac, iam, saved = management_fixture(lambda actor, *args: actor == "admin")
    assert not b.execute("ac.revoke commands read execute all", "admin").is_failure()
    assert b.execute("read #DATA", "u").is_failure()
    assert "read" not in b.visible_commands("u")
    assert not b.execute("ac.grant commands read execute user u", "admin").is_failure()
    assert "read" in b.visible_commands("u")
    assert "read" not in b.visible_commands("admin")
    assert b.execute("read #DATA", "u").value is False


def test_management_restart():
    from system.lib.private_store import PrivateStore
    from system.library.adapters.sqlite import create_adapter
    with tempfile.TemporaryDirectory() as root:
        path = os.path.join(root, "security.sqlite")
        adapter = create_adapter(path)
        try:
            a = PrivateStore(adapter, "ac", "local")
            i = PrivateStore(adapter, "iam", "local")
            _, ac, iam, _ = management_fixture(lambda *args: True)
            a.provision(ac.snapshot())
            i.provision(iam.snapshot())
            b, ac, iam, _ = management_fixture(lambda actor, *args: actor == "admin",
                writer=a.save, iam_writer=i.save, policy=a.load(), identities=i.load())
            assert not b.execute("ac.grant resources #DATA read group g", "admin").is_failure()
            assert not b.execute('iam.memberships.set u ["g"]', "admin").is_failure()
        finally:
            adapter.close()
        adapter = create_adapter(path)
        try:
            a = PrivateStore(adapter, "ac", "local")
            i = PrivateStore(adapter, "iam", "local")
            b, ac, iam, _ = management_fixture(lambda actor, *args: actor == "admin",
                writer=a.save, iam_writer=i.save, policy=a.load(), identities=i.load())
            assert b.execute("read #DATA", "u").value is True
            assert b.execute("read #DATA", "admin").value is False
            assert not b.execute("ac.revoke resources #DATA read group g", "admin").is_failure()
            assert b.execute("read #DATA", "u").value is False
            assert a.load()["resources"] == {}
        finally:
            adapter.close()


AC_CASES += (("AC.resource_declarations", test_resource_declarations),
             ("AC.management_grants", test_management_grants),
             ("AC.management_membership", test_management_membership),
             ("AC.management_uncertain", test_management_uncertain),
             ("AC.management_parent", test_management_parent),
             ("AC.management_nested", test_management_nested),
             ("AC.management_command", test_management_command),
             ("AC.management_restart", test_management_restart))


def test_assignment_boundary():
    b, iam, ac, state, mounts = fixture(basic=True)
    target = "#STORE:public:value"
    source = "#STORE:public:private"
    try:
        # Same command permission and write resource as explicit set.
        assert b.execute(target + " = blocked", "session-v").is_failure()
        assert b.execute(target + " = blocked").is_failure()
        assert state.get_entry(target) == (True, 1)
        assert not b.execute(target + " = allowed", "session-u").is_failure()
        assert state.get_entry(target) == (True, "allowed")
        # A permitted destination must not expose an unreadable source.
        assert b.execute(target + " = " + source, "session-u").is_failure()
        assert state.get_entry(target) == (True, "allowed")
        policy = ac.snapshot()
        policy["resources"][source] = {"read": {"user": ["u"]}}
        ac.replace_policy(policy)
        assert not b.execute(target + " = " + source, "session-u").is_failure()
        assert state.get_entry(target) == (True, 2)
        restricted = b.execute_authenticated(target + " = denied", "session-u",
                                             restricted=True)
        assert restricted.is_failure() and restricted.error.record["code"] == "CS_EFFECT"
        policy = ac.snapshot()
        del policy["commands"]["set"]
        ac.replace_policy(policy)
        assert b.execute(target + " = blocked", "session-u").is_failure()
        assert state.get_entry(target) == (True, 2)
    finally:
        mounts.close()


AC_CASES += (("AC.assignment_boundary", test_assignment_boundary),)


def test_management_source_bindings():
    from system.library.commands.security import register as security_register
    registry = CommandRegistry()
    security_register(registry, ErrorSystem(), object(), object(), object(),
                      lambda *args: False)
    registry.seal()
    expected = ("ac.grant", "ac.revoke", "iam.memberships.set")
    assert registry.names() == expected
    for name in expected:
        assert registry.source_path(name) == (
            "/system/library/commands/" + name.replace(".", "/") + ".py")
        assert registry.effect(name) == "control"
    assert registry.resolve("ac") is None
    assert registry.resolve("iam.memberships") is None
    assert registry.resolve("security") is None


AC_CASES += (("AC.management_source_bindings", test_management_source_bindings),)


def test_diagnostic_actor_modes():
    for mode in ("off", "cs", "ac"):
        logging = LogSystem(mode=mode, ac_active=True)
        errors = ErrorSystem(failed_cs_sink=logging.record_failure)
        ac = AccessCore("local", {"commands": {
            name: {"execute": {"all": True}} for name in ("ok", "lower", "outer")},
            "resources": {}},
            lambda token: ("local-u", ()) if token == "opaque-session" else None,
            lambda resource: (resource,), lambda *args: "allow")
        boundary = AccessBoundary(ac, errors)
        registry = CommandRegistry()
        registry.register("ok", lambda raw, ctx: success("OK"),
                          redact=lambda raw: "[SAFE]")
        def lower(raw, ctx):
            errors.fail("LOWER", "Expected failure", "STATE")
        registry.register("lower", lower)
        registry.register("outer", lambda raw, ctx:
                          boundary.nested_executor()("lower opaque-payload"))
        boundary.prepare_activation(registry, True, None)
        registry.seal()
        boundary.bind(registry, logging)
        assert not boundary.execute("ok opaque-payload", "opaque-session").is_failure()
        nested = boundary.execute("outer", "opaque-session")
        assert nested.is_failure() and nested.error.record["ac"] == "local-u"
        denied = boundary.execute("denied opaque-payload", "opaque-session")
        assert denied.is_failure() and denied.error.record["ac"] == "local-u"
        invalid = boundary.execute("ok", "invalid-session")
        assert invalid.is_failure() and "ac" not in invalid.error.record
        rows = errors.snapshot()
        assert len(rows) == 3 and rows[0]["cs"]["command"] == "lower"
        traces = logging.snapshot()
        failed = [row for row in traces if row["status"] == "ERROR"]
        assert [row["command"] for row in failed] == ["lower", "outer", "denied", "ok"]
        assert len({row["invocation_id"] for row in traces}) == len(traces)
        if mode == "ac":
            assert traces[0]["ac"] == "local-u"
            assert all(row["ac"] == "local-u" for row in failed[:3])
        else:
            assert all("ac" not in row for row in traces)
        assert "ac" not in failed[-1]
        assert len(traces) == (4 if mode == "off" else 5)
        assert "opaque-session" not in str(rows + traces)
        assert "opaque-payload" not in str(rows + traces)
        try:
            errors.fail("OUTSIDE", "Expected non-CS failure", "BOOT")
        except Error as error:
            assert "cs" not in error.record and "ac" not in error.record
        assert logging.snapshot() == traces

    # AC selected but runtime-disabled must not invent an authenticated actor.
    errors = ErrorSystem()
    logging = LogSystem()
    ac = AccessCore("local", {"commands": {}, "resources": {}},
                    lambda token: ("local-u", ()),
                    lambda resource: (resource,), lambda *args: "allow")
    boundary = AccessBoundary(ac, errors)
    registry = CommandRegistry()
    registry.register("fail", lambda raw, ctx:
                      errors.fail("LOWER", "Expected failure", "STATE"))
    boundary.prepare_activation(registry, False, lambda: True)
    registry.seal()
    boundary.bind(registry, logging)
    result = boundary.execute("fail", "opaque-session")
    assert result.is_failure() and "ac" not in result.error.record


AC_CASES += (("AC.diagnostic_actor_modes", test_diagnostic_actor_modes),)


def test_ordered_list_authorization():
    b, iam, ac, state, mounts = fixture(basic=True)
    try:
        state.set("&jobs", ["original"])
        assert b.execute("get &jobs", "session-u").is_failure()
        assert b.execute('set &jobs ["unauthorized"]', "session-u").is_failure()
        assert state.get_entry("&jobs") == (True, ["original"])
        policy = ac.snapshot()
        policy["resources"]["$MEM:&jobs"] = {
            "read": {"user": ["u"]}, "write": {"user": ["u"]}}
        ac.replace_policy(policy)
        assert b.execute("get &jobs", "session-u").value == ["original"]
        assert b.execute('set &jobs ["updated"]', "session-v").is_failure()
        assert not b.execute('set &jobs ["updated"]', "session-u").is_failure()
        assert state.get_entry("&jobs") == (True, ["updated"])
        assert b.execute("delete &jobs", "session-u").is_failure()
        assert state.get_entry("&jobs") == (True, ["updated"])
        assert b.execute("get &jobs --index 0", "session-v").is_failure()
        assert b.execute("delete &jobs --index 0", "session-v").is_failure()
        policy = ac.snapshot()
        policy["resources"]["$MEM:&jobs"] = {"read": {"user": ["u"]}}
        ac.replace_policy(policy)
        assert b.execute("get &jobs --index 0", "session-u").value == "updated"
        assert b.execute('set &jobs --index 0 "denied"', "session-u").is_failure()
        assert b.execute("delete &jobs --index 0", "session-u").is_failure()
        policy["resources"]["$MEM:&jobs"] = {"write": {"user": ["u"]}}
        ac.replace_policy(policy)
        assert b.execute('set &jobs --index 0 "denied"', "session-u").is_failure()
        assert b.execute("delete &jobs --index 0", "session-u").is_failure()
        assert state.get_entry("&jobs") == (True, ["updated"])
        policy["resources"]["$MEM:&jobs"] = {
            "read": {"user": ["u"]}, "write": {"user": ["u"]}}
        ac.replace_policy(policy)
        assert not b.execute('set &jobs --index 0 "allowed"', "session-u").is_failure()
        assert not b.execute("delete &jobs --index 0", "session-u").is_failure()
        assert state.get_entry("&jobs") == (True, [])
        # Ordinary active-AC storage deletion remains prohibited.
        assert b.execute("delete &jobs", "session-u").is_failure()
    finally:
        mounts.close()


AC_CASES += (("AC.ordered_list_authorization", test_ordered_list_authorization),)


def test_append_authorization():
    b, iam, ac, state, mounts = fixture(basic=True)
    try:
        state.set("&jobs", ["original"])
        policy = ac.snapshot()
        policy["commands"]["add"] = {"execute": {"all": True}}
        policy["resources"]["$MEM:&jobs"] = {"write": {"all": True}}
        ac.replace_policy(policy)
        assert b.execute("add &jobs denied-read", "session-u").is_failure()
        assert state.get_entry("&jobs") == (True, ["original"])
        policy["resources"]["$MEM:&jobs"] = {"read": {"all": True}}
        ac.replace_policy(policy)
        assert b.execute("add &jobs denied-write", "session-u").is_failure()
        assert state.get_entry("&jobs") == (True, ["original"])
        policy["resources"]["$MEM:&jobs"]["write"] = {"user": ["u"]}
        policy["resources"]["#STORE:public:value"]["read"] = {"all": True}
        ac.replace_policy(policy)
        assert b.execute("add &jobs denied-user", "session-v").is_failure()
        assert not b.execute('add &jobs "$literal"', "session-u").is_failure()
        assert state.get_entry("&jobs") == (True, ["original", "$literal"])
        state.set("#STORE:public:value", {"8": "old"})
        assert not b.execute("add #STORE:public:value new", "session-u").is_failure()
        assert state.get_entry("#STORE:public:value") == (True, {"8": "old", "9": "new"})
    finally:
        mounts.close()


AC_CASES += (("AC.append_authorization", test_append_authorization),)
