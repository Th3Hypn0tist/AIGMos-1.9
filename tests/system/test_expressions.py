# deps: ["BOOT", "HC.CS", "AC", "MEM"]
# libs: ["ERROR", "LOGGING", "EXP"]
# target: CP
"""Native EXP candidate regressions; execute on owner Linux target."""
import json
from system.boot import Boot
from system.cm.accesscore.boundary import AccessBoundary
from system.cm.accesscore.engine import AccessCore
from system.library.adapters.mem import create_adapter as mem
from system.library.commands.basic import register
from system.lib.expressions import Expressions
from system.hc.cs.outcome import success
from system.lib.contracts.errors import ErrorSystem, Error


def fixture(selected=True, ac=False, definitions=None, exp_config=None):
    if definitions is None:
        definitions = {"value": "get $value", "nested": "get ?value",
                       "cycle": "get ?cycle", "write": "set $value 9",
                       "unknown": "unknown", "empty": "empty",
                       "bad": [], "nested_write": "nested_write",
                       "unclassified": "unclassified", "direct": "direct",
                       "multiline": "get $value\nset $value 9",
                       "publish": "cp ?value $result"}
    config = {"state": {"bindings": {"$MEM": {"adapter": "mem", "config": {}}},
                        "backend": "mem"},
              "event": {"capacity": 4}, "runner": {"capacity": 4}}
    if selected:
        config["exp"] = ({"source": "fixture", "path": "definitions"}
                         if exp_config is None else exp_config)
    if ac:
        config["ac"] = {"enabled": True}
    hits = []
    authority = []

    def access_setup(root, components, state, errors):
        state.set("$value", False)
        policy = {"commands": {name: {"execute": {"all": True}}
                   for name in ("get", "set", "cp", "empty", "direct", "nested_write")},
                  "resources": {name: {"read": {"all": True}}
                   for name in ("?value", "?nested", "?write", "?direct", "?nested_write", "?publish", "$value", "$result")}}
        policy["resources"]["$value"]["write"] = {"all": True}
        policy["resources"]["$result"]["write"] = {"all": True}
        engine = AccessCore("local", policy,
            lambda token: ("u", ()) if token == "valid" else None,
            lambda resource: (resource,), lambda *args: "allow")
        authority.append(engine)
        boundary = AccessBoundary(engine, errors)
        return boundary, boundary.guarded_state(state, lambda mount, key: key)

    def contextual(registry, state, ter, expose, root, components, errors, execute, authorize):
        def source(path):
            assert path == "definitions"
            def lookup(name):
                hits.append(name)
                return definitions.get(name)
            return lookup
        expressions = Expressions(root["exp"], {"fixture": source}, execute,
                                  authorize, lambda address: address, errors)
        def blocked(raw, context):
            hits.append("HANDLER")
            return success(1)
        def redact(raw):
            hits.append("REDACTOR")
            return "[REDACTED]"
        registry.register("unclassified", blocked, redact=redact)
        registry.register("empty", lambda raw, ctx: success(), effect="result")
        registry.register("nested_write", lambda raw, ctx: execute("set $value 9"), effect="read")
        registry.register("direct", lambda raw, ctx: success(state.set("$value", 9)),
                          effect="write" if not ac else "read")
        return register(registry, errors, state, ter, expose, expressions)

    boot = Boot("CP", ".", ("$MEM",), (), "$MEM",
                {"mem": (mem, ("storage", "navigation"))},
                None if selected else lambda registry, state, ter, expose:
                    register(registry, ErrorSystem(), state, ter, expose),
                lambda *args: ({}, {}, {}), lambda *args: True,
                reader=lambda path: json.dumps(config), script_reader=lambda root: None,
                access_setup=access_setup if ac else None,
                contextual_command_setup=contextual if selected else None)
    boot.start()
    return boot, hits, authority


def test_results():
    boot, hits, _ = fixture()
    try:
        for encoded, expected in (("false", False), ("0", 0), ("null", None),
                                  ('"ERROR"', "ERROR"), ('"OK"', "OK"), ("[]", [])):
            boot.execute("set $value " + encoded).require_success()
            result = boot.execute("get ?nested")
            assert not result.is_failure() and result.payload_present
            assert type(result.value) is type(expected) and result.value == expected
        assert hits == ["nested", "value"] * 6
        # Exact present-null assignment is not a missing source.
        boot.execute("set $source null").require_success()
        boot.execute("set $copied = $source").require_success()
        result = boot.execute("get $copied")
        assert result.payload_present and result.value is None
        result = boot.execute("set $copied = $missing")
        assert result.is_failure() and result.error.record["code"] == "STATE_MISSING"
        assert boot.execute("get $copied").value is None
    finally:
        boot.close()


def test_publication():
    boot, _, _ = fixture()
    try:
        for encoded, expected in (("false", False), ("0", 0), ("null", None),
                                  ('"ERROR"', "ERROR"), ("[]", []), ("{}", {})):
            boot.execute("set $value " + encoded).require_success()
            boot.execute("cp ?nested $result").require_success()
            result = boot.execute("get $result")
            assert result.payload_present and type(result.value) is type(expected)
            assert result.value == expected
        for expression, code in (("?missing", "EXP_MISSING"),
                                 ("?empty", "EXP_RESULT"),
                                 ("?write", "CS_EFFECT"),
                                 ("?cycle", "EXP_RECURSION")):
            result = boot.execute("cp " + expression + " $result")
            assert result.is_failure() and result.error.record["code"] == code
            assert boot.execute("get $result").value == {}
        assert boot.execute("get ?publish").error.record["code"] == "CS_EFFECT"
        assert boot.execute("get $result").value == {}
    finally:
        boot.close()

    boot, hits, authority = fixture(ac=True)
    try:
        boot.execute("cp ?value $result", "valid").require_success()
        assert boot.execute("get $result", "valid").value is False
        policy = authority[0].snapshot()
        policy["resources"]["$result"].pop("write")
        authority[0].replace_policy(policy)
        boot.execute("set $value 7", "valid").require_success()
        assert boot.execute("cp ?value $result", "valid").error.record["code"] == "AC_DENIED"
        assert boot.execute("get $result", "valid").value is False
        policy["resources"].pop("?value")
        authority[0].replace_policy(policy)
        before = list(hits)
        assert boot.execute("cp ?value $result", "valid").error.record["code"] == "AC_DENIED"
        assert hits == before
    finally:
        boot.close()


def test_failures():
    boot, hits, _ = fixture()
    try:
        for name, code in (("value:child", "EXP_MISSING"), ("bad", "EXP_DEFINITION"),
                           ("cycle", "EXP_RECURSION"), ("empty", "EXP_RESULT"),
                           ("unknown", "CS_UNKNOWN"), ("value:", "EXP_ADDRESS"),
                           ("multiline", "EXP_DEFINITION")):
            result = boot.execute("get ?" + name)
            assert result.is_failure() and result.error.record["code"] == code
        boot.execute("set $value 1").require_success()
        assert boot.execute("get ?value").value == 1
    finally:
        boot.close()


def test_effects():
    boot, hits, _ = fixture()
    try:
        boot.execute("set $value 1").require_success()
        for name in ("write", "nested_write", "unclassified", "direct"):
            result = boot.execute("get ?" + name)
            assert result.is_failure() and result.error.record["code"] == "CS_EFFECT"
        assert "HANDLER" not in hits and "REDACTOR" not in hits
        assert boot.execute("get $value").value == 1
        boot.execute("set $value 2").require_success()
        assert boot.execute("get ?value").value == 2
    finally:
        boot.close()


def test_access():
    boot, hits, authority = fixture(ac=True)
    try:
        assert boot.execute("get ?value").error.record["code"] == "AC_DENIED"
        assert boot.execute("get ?unknown", "valid").error.record["code"] == "AC_DENIED"
        assert hits == []
        assert boot.execute("get ?nested", "valid").value is False
        for name in ("write", "nested_write", "direct"):
            result = boot.execute("get ?" + name, "valid")
            assert result.is_failure() and result.error.record["code"] == "CS_EFFECT"
        policy = authority[0].snapshot()
        policy["resources"].pop("$value")
        authority[0].replace_policy(policy)
        assert boot.execute("get ?value", "valid").error.record["code"] == "AC_DENIED"
        policy["resources"]["$value"] = {"read": {"all": True}}
        policy["commands"].pop("set")
        authority[0].replace_policy(policy)
        assert boot.execute("get ?write", "valid").error.record["code"] == "AC_DENIED"
        assert boot.execute("get ?value", "valid").value is False
    finally:
        boot.close()


def test_unselected():
    boot, _, _ = fixture(selected=False)
    try:
        assert boot.execute("get ?value").is_failure()
        assert boot.execute("cp ?value $result").is_failure()
        assert boot.execute("get $result").is_failure()
        boot.execute("set $value 0").require_success()
        assert boot.execute("get $value").value == 0
    finally:
        boot.close()


def test_config():
    for config in ({}, {"source": "missing", "path": "definitions"},
                   {"source": "fixture", "path": ""}):
        try:
            fixture(exp_config=config)
        except Error as error:
            assert error.record["code"] == "EXP_CONFIG"
        else:
            raise AssertionError("Invalid selected EXP configuration accepted")


EXP_CASES = (("EXP.results", test_results), ("EXP.publication", test_publication),
             ("EXP.failures", test_failures),
             ("EXP.effects", test_effects), ("EXP.access", test_access),
             ("EXP.unselected", test_unselected), ("EXP.config", test_config))
