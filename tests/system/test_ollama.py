# deps: ["Q", "HC.CS", "AC"]
# libs: []
# target: CP
"""Native Ollama protocol, model inventory and selected QC integration."""
import json
from system.library.adapters.ollama import Ollama, LocalHTTP
from tests.system.test_qc_service import fixture, advance


MODEL = {"name": "fixture", "digest": "a"*64, "size": 400,
         "details": {"parameter_size": "4B", "quantization_level": "Q4"}}


def profile(**changes):
    return dict({"provider": "ollama", "model": "fixture", "digest": "a"*64,
                 "timeout_seconds": 10, "max_tokens": 128, "num_ctx": 1024,
                 "stream": False, "think": False, "view_thinking": False}, **changes)


def request(**changes):
    return {"request_id": 7, "profile": profile(**changes),
            "role": {"system": "Review data only.", "schema": {"type": "boolean"}},
            "input": {"TEXT": "source evidence", "DEFINITION": {"id": "x"}}}


def rejects(fn, expected=ValueError):
    try:
        fn()
    except expected:
        return
    raise AssertionError("Expected failure")


def test_inventory():
    remote = dict(MODEL, name="remote:cloud", remote_host="example.test")
    old = dict(MODEL, digest="b"*64, size_vram=300, context_length=2048)
    calls = []

    def transport(route, body, deadline):
        calls.append(route)
        assert body is None and deadline > 0
        if route == "/api/tags":
            return {"models": [MODEL, remote]}
        return {"models": [old, remote]}

    adapter = Ollama(transport, clock=lambda: 0)
    result = adapter.inventory()
    assert calls == ["/api/tags", "/api/ps"]
    assert result["installed_count"] == 1 and result["resident_count"] == 1
    assert result["reported_vram_bytes"] == 300
    assert result["models"][0]["installed"] is True
    assert result["models"][0]["resident"] is False
    assert result["models"][1]["installed"] is False
    assert result["models"][1]["resident"] is True
    assert result["models"][1]["runtime"]["context_length"] == 2048
    assert adapter.check_pin(profile()) is True
    assert adapter.check_pin(profile(digest="sha256:" + "a"*64)) is True
    assert adapter.check_pin(profile(digest="b"*64)) is False
    assert adapter.check_pin(profile(model="remote:cloud")) is False
    assert adapter.check_pin(profile(model="fixture:latest")) is False
    second = Ollama(transport, clock=lambda: 0, provider_alias="second")
    assert second.check_pin(profile()) is False
    assert second.check_pin(profile(provider="second")) is True
    assert adapter.check_pin(profile(provider="second")) is False


def test_unknown_and_ambiguous():
    def unavailable(route, body, deadline):
        if route == "/api/ps":
            raise TimeoutError("fixture")
        return {"models": [MODEL]}

    result = Ollama(unavailable, clock=lambda: 0).inventory()
    assert result["runtime_available"] is False
    assert result["models"][0]["resident"] is None
    assert result["resident_count"] is None and result["reported_vram_bytes"] is None
    adapter = Ollama(lambda *args: {"models": [MODEL, dict(MODEL, digest="b"*64)]},
                     clock=lambda: 0)
    assert adapter.check_pin(profile()) is False
    rejects(adapter.inventory)
    adapter = Ollama(lambda *args: {"models": [MODEL]}, clock=lambda: 0)
    assert adapter.inventory()["reported_vram_bytes"] is None


def test_native_requests():
    for mode in ("generate", "chat"):
        calls = []

        def transport(route, payload, deadline):
            calls.append((route, payload))
            assert deadline == 10
            reply = {"model": "fixture", "done": True, "done_reason": "stop"}
            if mode == "generate":
                reply.update(response="false", thinking="private reasoning")
            else:
                reply["message"] = {"role": "assistant", "content": "false",
                                    "thinking": "private reasoning"}
            return reply

        adapter = Ollama(transport, mode=mode, clock=lambda: 0)
        result = adapter.invoke(request(think=True, view_thinking=True), 10)
        assert result == {"request_id": 7, "model": "fixture", "digest": "a"*64,
                          "json": "false"}
        route, payload = calls[0]
        assert route == "/api/" + mode
        assert payload["stream"] is False and payload["think"] is True
        assert payload["format"] == {"type": "boolean"}
        assert payload["options"] == {"num_ctx": 1024, "num_predict": 128}
        assert "tools" not in payload and "view_thinking" not in payload
        if mode == "generate":
            assert payload["system"] == "Review data only."
            data = json.loads(payload["prompt"])
        else:
            assert payload["messages"][0] == {"role": "system", "content": "Review data only."}
            assert len(payload["messages"]) == 2
            data = json.loads(payload["messages"][1]["content"])
        assert data == request()["input"]
        rejects(lambda: adapter.invoke(request(stream=True), 10))
        assert len(calls) == 1


def test_plain_chat():
    calls=[]
    def transport(route,payload,deadline):
        calls.append((route,payload))
        return {"model":"fixture","done":True,"done_reason":"stop",
                "message":{"role":"assistant","content":"answer","thinking":"not stored"},
                "prompt_eval_count":10,"eval_count":2,"eval_duration":1000000000}
    adapter=Ollama(transport,clock=lambda:0)
    chat_request={"request_id":7,"profile":profile(),"role":{"system":"Same editor"},
                  "messages":[{"role":"user","content":"one"},
                              {"role":"assistant","content":"first"},
                              {"role":"user","content":"two"}]}
    assert adapter.chat(chat_request,10)=={"request_id":7,"model":"fixture","digest":"a"*64,"text":"answer",
                                            "usage":{"prompt_eval_count":10,"eval_count":2,"eval_duration":1000000000}}
    route,payload=calls[0]
    assert route=="/api/chat" and "tools" not in payload and "format" not in payload
    assert payload["options"]["presence_penalty"] == 0
    assert payload["messages"]==[{"role":"system","content":"Same editor"}]+chat_request["messages"]
    rejects(lambda: adapter.chat(dict(chat_request,messages=[{"role":"system","content":"override"}]),10))
    assert len(calls)==1


def test_failures():
    valid = {"model": "fixture", "done": True, "response": "false"}
    for response in (dict(valid, done=False), dict(valid, done_reason="length"),
                     dict(valid, model="other"), dict(valid, response=False),
                     dict(valid, error="private server detail")):
        adapter = Ollama(lambda *args: response, clock=lambda: 0)
        rejects(lambda: adapter.invoke(request(), 10))
    adapter = Ollama(lambda *args: dict(valid, message={
        "role": "assistant", "content": "false", "tool_calls": [{"function": {}}]}),
        mode="chat", clock=lambda: 0)
    rejects(lambda: adapter.invoke(request(), 10))
    current = [0]

    def expire(*args):
        current[0] = 10
        return valid

    adapter = Ollama(expire, clock=lambda: current[0])
    rejects(lambda: adapter.invoke(request(), 10), TimeoutError)
    local = LocalHTTP(clock=lambda: 0)
    rejects(lambda: local("/api/pull", {}, 10))
    rejects(lambda: local("/api/generate", None, 10))
    rejects(lambda: local("/api/tags", None, 0), TimeoutError)


def test_cs_integration():
    # Use the actual selected BOOT/AC/CS service, changing only the
    # trusted test provider's transport. No live daemon or GPU needed.
    for drift in (False, True):
        boot, service, _, _, _ = fixture()
        try:
            routes = []
            def transport(route, body, deadline):
                routes.append(route)
                if route == "/api/tags":
                    changed = drift and routes.count(route) > 1
                    return {"models": [dict(MODEL, digest=("b" if changed else "a")*64)]}
                assert route == "/api/generate"
                assert json.loads(body["prompt"])["TEXT"] == "initial"
                return {"model": "fixture", "done": True, "response": "false"}

            service.worker._providers["ollama"] = Ollama(transport)
            admitted = boot.execute("qc $out $source", "token-a").require_success()
            advance(boot)
            assert admitted.poll().is_failure() is drift
            assert boot.execute("get $out", "token-a").value is drift
            assert routes == ["/api/tags", "/api/generate", "/api/tags"]
        finally:
            boot.close()



def test_native_tool_turn():
    calls = []
    def transport(route, payload, deadline):
        calls.append(payload)
        assert route == "/api/chat"
        base = {"model": "fixture", "done": True, "done_reason": "stop",
                "prompt_eval_count": 24, "eval_count": 4}
        if len(calls) == 1:
            assert payload["tools"][0]["function"]["name"] == "t0"
            return dict(base, message={"role": "assistant", "content": "",
                "tool_calls": [{"function": {"name": "t0", "arguments": {}}}]})
        assert payload["messages"][-1] == {"role": "tool", "tool_name": "t0",
                                            "content": '"data"'}
        assert "tools" not in payload
        return dict(base, message={"role": "assistant", "content": "done"})
    adapter = Ollama(transport, clock=lambda: 0)
    req = {"request_id": 7, "profile": profile(), "role": {"system": "Read only"},
           "messages": [{"role": "user", "content": "read"}],
           "tools": [{"name": "t0", "summary": "Read selected value",
                      "schema": {"type": "object", "properties": {},
                                 "required": [], "additionalProperties": False}}]}
    first = adapter.tool_turn(req, 10)
    assert first["call"] == {"id": "ollama_7_0", "name": "t0", "arguments": {}}
    req["messages"] += [{"role": "assistant", "call": first["call"]},
                        {"role": "tool", "id": first["call"]["id"], "content": '"data"'}]
    req["tools"] = []
    final = adapter.tool_turn(req, 10)
    assert final["text"] == "done"
    assert final["usage"] == {"prompt_eval_count": 24, "eval_count": 4}
    rejected = Ollama(lambda *args: {"model": "fixture", "done": True,
        "prompt_eval_count": 24, "eval_count": 4,
        "message": {"role": "assistant", "content": "", "tool_calls": [
            {"function": {"name": "t0", "arguments": {}}}]}}, clock=lambda: 0)
    rejects(lambda: rejected.tool_turn(req, 10))

def test_chat_stream():
    frames = [
        {"model": "fixture", "done": False, "message": {"role": "assistant", "thinking": "first ", "content": ""}},
        {"model": "fixture", "done": False, "message": {"role": "assistant", "thinking": "second", "content": ""}},
        {"model": "fixture", "done": False, "message": {"role": "assistant", "content": "answer"}},
        {"model": "fixture", "done": True, "message": {"role": "assistant", "content": ""},
         "done_reason": "stop", "prompt_eval_count": 24, "eval_count": 4}]
    req = {"request_id": 7, "profile": profile(stream=True, think=True, view_thinking=True),
           "role": {"system": "Read only"}, "messages": [{"role": "user", "content": "read"}]}
    fragments = []

    def transport(route, payload, deadline, consume):
        assert route == "/api/chat" and payload["stream"] is True and payload["think"] is True
        for frame in frames:
            consume(frame)

    adapter = Ollama(transport, clock=lambda: 0)
    result = adapter.stream_chat(req, 10, lambda kind, fragment: fragments.append((kind, fragment)))
    assert fragments == [("thinking", "first "), ("thinking", "second"), ("response", "answer")]
    assert result["text"] == "answer" and result["usage"] == {"prompt_eval_count": 24, "eval_count": 4}
    frames.pop()
    rejects(lambda: adapter.stream_chat(req, 10, lambda *args: None))


def test_stream_tool_turn():
    frame = {"model": "fixture", "done": False, "message": {"role": "assistant", "thinking": "actual fragment",
             "content": "", "tool_calls": [{"function": {"name": "t0", "arguments": {}}}]}}
    final = {"model": "fixture", "done": True, "done_reason": "stop",
             "message": {"role": "assistant", "content": ""}, "prompt_eval_count": 24, "eval_count": 4}
    frames = [frame, final]
    def transport(route, payload, deadline, consume):
        assert payload["stream"] is True and payload["tools"][0]["function"]["name"] == "t0"
        for item in frames:
            consume(item)
    adapter = Ollama(transport, clock=lambda: 0)
    req = {"request_id": 7, "profile": profile(stream=True, think=True),
           "role": {"system": "Read only"}, "messages": [{"role": "user", "content": "read"}],
           "tools": [{"name": "t0", "summary": "Read selected value", "schema": {"type": "object",
                       "properties": {}, "required": [], "additionalProperties": False}}]}
    fragments = []
    result = adapter.tool_turn(req, 10, lambda kind, fragment: fragments.append((kind, fragment)))
    assert result["call"] == {"id": "ollama_7_0", "name": "t0", "arguments": {}}
    assert fragments == [("thinking", "actual fragment")] and result["text"] is None
    frames.insert(1, frame)
    rejects(lambda: adapter.tool_turn(req, 10, lambda *args: None))


OLLAMA_CASES = (("OLLAMA.inventory", test_inventory),
                ("OLLAMA.unknown_ambiguous", test_unknown_and_ambiguous),
                ("OLLAMA.native_requests", test_native_requests),
                ("OLLAMA.plain_chat", test_plain_chat),
                ("OLLAMA.chat_stream", test_chat_stream),
                ("OLLAMA.stream_tool_turn", test_stream_tool_turn),
                ("OLLAMA.native_tool_turn", test_native_tool_turn),
                ("OLLAMA.failures", test_failures),
                ("OLLAMA.cs_integration", test_cs_integration))
