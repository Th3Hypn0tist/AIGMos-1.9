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


def fixture(routine=False, enabled=True, catalog=None, role_resource=REF, chats=None, chat_roles=None, tool_setup=None, chat_tools=None, qc_tools=None, parallelism=0, extra_aliases=(),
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
                        tool_setup=tool_setup,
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
        if chat_tools is not None or qc_tools is not None:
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


def test_local_ordered_qc():
    """Local operator chooses exact refs; one request, no role/history/tool grant."""
    from system.cm.q.local import LocalQContext
    from system.cm.q.composition import SelectedQ
    trace = []
    digest = "a" * 64
    profile = {"provider": "ollama", "model": "fixture", "digest": digest,
               "timeout_seconds": 10, "max_tokens": 128, "num_ctx": 1024,
               "stream": False, "think": False, "view_thinking": False}
    config = {"state": {"backend": "mem", "bindings": {"$MEM": {"adapter": "mem", "config": {}}}},
              "event": {"capacity": 4}, "runner": {"capacity": 4}, "ac": {"enabled": False}}

    class Provider:
        def check_pin(self, row):
            return row["model"] == "fixture" and row["digest"] == digest

        def invoke(self, request, deadline):
            raise AssertionError("Structured provider path selected")

        def chat(self, request, deadline):
            trace.append(request)
            return {"request_id": request["request_id"], "model": "fixture",
                    "digest": digest, "text": "exact output"}

    def resource(kind, value):
        return "model:" + value["provider"] + ":" + value["model"] + ":" + value["digest"] if kind == "model" else value

    service = SelectedQ({"ollama": Provider()}, {"ollama": "local"}, Roles({}), {},
                        resource, lambda *args: True, ordered_qc_aliases=("default", "coder"))

    def restore(state, components):
        state.set("$first", "old")
        state.set("$second", {"task": "build"})
        state.set("$out", "original")
        return {}, {}, {}

    def local_setup(registry, execute, restricted, components, errors):
        context = LocalQContext(execute, restricted, ("qc", "qc.default", "qc.coder"),
                                (), (), ())
        service(registry, context, components, errors)
        return service

    boot = Boot("CP", ".", ("$MEM",), (), "$MEM", {"mem": (mem, ("storage", "navigation"))},
                None, restore, lambda *args: True, owners={"q": service.validator()},
                reader=lambda path: json.dumps({"default": profile, "coder": profile}
                    if path.endswith("/config/q.json") else config),
                script_reader=lambda root: None,
                contextual_command_setup=lambda registry, raw, ter, expose, config, components, errors, execute, authorize:
                    register(registry, errors, raw, ter, expose),
                local_deferred_setup=local_setup)
    try:
        boot.start()
        before = service.queue.inventory()
        for removed in ("qt", "qt.default", "qt.coder", "qt.unknown"):
            rejected = boot.execute(removed + " $out $first")
            assert rejected.is_failure() and rejected.error.record["code"] == "CS_UNKNOWN"
        assert service.queue.inventory() == before and not trace
        assert boot.execute("qc.coder $out #MCP:fixture $first").require_success().poll() is None
        advance(boot)
        assert not trace and boot.execute("get $out").value == "original"
        assert boot.execute("qc.coder $out literal").is_failure()
        missing = boot.execute("qc.coder $out $missing").require_success()
        advance(boot)
        assert missing.poll().is_failure() and not trace
        assert boot.execute("get $out").value == "original"
        job = boot.execute("qc.coder $out $first $second $first").require_success()
        boot.execute('set $first "new"').require_success()
        advance(boot)
        assert job.poll().require_success().value == "exact output"
        assert boot.execute("get $out").value == "exact output"
        assert len(trace) == 1
        assert trace[0]["role"] == {"system": ""}
        assert trace[0]["messages"] == [{"role": "user", "content": 'new\n\n{"task":"build"}\n\nnew'}]
        assert boot.execute("get $Q:ch").is_failure()
    finally:
        boot.close()


def test_runtime_chat_admission():
    """Two chat identities share one queue; acquire binding only at start."""
    from system.cm.q.local import LocalQContext
    from system.cm.q.chat import Chat
    role_ref = "#ROLE:system:fixture"
    digest = "a" * 64
    profile = {"provider":"ollama", "model":"fixture", "digest":digest,
               "timeout_seconds":10, "max_tokens":128, "num_ctx":1024,
               "stream":False, "think":False, "view_thinking":False}
    config = {"state":{"backend":"mem", "bindings":{"$MEM":{"adapter":"mem","config":{}}}},
              "event":{"capacity":4}, "runner":{"capacity":4}, "ac":{"enabled":False}}
    rows = {"one":{"alias":"default","root":"$Q:one","role_name":"shared",
                    "history":"$Q:one:ch","prompt":"one"}}
    trace = []

    class Provider:
        def check_pin(self, row):
            return True

        def invoke(self, request, deadline):
            raise AssertionError("Unexpected structured invocation")

        def chat(self, request, deadline):
            trace.append(request)
            return {"request_id":request["request_id"], "model":"fixture",
                    "digest":digest, "text":"answer"}

    def resource(kind, value):
        return "model:" + value["provider"] + ":" + value["model"] + ":" + value["digest"] if kind == "model" else value

    service = QCService({"ollama":Provider()}, {"ollama":"local"}, Roles({}),
                        lambda *args: {}, resource, lambda *args: True, qc_aliases=())

    def restore(state, components):
        state.set("$Q:one:ch", {})
        return {}, {}, {}

    def local_setup(registry, execute, restricted, components, errors):
        commands = ("q", "q.default", "q.send")
        context = LocalQContext(execute, restricted, commands, (), (), ())
        service.chat_inventory = lambda: rows
        def start(job):
            row = rows[job.chat_id]
            if row["alias"] != job.alias:
                errors.fail("Q_CONFIG", "Stale queue", "Q")
            roles = Roles({role_ref:{"kind":"role","protocol":"fixture","version":1,
                                    "role_id":"shared","system_prompt":row["prompt"]}})
            binding = Chat(row["root"], role_ref, roles.pin(role_ref), history=row["history"])
            target = binding.target
            bound = LocalQContext(execute, restricted, commands,
                                  (("read", target), ("write", target), ("read", role_ref)),
                                  (target,), (target,))
            job.context.bind_chat(bound, resource("model", profile))
            return binding, dict(profile), roles
        service.chat_start = start
        service(registry, context, components, errors)
        return service

    boot = Boot("CP", ".", ("$MEM",), (), "$MEM", {"mem":(mem,("storage","navigation"))},
                None, restore, lambda *args:True, owners={"q":service.validator()},
                reader=lambda path:json.dumps({"default":profile} if path.endswith("/config/q.json") else config),
                script_reader=lambda root:None,
                contextual_command_setup=lambda registry, raw, ter, expose, config, components, errors, execute, authorize:
                    register(registry, errors, raw, ter, expose), local_deferred_setup=local_setup)
    try:
        boot.start()
        first = boot.execute("q.send " + json.dumps({"chat":"one","prompt":"first\nline"})).require_success()
        flow = service.worker.start("default")
        fn, args = next(flow)  # acquired snapshot before provider pin
        rows["two"] = {"alias":"default","root":"$Q:two","role_name":"shared",
                       "history":"$Q:one:ch","prompt":"old"}
        second = boot.execute("q.send " + json.dumps({"chat":"two","prompt":"$literal"})).require_success()
        assert service.queue.inventory() == (("default",1,1),)
        rows["one"]["prompt"] = "changed"
        rows["two"]["prompt"] = "new"
        try:
            while True:
                fn, args = flow.send(fn(*args))
        except StopIteration as end:
            number, outcome = end.value
            service._complete(number, outcome, "ok")
        assert first.poll().require_success().value["chat_key"] == "1"
        assert trace[0]["role"]["system"] == "one"
        advance(boot)
        assert second.poll().require_success().value["chat_key"] == "2"
        assert trace[1]["role"]["system"] == "new"
        history = boot.execute("get $Q:one:ch").require_success().value
        assert history["1"]["prompt"] == "first\nline"
        assert history["2"]["prompt"] == "$literal"
        assert boot.execute("get $Q:two:ch").is_failure()
    finally:
        boot.close()


QC_SERVICE_CASES = (("QC_SERVICE.runtime_chat_admission", test_runtime_chat_admission),
                    ("QC_SERVICE.local_ordered", test_local_ordered_qc),
                    ("QC_SERVICE.ingress", test_ingress),
                    ("QC_SERVICE.revocation", test_revocation),
                    ("QC_SERVICE.runner", test_runner),
                    ("QC_SERVICE.cancel_close", test_cancel_close))
