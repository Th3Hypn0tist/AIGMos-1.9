"""Opt-in live AIGMos Q acceptance on an isolated local CP foundation.

Run from repository root with PYTHONPATH=. . No application data,
production policy, remote service, auto-download, model choice or retry.
The test-only installation provisions temporary IAM/AC/STATE and role
files; actual BOOT, scheduler, provider, CS and AC execute the job.
"""
import argparse
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from system.cm.q.composition import SelectedQ
from system.cm.q.chat import Chat
from system.cm.q.roles import Roles
from system.cm.q.profiles import Profiles
from system.library.adapters.ollama import Ollama
from system.library.adapters.openai_compatible import OpenAIChat, CompatibleHTTP
from tests.system.test_q_composition import installation, resource, ROLE, CHAT


MODES = ("generate", "chat", "compatible", "q", "stream")


def run(profile, mode, provider):
    """Trusted smoke fixture only; provider can be scripted for native tests."""
    if mode not in MODES:
        raise ValueError("Unsupported live mode")
    profile = Profiles({"default":profile}, {"ollama":"local"}).resolve("default")
    if profile["stream"] is not (mode == "stream") or profile["think"] or profile["view_thinking"]:
        raise ValueError("Unexpected smoke profile flags")
    is_q = mode in ("q","stream")
    if provider.check_pin(profile) is not True:
        raise ValueError("Selected installed pin unavailable")
    roles = Roles({
        ROLE: {"kind":"role","protocol":"AIGMOS_SMOKE_V1","version":1,
               "role_id":"structured","system_prompt":
               "Return exactly the JSON boolean false as the requested result, without explanation.",
               "output_schema":{"type":"boolean"}},
        CHAT: {"kind":"role","protocol":"AIGMOS_SMOKE_V1","version":1,
               "role_id":"chat","system_prompt":"Reply with exactly the word pong, without punctuation."}})
    bindings = {} if is_q else {"default":{"role":ROLE,"role_digest":roles.pin(ROLE),
                                           "definition":"$definition"}}
    q = SelectedQ({"ollama":provider},{"ollama":"local"},roles,bindings,
                  resource,lambda plan,value:value is False,
                  chats={"default":Chat("$Q",CHAT,roles.pin(CHAT))} if is_q else {},
                  parallelism=1)
    model = resource("model",{key:profile[key] for key in ("provider","model","digest")})
    with TemporaryDirectory(prefix="aigmos-q-smoke-") as path:
        boot = installation(Path(path),q,config={"default":profile},model_resource=model)
        try:
            boot.start()
            line = "q $Q ping" if is_q else "qc $out $text"
            if not boot.execute(line,"session-v").is_failure():
                raise RuntimeError("Unauthorized admission")
            start = time.monotonic()
            deadline = start + profile["timeout_seconds"] + 15
            pending = boot.execute(line,"session-u").require_success()
            number = pending.value["request_id"]
            live_seen = False
            while pending.poll() is None:
                if time.monotonic() >= deadline:
                    pending.cancel()
                    raise TimeoutError("Smoke owner deadline")
                boot.step()
                if mode=="stream" and pending.poll() is None:
                    live = boot.execute("q.live "+str(number),"session-u").require_success().value["live"]
                    if live is not None:
                        live_seen = live_seen or bool(live["response"])
                        if boot.execute("get $Q:ch","session-u").require_success().value != {}:
                            raise RuntimeError("Partial durable publication")
                time.sleep(0.001)
            value = pending.poll().require_success().value
            if is_q:
                if type(value) is not dict or value.get("message","").strip().lower()!="pong":
                    raise ValueError("Unexpected synthetic chat response")
                history = boot.execute("get $Q:ch","session-u").require_success().value
                if history != {"1":{"prompt":"ping","response":value["message"],"done":1}}:
                    raise RuntimeError("Completed history mismatch")
                if boot.execute("q.live "+str(number),"session-u").require_success().value["live"] is not None:
                    raise RuntimeError("Live mailbox retained")
            elif value is not False or boot.execute("get $out","session-u").require_success().value is not False:
                raise RuntimeError("Typed completion mismatch")
            if boot.execute("qc.status "+str(number),"session-v").is_failure() is not True:
                raise RuntimeError("Cross-user status exposure")
            if boot.execute("qc.status "+str(number),"session-u").require_success().value["status"]!="ok":
                raise RuntimeError("Terminal status mismatch")
            return {"mode":mode,"elapsed_ms":(time.monotonic()-start)*1000,
                    "live_observed":live_seen if mode=="stream" else None}
        finally:
            boot.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model",required=True)
    parser.add_argument("--digest",required=True)
    parser.add_argument("--mode",choices=MODES,default="generate")
    parser.add_argument("--port",type=int,default=11434)
    parser.add_argument("--num-ctx",type=int,default=2048)
    parser.add_argument("--max-tokens",type=int,default=256)
    parser.add_argument("--timeout",type=int,default=120)
    args = parser.parse_args()
    try:
        native = Ollama(port=args.port,mode="chat" if args.mode=="chat" else "generate")
        provider = native if args.mode in ("generate","chat") else OpenAIChat(
            "ollama",CompatibleHTTP("http://127.0.0.1:%d/v1"%args.port),
            {args.model:args.num_ctx},pin=native.check_pin)
        profile = {"provider":"ollama","model":args.model,"digest":args.digest,
                   "timeout_seconds":args.timeout,"max_tokens":args.max_tokens,
                   "num_ctx":args.num_ctx,"stream":args.mode=="stream",
                   "think":False,"view_thinking":False}
        result = run(profile,args.mode,provider)
        print("AIGMOS LIVE | OK | mode=%s | elapsed_ms=%.3f | live_observed=%s" %
              (result["mode"],result["elapsed_ms"],result["live_observed"]))
        return 0
    except Exception as error:
        # Only sanitized core error code or exception class; no data,
        # provider response, credentials, or filesystem path.
        from system.lib.contracts.errors import Error
        code = error.record["code"] if isinstance(error,Error) else type(error).__name__
        print("AIGMOS LIVE | ERROR | mode=%s | %s | no retry" % (args.mode,code))
        return 1


if __name__=="__main__":
    raise SystemExit(main())
