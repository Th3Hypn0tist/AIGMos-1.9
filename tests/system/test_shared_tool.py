# deps: ["Q", "HC.CS", "AC"]
# libs: ["STRUCTURED"]
# target: CP
"""Shared tool loop through actual Q and QC commands."""
from system.cm.q.chat import Chat
from system.cm.q.roles import Roles
from system.cm.q.tool_task import ToolTask
from system.lib.tools import Tools
from system.library.tool_dispatch import ToolDispatch
from tests.system.test_tools import definition
from tests.system.test_qt import TOOL, reply, bind
from tests.system.test_qc_service import fixture, advance, REF


def setup(family, selection=(TOOL,), **options):
    row = {"kind":"role", "protocol":"fixture", "version":1,
           "role_id":"task", "system_prompt":"Read source when needed.",
           "tool_grants":[TOOL]}
    if family == "qc":
        row["output_schema"] = {"type":"boolean"}
    roles = Roles({REF:row})
    digest = roles.pin(REF)
    binding = ToolTask(REF,digest,selection)
    descriptor = definition(TOOL,handler={"kind":"command_module","ref":"get",
        "arguments":[{"literal":"$source"}]},input_schema={"type":"object",
        "properties":{},"required":[],"additionalProperties":False},
        output_schema={"type":"string"},scope_contract={"resources":["$source"]})
    audit = []
    def tools(registry,errors):
        return ToolDispatch(Tools({TOOL:descriptor}),registry,{TOOL:descriptor},
                            audit.append,lambda ref,value:value,errors)
    kwargs = {"chats":{"default":Chat("$Q",REF,digest)},
              "chat_tools":{"default":binding}} if family=="q" else {
              "qc_tools":{"default":binding}}
    boot,service,sessions,_,_=fixture(chat_roles=roles,tool_setup=tools,**kwargs,**options)
    return boot,service,sessions,audit


def test_q_history():
    boot,service,_,audit=setup("q")
    calls=[]
    def transport(route,payload,deadline):
        calls.append(payload)
        if len(calls)==1:
            return reply()
        if len(calls)==2:
            assert payload["messages"][-1]["content"]=='"initial"'
            return reply("first")
        assert payload["messages"][1:3]==[
            {"role":"user","content":"hello"},{"role":"assistant","content":"first"}]
        return reply("second")
    bind(service,transport)
    try:
        first=boot.execute("q $Q hello","token-a").require_success()
        second=boot.execute("q $Q next","token-a").require_success()
        advance(boot)
        assert first.poll().require_success().value["message"]=="first"
        assert second.poll().require_success().value["message"]=="second"
        history=boot.execute("get $Q:ch","token-a").value
        assert history=={"1":{"prompt":"hello","response":"first","done":1},
                         "2":{"prompt":"next","response":"second","done":1}}
        assert len(calls)==3 and len(audit)==2
    finally:
        boot.close()


def test_qc_typed():
    for valid in (True,False):
        boot,service,_,audit=setup("qc")
        calls=[]
        def transport(route,payload,deadline):
            calls.append(payload)
            assert payload["response_format"]["json_schema"]["schema"]["properties"]["result"]=={"type":"boolean"}
            if len(calls)==1:
                return reply()
            return reply('{"result":false}' if valid else '{"result":0}')
        bind(service,transport)
        try:
            job=boot.execute("qc $out $source","token-a").require_success()
            advance(boot)
            assert job.poll().is_failure() is not valid
            assert boot.execute("get $out","token-a").value is not valid
            assert len(calls)==2 and len(audit)==2
        finally:
            boot.close()


def test_isolation():
    for family in ("q","qc"):
        boot,service,sessions,audit=setup(family)
        calls=[]
        def transport(route,payload,deadline):
            calls.append(payload)
            sessions.pop("token-a")
            return reply()
        bind(service,transport)
        try:
            line="q $Q hello" if family=="q" else "qc $out $source"
            job=boot.execute(line,"token-a").require_success()
            advance(boot)
            assert job.poll().is_failure() and len(calls)==1 and not audit
            sessions["token-a"]="a"
            target="$Q:ch" if family=="q" else "$out"
            assert boot.execute("get "+target,"token-a").value==({} if family=="q" else True)
        finally:
            boot.close()


SHARED_TOOL_CASES=(("SHARED_TOOL.q_history",test_q_history),
                   ("SHARED_TOOL.qc_typed",test_qc_typed),
                   ("SHARED_TOOL.isolation",test_isolation))
