# deps: ["TEST.Q_COMPOSITION", "Q"]
# libs: []
# target: CP
"""Native acceptance harness regression; no network."""
from tests.q_runtime_live import run
from tests.system.test_q_composition import PROFILE, Provider


def test_live_harness():
    class Scripted(Provider):
        def chat(self, request, deadline):
            self.trace.append(request)
            return {"request_id":request["request_id"], "model":"fixture",
                    "digest":"a"*64, "text":"pong"}

        def stream_chat(self, request, deadline, emit):
            self.trace.append(request)
            emit("response","pong")
            return {"request_id":request["request_id"], "model":"fixture",
                    "digest":"a"*64, "text":"pong"}

    for mode in ("generate","chat","compatible","q","stream"):
        provider = Scripted()
        result = run(dict(PROFILE,provider="ollama",stream=mode=="stream"),mode,provider)
        assert result["mode"] == mode and len(provider.trace) == 1
        assert result["elapsed_ms"] >= 0


LIVE_HARNESS_CASES=(("LIVE_HARNESS.standalone",test_live_harness),)
