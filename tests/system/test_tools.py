# deps: ["HC.CS", "AC"]
# libs: ["ERROR", "LOGGING", "STRUCTURED"]
# target: CP
"""Native inert #T and selected restricted CS tool-call regressions."""
import json
import tempfile
from pathlib import Path
from system.lib.tools import Tools, project_read_tools
from system.library.tool_dispatch import ToolDispatch
from system.cm.accesscore.engine import AccessCore
from system.cm.accesscore.boundary import AccessBoundary
from system.hc.cs.command_registry import CommandRegistry
from system.hc.cs.outcome import success
from system.lib.contracts.errors import Error, ErrorSystem
from system.lib.contracts.logging import LogSystem

REF = "#T:analysis:compare"
RESOURCE = "$fixture"


def definition(ref=REF, **changes):
    row = {
        "kind": "AIGMOS_TOOL", "protocol": "AIGMOS_TOOL_V1",
        "version": 1, "id": ref[3:], "status": "active",
        "summary": "Compare fixed fixture value",
        "handler": {"kind": "command_module", "ref": "state.eq",
                    "arguments": [{"literal": RESOURCE}, {"json": "expected"}]},
        "input_schema": {"type": "object", "properties": {"expected": {"type": "string"}},
                         "required": ["expected"], "additionalProperties": False},
        "output_schema": {"type": "boolean"},
        "scope_contract": {"resources": [RESOURCE]},
        "effect_contract": {"effect_class": "read_only",
                            "confirmation_policy": "none_when_role_granted",
                            "dry_run_supported": True},
        "permission_contract": {"permissions": ["read"]},
        "runtime_limits": {"timeout_ms": 5000, "calls_per_minute": 4,
                           "concurrency": 1, "max_payload_size": 1024,
                           "max_output_size": 128, "retry": "none"},
        "audit_contract": {"required": True, "persistent": False}}
    row.update(changes)
    return row


def rejects(fn, expected=(ValueError, Error)):
    try:
        fn()
    except expected:
        return
    raise AssertionError("Expected failure")


def test_paths():
    with tempfile.TemporaryDirectory() as root:
        root = Path(root)
        user, system = root / "user", root / "system"
        user.mkdir()
        system.mkdir()
        branch = user / "analysis"
        branch.mkdir()
        (branch / ".lock").touch()
        file = branch / "compare.json"
        file.write_text(json.dumps(definition()), encoding="utf-8")
        system_ref = "#T:system:compare"
        (system / "compare.json").write_text(json.dumps(definition(system_ref)), encoding="utf-8")
        tools = Tools.from_roots(system, user)
        assert tools.expand([REF]) == (REF,)
        assert tools.expand(["#T:system"]) == (system_ref,)
        rejects(lambda: tools.expand(["#T:analysis"]))
        rejects(lambda: tools.expand(["#T"]))
        rejects(lambda: tools.expand(["#T:*"]))
        rejects(lambda: tools.resolve(REF + ".json"))
        (branch / ".lock").unlink()
        child = branch / "nested"
        child.mkdir()
        (child / ".lock").touch()
        nested = "#T:analysis:nested:compare"
        (child / "compare.json").write_text(json.dumps(definition(nested)), encoding="utf-8")
        tools = Tools.from_roots(system, user)
        assert tools.expand(["#T:analysis"]) == (REF, nested)
        rejects(lambda: tools.expand(["#T:analysis:nested"]))
        (branch / ".lock").write_text("invalid", encoding="utf-8")
        rejects(lambda: Tools.from_roots(system, user))
        (branch / ".lock").unlink()
        (user / "analysis.json").write_text(json.dumps(definition("#T:analysis")), encoding="utf-8")
        rejects(lambda: Tools.from_roots(system, user))
        (user / "analysis.json").unlink()
        (branch / "COMPARE.json").write_text(json.dumps(definition("#T:analysis:COMPARE")), encoding="utf-8")
        rejects(lambda: Tools.from_roots(system, user))
        (branch / "COMPARE.json").unlink()
        (user / "system").mkdir()
        rejects(lambda: Tools.from_roots(system, user))
        (user / "system").rmdir()
        (branch / "link.json").symlink_to(file)
        rejects(lambda: Tools.from_roots(system, user))


def test_definition():
    row = definition()
    tools = Tools({REF: row})
    row["handler"]["ref"] = "set"
    assert tools.resolve(REF)["handler"]["ref"] == "state.eq"
    data = 'value\nset $fixture false'
    name, raw = tools.bind_arguments(REF, {"expected": data})
    assert name == "state.eq" and "\n" not in raw
    assert raw.split(None, 1)[0] == RESOURCE
    assert json.loads(raw.split(None, 1)[1]) == data
    for args in ({}, {"expected": False}, {"expected": "x", "target": "$secret"}):
        rejects(lambda: tools.bind_arguments(REF, args))
    for row in (definition(id="wrong"), definition(secret="x"),
                definition(handler={"kind": "command_module", "ref": "state.eq",
                                    "arguments": [{"literal": "$fixture\nset x 0"}]}),
                definition(permission_contract={"permissions": ["write"]}),
                definition(input_schema={"type": "object"}),
                definition(effect_contract={"effect_class": "local_state_write"})):
        rejects(lambda: Tools({REF: row}))


def fixture():
    errors = ErrorSystem()
    sessions = {"token": "u", "other": "v"}
    policy = {"commands": {"admit": {"execute": {"all": True}},
                           "state.eq": {"execute": {"all": True}}},
              "resources": {REF: {"execute": {"user": ["u"]}},
                            RESOURCE: {"read": {"user": ["u"]}}}}
    ac = AccessCore("local", policy,
        lambda token: (sessions[token], ()) if token in sessions else None,
        lambda resource: (resource,), lambda *args: "allow")
    boundary = AccessBoundary(ac, errors)
    registry = CommandRegistry()
    captured, calls, audit = [], [], []
    def admit(raw, ctx):
        captured.append(boundary.capture_deferred("admit"))
        return success()
    def compare(raw, ctx):
        assert boundary.restricted()
        target, payload = raw.split(None, 1)
        assert target == RESOURCE
        boundary.authorize_resource("read", RESOURCE) or errors.fail("AC_DENIED", "Denied", "AC")
        calls.append(json.loads(payload))
        return success(False)
    registry.register("admit", admit, effect="control")
    registry.register("state.eq", compare, effect="compute")
    boundary.prepare_activation(registry, True, None)
    registry.seal()
    boundary.bind(registry, LogSystem())
    for token in ("token", "other"):
        boundary.execute("admit", token).require_success()
    row = definition()
    tools = Tools({REF: row})
    clock = [0]
    dispatch = ToolDispatch(tools, registry, {REF: row}, audit.append,
                            lambda ref, value: value, errors, lambda: clock[0])
    return dispatch, captured, calls, audit, ac, sessions, clock, registry, tools, errors


def test_authority():
    dispatch, actors, calls, audit, ac, sessions, _, _, _, _ = fixture()
    actor, other = actors
    try:
        assert dispatch.select([], actor) == []
        assert [x["symbol"] for x in dispatch.select([REF], actor)] == [REF]
        assert dispatch.select([REF], other) == []
        rejects(lambda: dispatch.invoke([], REF, {"expected": "x"}, actor))
        rejects(lambda: dispatch.invoke([REF], REF, {"expected": "x"}, other))
        assert not calls
        assert dispatch.invoke([REF], REF, {"expected": "x"}, actor).value is False
        assert calls == ["x"]
        assert [a["status"] for a in audit] == ["start", "ok"]
        assert all("expected" not in a and "token" not in repr(a) for a in audit)
        policy = ac.snapshot()
        policy["commands"].pop("state.eq")
        ac.replace_policy(policy)
        assert dispatch.select([REF], actor) == []
        rejects(lambda: dispatch.invoke([REF], REF, {"expected": "x"}, actor))
        sessions["token"] = "v"
        assert dispatch.select([REF], actor) == []
    finally:
        for actor in actors:
            actor.close()


def test_limits_and_binding():
    dispatch, actors, calls, audit, _, _, clock, registry, tools, errors = fixture()
    actor = actors[0]
    try:
        assert dispatch.invoke([REF], REF, {"expected": "x"}, actor, dry_run=True).value["effect"] == "read_only"
        assert not calls
        for _ in range(3):
            assert dispatch.invoke([REF], REF, {"expected": "x"}, actor).value is False
        rejects(lambda: dispatch.invoke([REF], REF, {"expected": "x"}, actor))
        assert len(calls) == 3
        clock[0] = 60
        assert dispatch.invoke([REF], REF, {"expected": "x"}, actor).value is False
        wrong = definition(summary="Changed descriptor")
        denied = ToolDispatch(tools, registry, {REF: wrong}, audit.append,
                              lambda ref, value: value, errors)
        assert denied.select([REF], actor) == []
        rejects(lambda: denied.invoke([REF], REF, {"expected": "x"}, actor))
        invalid = ToolDispatch(tools, registry, {REF: definition()}, audit.append,
                               lambda ref, value: "invalid", errors)
        rejects(lambda: invalid.invoke([REF], REF, {"expected": "x"}, actor))
        assert audit[-1]["status"] == "error"
        def revoke(event):
            if event["status"] == "start":
                actor.close()
        denied = ToolDispatch(tools, registry, {REF: definition()}, revoke,
                              lambda ref, value: value, errors)
        before = len(calls)
        rejects(lambda: denied.invoke([REF], REF, {"expected": "x"}, actor))
        assert len(calls) == before
    finally:
        for actor in actors:
            actor.close()


def test_project_read_tools():
    root = "#project:fixture"
    rows = project_read_tools(root)
    tools = Tools(rows)
    ls, cat = "#T:system:ls", "#T:system:cat"
    assert tools.bind_arguments(ls, {"path": ""}) == ("ls", root)
    assert tools.bind_arguments(cat, {"path": "tasks:current.v1"}) == ("cat", root + ":tasks:current.v1")
    for path in ("#SYSTEM", "$secret", "..", "tasks:..", "tasks:*", "/etc", "a\\b", "a b", "a:","a::b","a\nset"):
        for ref in (ls, cat):
            rejects(lambda: tools.bind_arguments(ref, {"path": path}))
    rejects(lambda: tools.bind_arguments(cat, {"path": ""}))
    rejects(lambda: tools.bind_arguments(ls, {"path": "", "root": "#SYSTEM"}))
    rejects(lambda: project_read_tools("#SYSTEM:fixture"))


TOOL_CASES = (("TOOL.project_read_tools", test_project_read_tools),("TOOL.paths", test_paths), ("TOOL.definition", test_definition),
              ("TOOL.authority", test_authority), ("TOOL.limits_binding", test_limits_and_binding))
