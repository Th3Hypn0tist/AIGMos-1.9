# deps: ["Q", "HC.CS", "AC"]
# libs: ["STRUCTURED"]
# target: CP
"""Bounded QT protocol and actual restricted CS integration."""
from system.cm.q.roles import Roles
from system.cm.q.tool_task import ToolTask
from system.lib.tools import Tools
from system.library.tool_dispatch import ToolDispatch
from system.library.adapters.openai_compatible import OpenAIChat
from tests.system.test_qc_service import fixture, advance, REF
from tests.system.test_tools import definition


TOOL = "#T:analysis:source"


def setup(selection=(TOOL,), rounds=3, grants=(TOOL,)):
    roles = Roles({REF: {"kind":"role", "protocol":"fixture", "version":1,
                        "role_id":"tool", "system_prompt":"Read source when needed.",
                        "tool_grants":list(grants)}})
    row = definition(TOOL, handler={"kind":"command_module","ref":"get",
                     "arguments":[{"literal":"$source"}]},
                     input_schema={"type":"object","properties":{},"required":[],
                                   "additionalProperties":False},
                     output_schema={"type":"string"},
                     scope_contract={"resources":["$source"]})
    audit = []
    def tools(registry, errors):
        return ToolDispatch(Tools({TOOL:row}), registry, {TOOL:row},
                            audit.append, lambda ref,value:value, errors)
    boot, service, sessions, _, _ = fixture(chat_roles=roles,
        tool_tasks={"default":ToolTask(REF,roles.pin(REF),selection,rounds)},
        tool_setup=tools)
    return boot, service, sessions, audit


def reply(text=None, name="t0", ident="call_1", arguments="{}", completion=10):
    message = {"role":"assistant","content":text}
    reason = "stop"
    if text is None:
        reason = "tool_calls"
        message["tool_calls"] = [{"id":ident,"type":"function",
                                  "function":{"name":name,"arguments":arguments}}]
    return {"object":"chat.completion","model":"fixture",
            "choices":[{"index":0,"finish_reason":reason,"message":message}],
            "usage":{"prompt_tokens":50,"completion_tokens":completion}}


def bind(service, transport):
    service.worker._providers["ollama"] = OpenAIChat(
        "ollama",transport,{"fixture":1024},pin=lambda p:True)


def test_round_trip():
    boot,service,_,audit = setup()
    calls = []
    def transport(route,payload,deadline):
        calls.append(payload)
        if len(calls)==1:
            assert len(payload["tools"])==1
            assert payload["messages"][-1]["content"]=="changed"
            return reply()
        assert payload["messages"][-1]=={
            "role":"tool","tool_call_id":"call_1","content":'"changed"'}
        assert payload["max_tokens"]==118
        return reply("complete")
    bind(service,transport)
    try:
        job=boot.execute("qt $out $source","token-a").require_success()
        assert job.poll() is None
        boot.execute('set $source "changed"',"token-a").require_success()
        advance(boot)
        assert job.poll().require_success().value=="complete"
        assert boot.execute("get $out","token-a").value=="complete"
        assert [x["status"] for x in audit]==["start","ok"]
        assert len(calls)==2
    finally:
        boot.close()


def test_no_tools():
    for selection, grants in (((),()),((TOOL,),())):
        boot,service,_,audit=setup(selection=selection,grants=grants)
        calls=[]
        def transport(route,payload,deadline):
            calls.append(payload)
            assert "tools" not in payload
            return reply("plain")
        bind(service,transport)
        try:
            job=boot.execute("qt.default $out hello","token-a").require_success()
            advance(boot)
            assert job.poll().is_failure() is bool(selection)
            assert len(calls)==int(not selection)
            assert not audit
        finally:
            boot.close()


def test_failures():
    for fault in ("unknown","argument","revoked","limit","duplicate","budget"):
        boot,service,sessions,audit=setup(rounds=1 if fault=="limit" else 3)
        calls=[]
        def transport(route,payload,deadline):
            calls.append(payload)
            if fault=="revoked":
                sessions.pop("token-a")
            if fault=="unknown":
                return reply(name="unknown")
            if fault=="argument":
                return reply(arguments='{"extra":true}')
            if fault=="budget":
                return reply(completion=128)
            return reply()
        bind(service,transport)
        try:
            job=boot.execute("qt $out hello","token-a").require_success()
            advance(boot)
            assert job.poll().is_failure()
            assert boot.execute("get $out","token-b").value is True
            assert len([x for x in audit if x["status"]=="ok"])==int(
                fault in ("limit","duplicate","budget"))
            if fault=="limit":
                assert len(calls)==2 and "tools" not in calls[-1]
        finally:
            boot.close()


QT_CASES=(("QT.round_trip",test_round_trip),("QT.no_tools",test_no_tools),
          ("QT.failures",test_failures))
