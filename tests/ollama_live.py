"""Opt-in live local Ollama protocol probe; no source data or STATE writes."""
import argparse
import json
import time
from system.library.adapters.ollama import Ollama
from system.library.adapters.openai_compatible import OpenAIChat, CompatibleHTTP
from system.cm.q.structured import decode, validate


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port", type=int, default=11434)
    p.add_argument("--model")
    p.add_argument("--digest")
    p.add_argument("--mode", choices=("generate", "chat", "compatible"), default="compatible")
    p.add_argument("--num-ctx", type=int, default=2048)
    p.add_argument("--timeout", type=int, default=120)
    p.add_argument("--max-tokens", type=int, default=256)
    args = p.parse_args()
    if bool(args.model) != bool(args.digest):
        p.error("Select both model and exact digest")
    if not 1 <= args.max_tokens <= args.num_ctx <= 16777216 or not 1 <= args.timeout <= 86400:
        p.error("Invalid budget")
    try:
        native = Ollama(port=args.port, mode="chat" if args.mode == "chat" else "generate")
        if not args.model:
            print(json.dumps(native.inventory(), indent=2))
            return 0
        adapter = native
        if args.mode == "compatible":
            adapter = OpenAIChat("ollama",
                CompatibleHTTP("http://127.0.0.1:%d/v1" % args.port),
                {args.model: args.num_ctx}, pin=native.check_pin)
        digest = args.digest.removeprefix("sha256:")
        profile = {"provider": "ollama", "model": args.model, "digest": digest,
            "timeout_seconds": args.timeout, "max_tokens": args.max_tokens,
            "num_ctx": args.num_ctx, "stream": False, "think": False,
            "view_thinking": False}
        schema = {"type": "boolean"}
        request = {"request_id": 1, "profile": profile,
            "role": {"system": "Return exactly the JSON boolean false without explanation.",
                     "schema": schema},
            "input": {"TEXT": "Synthetic smoke test", "DEFINITION": {"expected": False}}}
        start = time.monotonic()
        deadline = start + args.timeout
        if not adapter.check_pin(profile):
            raise ValueError("Selected pin missing")
        result = adapter.invoke(request, deadline)
        if (result["request_id"] != 1 or result["model"] != args.model
                or result["digest"] != digest or not adapter.check_pin(profile)
                or time.monotonic() >= deadline
                or validate(schema, decode(result["json"])) is not False):
            raise ValueError("Completion verification failed")
        print("OLLAMA LIVE | OK | mode=" + args.mode + " | result=false | elapsed_ms=%.3f"
              % ((time.monotonic() - start) * 1000))
        return 0
    except Exception as error:
        print("OLLAMA LIVE | ERROR | " + type(error).__name__ + " | no retry")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
