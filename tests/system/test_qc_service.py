# deps: ["BOOT", "HC.CS", "HC.TER", "AC", "Q", "MEM"]
# libs: ["ERROR"]
# target: CP
"""Native selected QC service and Runner completion integration."""
import json
from system.boot import Boot
from system.cm.accesscore.engine import AccessCore
from system.cm.accesscore.boundary import AccessBoundary
from system.hc.cs.outcome import PendingOutcome
from system.library.adapters.mem import create_adapter as mem
from system.library.commands.basic import register
from system.cm.q.roles import Roles
from system.cm.q.service import QCService
from system.lib.contracts.errors import Error

REF = "#ROLES:review.role"


def fixture(routine=False, enabled=True, catalog=None, role_resource=REF, chats=None, chat_roles=None, tool_tasks=None, tool_setup=None, chat_tools=None, qc_tools=None, parallelism=0, extra_aliases=(),
            backend_limits=None, stream=False, think=False, view_thinking=False):
    roles = Roles({REF: {"kind": "role", "protocol": "fixture",
                        "version": 1, "role_id": "review",
                        "system_prompt": "Review evidence.",
                        "output_schema": {"type": "boolean"}}})
    if chat_roles is not None:
        roles = chat_roles
    sessions = {"token-a": "a", "token-b": "b"}
    state = {"response": "false"}
    trace = []
    config = {"state": {"backend": "mem", "bindings": {
                 "$MEM": {"adapter": "mem", "config": {}}}},
              "event": {"capacity": 4}, "runner": {"capacity": 4},
              "ac": {"enabled": enabled}}
    qconfig = {"default": {"provider": "ollama", "model": "fixture",
        "digest": "a"*64, "timeout_seconds": 10, "max_tokens": 128,
        "num_ctx": 1024, "stream": stream, "think": think, "view_thinking": view_thinking}}
    for alias in extra_aliases:
        qconfig[alias] = dict(qconfig["default"])

    class Provider:
        def check_pin(self, profile):
            return True

        def invoke(self, request, deadline):
            trace.append(request)
            if state.get("revoke"):
                sessions.pop("token-a", None)
            return {"request_id": request["request_id"], "model": "fixture",
                    "digest": "a"*64, "json": state["response"]}

    def prepare(alias, prompt, read):
        return {"role": REF, "role_digest": roles.pin(REF),
                "TEXT": read(prompt), "DEFINITION": {"ids": ["x"]}}

    def resource(kind, value):
        if kind == "inventory":
            return "inventory:" + value
        if kind == "model":
            return "model:" + value["model"]
        return value

    service = QCService({"ollama": Provider()}, {"ollama": "local"},
                        roles, prepare, resource, lambda *args: True, catalog=catalog, chats=chats,
                        tool_tasks=tool_tasks, tool_setup=tool_setup,
                        chat_tools=chat_tools, qc_tools=qc_tools, parallelism=parallelism,
                        backend_limits=backend_limits)

    def access(root, components, raw, errors):
        commands = {name: {"execute": {"all": True}}
                    for name in ("get", "set", "qc", "qc.default", "qc.status", "qc.cancel",
                                 "run.start", "run.stop", "event.emit")}
        for alias in extra_aliases:
            commands["qc." + alias] = {"execute": {"all": True}}
        resources = {
            "$source": {"read": {"user": ["a"]}, "write": {"user": ["a"]}},
            "$out": {"read": {"all": True}, "write": {"user": ["a"]}},
            "$done": {"read": {"all": True}, "write": {"user": ["a"]}},
            "model:fixture": {"infer": {"user": ["a"]}},
            "event:e": {"write": {"user": ["a"]}},
            "runner:r": {"write": {"user": ["a"]}}}
        # Exact selected role grant; fixture only. None tests denial.
        if role_resource is not None:
            resources[role_resource] = {"read": {"user": ["a"]}}
        if chats is not None:
            for name in ("q", "q.default", "q.live"):
                commands[name] = {"execute": {"all": True}}
            for binding in chats.values():
                resources[binding.target] = {"read": {"user": ["a"]}, "write": {"user": ["a"]}}
        if tool_tasks is not None:
            for name in ("qt", "qt.default"):
                commands[name] = {"execute": {"all": True}}
        if tool_tasks is not None or chat_tools is not None or qc_tools is not None:
            resources["#T:analysis:source"] = {"execute": {"user": ["a"]}}
        if catalog is not None:
            commands["q.models"] = {"execute": {"all": True}}
            resources["inventory:ollama"] = {"read": {"all": True}}
            resources["model:fixture"]["read"] = {"all": True}
            resources["model:hidden"] = {"infer": {"all": True}}
        engine = AccessCore("local", {"commands": commands, "resources": resources},
            lambda token: (sessions[token], ()) if token in sessions else None,
            lambda resource: (resource,), lambda *args: "allow")
        boundary = AccessBoundary(engine, errors)
        return boundary, boundary.guarded_state(raw, lambda mount, key: key)

    def restore(raw, components):
        if chats is not None:
            for binding in chats.values():
                raw.set(binding.target, {})
        raw.set("$source", "initial")
        raw.set("$out", True)
        raw.set("$done", False)
        return ({}, {"e": "r"}, {"r": ["qc $out $source", "set $done true"]}) if routine else ({}, {}, {})

    def reader(path):
        return json.dumps(qconfig if path.endswith("/config/q.json") else config)

    boot = Boot("CP", ".", ("$MEM",), (), "$MEM",
                {"mem": (mem, ("storage", "navigation"))},
                None,
                restore, lambda *args: True,
                owners={"q": service.validator()}, reader=reader,
                script_reader=lambda root: None, access_setup=access,
                persist_activation=lambda *args: True,
                ter_context_setup=(lambda boundary, *args: boundary.ter_context(
                    lambda name: None, lambda kind, name: kind + ":" + name)) if routine else None,
                contextual_command_setup=lambda registry, guarded, ter, expose, root, components, errors, execute, authorize:
                    register(registry, errors, guarded, ter, expose),
                deferred_setup=service)
    boot.start()
    return boot, service, sessions, state, trace


def advance(boot, n=20):
    for _ in range(n):
        boot.step()


def test_ingress():
    boot, service, sessions, state, trace = fixture()
    try:
        assert boot.execute("qc $out $source", "token-b").is_failure()
        result = boot.execute("qc $out $source", "token-a")
        assert isinstance(result, PendingOutcome)
        assert result.value == {"request_id": 1, "status": "pending"}
        assert result.poll() is None
        assert boot.execute("qc.status 1", "token-b").is_failure()
        assert boot.execute("qc.status 1", "token-a").value["status"] == "pending"
        boot.execute('set $source "changed"', "token-a").require_success()
        advance(boot)
        assert result.poll().value is False
        assert trace[0]["input"]["TEXT"] == "changed"
        assert boot.execute("get $out", "token-a").value is False
        assert boot.execute("qc.status 1", "token-a").value["status"] == "ok"
        assert not service._actors
    finally:
        boot.close()


def test_revocation():
    for during in (False, True):
        boot, service, sessions, state, trace = fixture()
        try:
            result = boot.execute("qc $out $source", "token-a")
            if during:
                state["revoke"] = True
            else:
                sessions.pop("token-a")
            advance(boot)
            assert result.poll().is_failure()
            assert boot.execute("get $out", "token-b").value is True
            assert len(trace) == int(during)
            assert not service._actors
        finally:
            boot.close()
    boot, service, sessions, state, trace = fixture()
    try:
        result = boot.execute("qc $out $source", "token-a")
        sessions["token-a"] = "b"
        advance(boot)
        assert result.poll().is_failure() and not trace
    finally:
        boot.close()


def test_runner():
    for raw in ("false", "invalid"):
        boot, service, sessions, state, trace = fixture(routine=True)
        try:
            state["response"] = raw
            boot.execute("run.start r", "token-a").require_success()
            boot.execute("event.emit e", "token-a").require_success()
            # Scheduler order: input, trigger, event, runner, QC.
            advance(boot, 4)
            assert boot.execute("get $done", "token-a").value is False
            assert not trace
            advance(boot)
            assert boot.execute("get $done", "token-a").value is (raw == "false")
            assert boot.execute("get $out", "token-a").value is (raw != "false")
        finally:
            boot.close()


def test_cancel_close():
    boot, service, sessions, state, trace = fixture(routine=True)
    try:
        boot.execute("run.start r", "token-a").require_success()
        boot.execute("event.emit e", "token-a").require_success()
        advance(boot, 4)
        boot.execute("run.stop r", "token-a").require_success()
        advance(boot)
        assert not trace
        assert boot.execute("qc.status 1", "token-a").value["status"] == "cancelled"
        result = boot.execute("qc $out $source", "token-a")
    finally:
        boot.close()
    assert result.poll().is_failure() and not service._actors


QC_SERVICE_CASES = (("QC_SERVICE.ingress", test_ingress),
                    ("QC_SERVICE.revocation", test_revocation),
                    ("QC_SERVICE.runner", test_runner),
                    ("QC_SERVICE.cancel_close", test_cancel_close))
