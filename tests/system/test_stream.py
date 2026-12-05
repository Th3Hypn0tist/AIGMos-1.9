# deps: ["Q", "HC.CS", "AC"]
# libs: ["STRUCTURED"]
# target: CP
"""Native SSE and transient live overlay; no live provider dependency."""
import json
from threading import Event
from system.library.adapters.compatible_sse import assemble
from system.library.adapters.openai_compatible import OpenAIChat
from tests.system.test_chat import setup
from tests.system.test_concurrent import pump


def packet(delta=None, finish=None, usage=None, model="fixture", ident="stream-1"):
    choices = [] if usage is not None else [
        {"index":0,"delta":delta or {},"finish_reason":finish}]
    return ("data: "+json.dumps({"id":ident,"object":"chat.completion.chunk",
        "model":model,"choices":choices,"usage":usage},ensure_ascii=False)+"\r\n\r\n").encode("utf-8")


USAGE = {"prompt_tokens": 10, "completion_tokens": 4}
DONE = b"data: [DONE]\n\n"


def test_sse():
    profile = {"model":"fixture","think":True,"view_thinking":True,
               "max_tokens":128,"num_ctx":1024}
    wire = (packet({"role":"assistant"})+packet({"reasoning_content":"scratch"})
            +packet({"content":"ä"})+packet({"content":"bc"},"stop")
            +packet(usage=USAGE)+DONE)
    events=[]
    assert assemble((wire[i:i+1] for i in range(len(wire))),profile,
        lambda k,v:events.append((k,v)),lambda:True)=="äbc"
    assert events==[("thinking","scratch"),("response","ä"),("response","bc")]
    for flags in ((False,True),(True,False),(False,False)):
        events=[]
        assert assemble([wire],dict(profile,think=flags[0],view_thinking=flags[1]),
            lambda k,v:events.append((k,v)),lambda:True)=="äbc"
        assert events==[("response","ä"),("response","bc")]


def test_invalid():
    profile={"model":"fixture","think":False,"view_thinking":False,
             "max_tokens":128,"num_ctx":1024}
    valid=packet({"content":"answer"},"stop")+packet(usage=USAGE)+DONE
    for wire in (valid[:-1],packet({"content":"x"},"length")+DONE,
                 packet({"content":"x"},"stop")+DONE,
                 packet({"tool_calls":[{}]})+valid,
                 packet({"content":"<thi"})+packet({"content":"nk>"})+valid,
                 packet({"content":"x"},model="wrong")+valid,
                 packet({"content":"x"},ident="wrong")+valid,
                 packet({"content":"x"},"stop")+packet(usage=dict(USAGE,completion_tokens=129))+DONE,
                 valid+packet({"content":"late"}),b"data: invalid\n\n"+valid):
        try:
            assemble([wire],profile,lambda *a:None,lambda:True)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid stream accepted")
    try:
        assemble([valid],profile,lambda *a:None,lambda:False)
    except TimeoutError:
        pass
    else:
        raise AssertionError("Expired stream accepted")


def bind(service, entered, release, fault=None):
    class Transport:
        def __call__(self,*args):
            raise AssertionError("No nonstreaming fallback")
        def stream(self,payload,deadline,consume):
            assert payload["stream"] is True
            assert payload["stream_options"]=={"include_usage":True}
            def chunks():
                yield packet({"content":"partial"})
                entered.set()
                assert release.wait(5)
                yield packet({"content":" final"},"stop")
                yield packet(usage=USAGE)
                if fault!="incomplete":
                    yield DONE
            return consume(chunks())
    service.worker._providers["ollama"]=OpenAIChat(
        "ollama",Transport(),{"fixture":1024},pin=lambda p:True)


def test_overlay():
    boot,service,sessions,_,_,_=setup(parallelism=1,stream=True)
    entered,release=Event(),Event()
    bind(service,entered,release)
    try:
        job=boot.execute("q $Q hello","token-a").require_success()
        pump(boot,entered.is_set)
        assert job.poll() is None
        assert boot.execute("q.live 1","token-b").is_failure()
        live=boot.execute("q.live 1","token-a").require_success().value["live"]
        assert live=={"response":"partial","thinking":""}
        assert boot.execute("get $Q:ch","token-a").value=={}
        live["response"]="not a write"
        assert boot.execute("q.live 1","token-a").value["live"]["response"]=="partial"
        release.set()
        pump(boot,lambda:job.poll() is not None)
        assert job.poll().require_success().value["message"]=="partial final"
        assert boot.execute("get $Q:ch","token-a").value=={
            "1":{"prompt":"hello","response":"partial final","done":1}}
        assert boot.execute("q.live 1","token-a").value["live"] is None
        assert not service._live
    finally:
        release.set()
        boot.close()


def test_fences():
    for fault in ("cancel","revoked","incomplete"):
        boot,service,sessions,_,_,_=setup(parallelism=1,stream=True)
        entered,release=Event(),Event()
        bind(service,entered,release,fault)
        try:
            job=boot.execute("q $Q hello","token-a").require_success()
            pump(boot,entered.is_set)
            if fault=="cancel":
                assert job.cancel()
                assert boot.execute("q.live 1","token-a").value["live"] is None
            if fault=="revoked":
                sessions["token-a"]="b"
                assert boot.execute("q.live 1","token-a").is_failure()
            release.set()
            pump(boot,lambda:job.poll() is not None)
            assert job.poll().is_failure()
            sessions["token-a"]="a"
            assert boot.execute("get $Q:ch","token-a").value=={}
            assert not service._live
        finally:
            release.set()
            boot.close()


STREAM_CASES=(("STREAM.sse",test_sse),("STREAM.invalid",test_invalid),
              ("STREAM.overlay",test_overlay),("STREAM.fences",test_fences))
