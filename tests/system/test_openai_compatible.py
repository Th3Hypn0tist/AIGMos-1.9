# deps: ["Q", "HC.CS", "AC"]
# libs: []
# target: CP
"""Shared OpenAI-compatible protocol regressions; no network or API cost."""
import json
from system.library.adapters.openai_compatible import OpenAIChat, CompatibleHTTP
from system.library.adapters.ollama import Ollama
from tests.system.test_qc_service import fixture, advance


def profile(**changes):
    return dict({"provider": "ollama", "model": "fixture", "digest": "a"*64,
                 "timeout_seconds": 10, "max_tokens": 128, "num_ctx": 1024,
                 "stream": False, "think": False, "view_thinking": False}, **changes)


def request(schema=None, **changes):
    return {"request_id": 7, "profile": profile(**changes),
            "role": {"system": "Review data only.", "schema": schema or {"type": "boolean"}},
            "input": {"TEXT": "source evidence", "DEFINITION": {"id": "x"}}}


def reply(value, model="fixture"):
    return {"object": "chat.completion", "id": "wire-id", "model": model,
            "choices": [{"index": 0, "finish_reason": "stop",
                         "message": {"role": "assistant", "content": json.dumps({"result": value}),
                                     "reasoning": "not canonical data"}}],
            "usage": {"prompt_tokens": 100, "completion_tokens": 10}}


def rejects(fn, expected=ValueError):
    try:
        fn()
    except expected:
        return
    raise AssertionError("Expected failure")


def test_shared_protocol():
    for provider, remote, field in (("ollama", False, "max_tokens"),
                                    ("openai", True, "max_completion_tokens")):
        calls = []
        def transport(route, payload, deadline):
            calls.append((route, payload))
            if route == "/v1/models":
                return {"data": [{"id": "fixture"}]}
            assert route == "/v1/chat/completions"
            return reply(False)
        adapter = OpenAIChat(provider, transport, {"fixture": 1024}, remote=remote,
                            token_field=field, pin=None if remote else lambda p: True,
                            clock=lambda: 0)
        req = request(provider=provider, digest=None if remote else "a"*64,
                      remote_enabled=remote)
        assert adapter.check_pin(req["profile"])
        result = adapter.invoke(req, 10)
        assert result == {"request_id": 7, "model": "fixture",
                          "digest": req["profile"]["digest"], "json": "false"}
        payload = calls[-1][1]
        assert payload[field] == 128 and payload["stream"] is False
        assert payload["messages"][0]["role"] == "system"
        assert json.loads(payload["messages"][1]["content"]) == req["input"]
        assert payload["response_format"]["json_schema"]["schema"]["properties"]["result"] == {"type": "boolean"}
        assert "reasoning_effort" not in payload and "tools" not in payload


def test_typed_envelope():
    for schema, value in (({"type": "boolean"}, False), ({"type": "integer"}, 0),
                          ({"type": "null"}, None), ({"type": "string"}, "ERROR"),
                          ({"type": "array", "items": {"type": "string"}}, []),
                          ({"type": "object", "properties": {"x": {"type": "boolean"}},
                            "required": ["x"], "additionalProperties": False}, {"x": False})):
        adapter = OpenAIChat("ollama", lambda *a: reply(value), {"fixture": 1024},
                            pin=lambda p: True, clock=lambda: 0)
        result = json.loads(adapter.invoke(request(schema), 10)["json"])
        assert type(result) is type(value) and result == value
    adapter = OpenAIChat("ollama", lambda *a: reply(True), {"fixture": 1024},
                        pin=lambda p: True, clock=lambda: 0)
    rejects(lambda: adapter.invoke(request({"type": "object", "properties": {}}), 10))
    rejects(lambda: adapter.invoke(request({"type": "array", "items": {"type": "integer"},
                                           "uniqueItems": True}), 10))


def test_rejections():
    for change in ({"model": "other"}, {"object": "chat.completion.chunk"},
                   {"choices": []}, {"usage": None},
                   {"usage": {"prompt_tokens": 1000, "completion_tokens": 100}},
                   {"usage": {"prompt_tokens": 0, "completion_tokens": 129}}):
        adapter = OpenAIChat("ollama", lambda *a: dict(reply(False), **change),
                            {"fixture": 1024}, pin=lambda p: True, clock=lambda: 0)
        rejects(lambda: adapter.invoke(request(), 10))
    for content in ('{"result":false,"result":true}', '{"result":0}', '{"result":false,"extra":1}', 'false'):
        response = reply(False)
        response["choices"][0]["message"]["content"] = content
        adapter = OpenAIChat("ollama", lambda *a: response, {"fixture": 1024},
                            pin=lambda p: True, clock=lambda: 0)
        rejects(lambda: adapter.invoke(request(), 10))
    for reason in ("length", "tool_calls", "content_filter"):
        response = reply(False)
        response["choices"][0]["finish_reason"] = reason
        adapter = OpenAIChat("ollama", lambda *a: response, {"fixture": 1024},
                            pin=lambda p: True, clock=lambda: 0)
        rejects(lambda: adapter.invoke(request(), 10))
    response = reply(False)
    response["choices"][0]["message"]["refusal"] = "refused"
    adapter = OpenAIChat("ollama", lambda *a: response, {"fixture": 1024},
                        pin=lambda p: True, clock=lambda: 0)
    rejects(lambda: adapter.invoke(request(), 10))


def test_selection_and_transport():
    calls = []
    def transport(*args):
        calls.append(args)
        return reply(False)
    adapter = OpenAIChat("openai", transport, {"fixture": 1024}, remote=True,
                        token_field="max_completion_tokens", clock=lambda: 0)
    for req in (request(provider="openai", digest=None, remote_enabled=False),
                request(provider="openai", digest="a"*64, remote_enabled=True),
                request(provider="openai", digest=None, remote_enabled=True, num_ctx=2048),
                request(provider="openai", digest=None, remote_enabled=True, stream=True),
                request(provider="openai", digest=None, remote_enabled=True, think=True)):
        rejects(lambda: adapter.invoke(req, 10))
    assert not calls
    assert not adapter.check_pin(profile(provider="openai", digest=None, remote_enabled=False))
    rejects(lambda: CompatibleHTTP("http://example.test/v1"))
    rejects(lambda: CompatibleHTTP("http://127.0.0.1:11434/v1", key_env="KEY"))
    rejects(lambda: CompatibleHTTP("http://example.test/v1", remote=True, key_env="KEY"))
    rejects(lambda: CompatibleHTTP("https://example.test/v1", remote=True))
    rejects(lambda: CompatibleHTTP("https://user:pass@example.test/v1", remote=True, key_env="KEY"))
    local = CompatibleHTTP("http://127.0.0.1:11434/v1", clock=lambda: 0)
    rejects(lambda: local("/api/pull", {}, 10))
    rejects(lambda: local("/v1/chat/completions", None, 10))
    rejects(lambda: local("/v1/models", None, 0), TimeoutError)
    rejects(lambda: OpenAIChat("openai", local, {"fixture": 1024}, remote=True))
    adapter = OpenAIChat("ollama", transport, {"fixture": 1024}, pin=lambda p: True,
                        reasoning={False: "none", True: "low"}, clock=lambda: 0)
    adapter.invoke(request(think=True), 10)
    assert calls[-1][1]["reasoning_effort"] == "low"


def test_live_pin_cs_path():
    for drift in (False, True):
        boot, service, _, _, _ = fixture()
        try:
            routes = []
            def native(route, payload, deadline):
                routes.append(route)
                assert route == "/api/tags"
                changed = drift and routes.count(route) > 1
                return {"models": [{"name": "fixture", "digest": ("b" if changed else "a")*64}]}
            def compatible(route, payload, deadline):
                routes.append(route)
                assert route == "/v1/chat/completions"
                assert json.loads(payload["messages"][1]["content"])["TEXT"] == "initial"
                return reply(False)
            inventory = Ollama(native)
            service.worker._providers["ollama"] = OpenAIChat("ollama", compatible,
                {"fixture": 1024}, pin=inventory.check_pin)
            admitted = boot.execute("qc $out $source", "token-a").require_success()
            advance(boot)
            assert admitted.poll().is_failure() is drift
            assert boot.execute("get $out", "token-a").value is drift
            assert routes == ["/api/tags", "/v1/chat/completions", "/api/tags"]
        finally:
            boot.close()


COMPATIBLE_CASES = (("COMPATIBLE.shared_protocol", test_shared_protocol),
                    ("COMPATIBLE.typed_envelope", test_typed_envelope),
                    ("COMPATIBLE.rejections", test_rejections),
                    ("COMPATIBLE.selection_transport", test_selection_and_transport),
                    ("COMPATIBLE.live_pin_cs_path", test_live_pin_cs_path))
