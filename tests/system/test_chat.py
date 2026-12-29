# deps: ["Q", "HC.CS", "AC"]
# libs: ["STRUCTURED"]
# target: CP
"""Native stateful q and shared compatible chat protocol regressions."""
from system.cm.q.chat import Chat
from system.cm.q.roles import Roles
from system.library.adapters.openai_compatible import OpenAIChat
from tests.system.test_qc_service import fixture, advance, REF
import json


def setup(**options):
    role = {"kind": "role", "protocol": "fixture", "version": 1,
            "role_id": "chat", "system_prompt": "Answer the user."}
    roles = Roles({REF: role})
    chat = Chat("$Q", REF, roles.pin(REF))
    boot, service, sessions, state, trace = fixture(
        chats={"default": chat}, chat_roles=roles, **options)
    return boot, service, sessions, state, trace, chat


def reply(text):
    return {"object": "chat.completion", "model": "fixture",
            "choices": [{"index": 0, "finish_reason": "stop",
                         "message": {"role": "assistant", "content": text,
                                     "reasoning": "not stored"}}],
            "usage": {"prompt_tokens": 100, "completion_tokens": 10}}


def test_chat_turns():
    boot, service, _, _, _, chat = setup()
    calls = []
    def transport(route, payload, deadline):
        assert route == "/v1/chat/completions"
        assert "tools" not in payload and "response_format" not in payload
        calls.append(payload)
        return reply("answer " + str(len(calls)))
    service.worker._providers["ollama"] = OpenAIChat(
        "ollama", transport, {"fixture":1024}, pin=lambda p: True)
    try:
        assert boot.execute("q $OTHER hello", "token-a").is_failure()
        assert boot.execute("q $Q hello", "token-b").is_failure()
        first = boot.execute("q $Q $source", "token-a").require_success()
        second = boot.execute("q.default $Q next", "token-a").require_success()
        assert first.poll() is None and second.poll() is None
        boot.execute('set $source "changed"', "token-a").require_success()
        advance(boot)
        assert first.poll().value["chat_key"] == "1"
        assert second.poll().value["chat_key"] == "2"
        assert calls[0]["messages"] == [{"role":"system","content":"Answer the user."},
                                       {"role":"user","content":"changed"}]
        assert calls[1]["messages"][1:] == [
            {"role":"user","content":"changed"},{"role":"assistant","content":"answer 1"},
            {"role":"user","content":"next"}]
        history = boot.execute("get $Q:ch","token-a").value
        assert history == {"1":{"prompt":"changed","response":"answer 1","done":1},
                           "2":{"prompt":"next","response":"answer 2","done":1}}
        assert not service._actors
    finally:
        boot.close()


def test_chat_failures():
    for fault in ("revoked", "pin", "reasoning", "tool", "length"):
        boot, service, sessions, _, _, _ = setup()
        calls = []
        def transport(route, payload, deadline):
            calls.append(payload)
            result = reply("<think>hidden</think>answer" if fault=="reasoning" else "answer")
            if fault == "revoked":
                sessions.pop("token-a")
            if fault == "tool":
                result["choices"][0]["message"]["tool_calls"] = [{"id":"x"}]
            if fault == "length":
                result["choices"][0]["finish_reason"] = "length"
            return result
        service.worker._providers["ollama"] = OpenAIChat(
            "ollama", transport, {"fixture":1024},
            pin=lambda p: not (fault=="pin" and calls))
        try:
            admitted = boot.execute("q $Q hello", "token-a").require_success()
            advance(boot)
            assert admitted.poll().is_failure()
            assert len(calls) == 1
            if fault == "revoked":
                sessions["token-a"] = "a"
            assert boot.execute("get $Q:ch","token-a").value == {}
        finally:
            boot.close()


def test_chat_history_validation():
    _, _, _, _, _, binding = setup_and_close()
    for bad in ([], {"1":{"prompt":"x","response":"y","done":0}},
                {"01":{"prompt":"x","response":"y","done":1}},
                {"1":{"prompt":"x","response":"<think>x</think>","done":1}}):
        try:
            binding.history(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid history accepted")


def test_bot_history_binding():
    legacy = setup_and_close()[-1]
    binding = Chat("#BOT.jeeves", legacy.role, legacy.digest)
    assert binding.target == "#BOT.jeeves:chat"
    assert Chat("#BOT.iam.jeeves", legacy.role, legacy.digest).target == "#BOT.iam.jeeves:chat"
    ordered = ["#P:system:coder_routine", "#P:system:development"]
    configured = Chat("#BOT.jeeves", legacy.role, legacy.digest, system_prompts=ordered)
    assert configured.system_prompts == tuple(ordered)
    ordered.reverse()
    assert configured.system_prompts == ("#P:system:coder_routine", "#P:system:development")
    for bad in ("#P:system:development", ["#P:user:custom"],
                ["#P:system:development"] * 2, ["#P:system:"], [None]):
        try:
            Chat("#BOT.jeeves", legacy.role, legacy.digest, system_prompts=bad)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid system prompt binding accepted")
    assert binding.append({}, "hello", "world")[0] == {
        "1": {"prompt": "hello", "response": "world", "done": 1}}
    debug = {"streams": [{"kind": "qc", "command": "qc $result $input", "status": "ok",
                          "thinking": "private-debug", "response": "tool-stage-output"}], "omitted": 0}
    history, _ = binding.append({}, "hello", "world", timestamp=1790000000, debug=debug)
    assert binding.history(history)["1"]["debug"] == debug
    assert binding.messages(history, "next") == [
        {"role": "user", "content": "1790000000 >Q< hello >A< world\n>Q< next"}]
    for root, history in (("#BOT:jeeves", None), ("#BOT.SM", None), ("#BOT.sm", None),
                          ("#BOT.jeeves:child", None), ("#BOT.iam.SM", None),
                          ("#BOT.iam..jeeves", None), ("#BOT.a.b.jeeves", None),
                          ("#BOT.jeeves", "$Q:jeeves:ch"),
                          ("#BOT.jeeves", "#BOT.SM:chat"),
                          ("#BOT.jeeves", "#BOT.other:chat:child")):
        try:
            Chat(root, legacy.role, legacy.digest, history=history)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid BOT binding accepted")


def setup_and_close():
    result = setup()
    result[0].close()
    return result



def test_local_bot_tool_selection():
    from AIGMos import local_tool_rows
    from tests.system.test_tools import definition
    ref = "#T:coder:read"
    target = "#BOT.coder:data"
    row = definition(ref, handler={"kind": "command_module", "ref": "get",
                                   "arguments": [{"literal": target}]},
                     input_schema={"type": "object", "properties": {},
                                   "required": [], "additionalProperties": False},
                     output_schema={"type": "string"},
                     scope_contract={"resources": [target]})
    class State:
        def get_entry(self, address):
            return address == ref, row
        def resource_identity(self, address, kind):
            return "#BOT", address[4:]
    state = State()
    assert local_tool_rows(state, "coder", [ref]) == {ref: row}
    for head in ("cat", "ls"):
        row["handler"]["ref"] = head
        assert local_tool_rows(state, "coder", [ref]) == {ref: row}
    for other in ("#BOT.coder:data:*", "#BOT.another:data", "#BOT.coder:chat", "#BOT.coder:system", "#BOT.coder", "$secret"):
        row["handler"]["arguments"][0]["literal"] = other
        row["scope_contract"]["resources"] = [other]
        try:
            local_tool_rows(state, "coder", [ref])
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid local tool scope accepted")

def test_local_bot_expression_admission():
    from AIGMos import BotCommandScope
    root = "#BOT.coder"
    class State:
        def get_entry(self, address):
            assert address == root
            return True, {"root": root}
        def resource_identity(self, address, profile):
            assert address == root and profile == "storage"
            return "#BOT", ".coder"
    scope = BotCommandScope(State(), None)
    calls = []

    def authorize(action, resource):
        calls.append((action, resource))
        return True

    def execute(line):
        return scope.authorize_expression(authorize, "read", "?value")

    assert scope.authorize_expression(authorize, "read", "?value") is True
    admitted = scope.capture("coder", execute)
    assert admitted("get ?value") is False
    assert admitted("cp ?value #BOT.coder:data") is False
    assert calls == [("read", "?value")]
    assert scope.authorize_expression(authorize, "read", "?value") is True


CHAT_CASES = (("CHAT.turns", test_chat_turns),
              ("CHAT.failures", test_chat_failures),
              ("CHAT.history_validation", test_chat_history_validation),
              ("CHAT.bot_history_binding", test_bot_history_binding),
              ("CHAT.local_bot_tool_selection", test_local_bot_tool_selection),
              ("CHAT.local_bot_expression_admission", test_local_bot_expression_admission))
