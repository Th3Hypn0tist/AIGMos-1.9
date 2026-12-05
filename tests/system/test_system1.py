# deps: ["Q", "HC.CS", "AC"]
# libs: []
# target: CP
"""Native System1 protocol regressions; no network or model dependency."""
import json
from system.library.adapters.system1 import System1, normalize, compile_questions, batches
from system.library.adapters.ollama import LocalHTTP, Ollama
from tests.system.test_qc_service import fixture, advance
from system.cm.q.roles import Roles

REF = "#ROLES:review.role"
DEF = {"name": "Topics", "items": [
    {"id": "alpha", "name": "Alpha", "definition": "Alpha subject"},
    {"id": "beta", "name": "Beta", "definition": "Beta subject"}]}
SCHEMA = {"type": "object", "properties": {
    "value": {"type": "array", "items": {"type": "string"}},
    "scores": {"type": "object", "properties": {
        "alpha": {"type": "number"}, "beta": {"type": "number"}},
        "required": ["alpha", "beta"], "additionalProperties": False},
    "threshold": {"type": "number"}},
    "required": ["value", "scores", "threshold"], "additionalProperties": False}


def req(definition=None):
    return {"request_id": 7, "profile": {"provider": "system1", "model": "any-native-model",
             "digest": "a"*64, "stream": False, "think": False, "view_thinking": False},
            "role": {"digest": "b"*64, "schema": SCHEMA, "system": "Native task contract"},
            "input": {"TEXT": "Alpha subject", "DEFINITION": DEF if definition is None else definition}}


def rejects(fn, expected=ValueError):
    try:
        fn()
    except expected:
        return
    raise AssertionError("Expected failure")


def test_native_scores():
    for score, expected in ((0.0, []), (1.0, ["alpha", "beta"]), (0.5, ["alpha", "beta"])):
        calls = []
        def transport(route, payload, deadline):
            calls.append(payload)
            assert route == "/v1/systemone" and deadline == 10
            assert payload["model"] == "any-native-model"
            assert payload["state"] == "Alpha subject"
            assert set(payload) == {"model", "state", "questions"}
            return {"answers": {key: {"type": "noul", "noul": score}
                                for key in payload["questions"]}}
        adapter = System1(transport, lambda p: True, "b"*64, clock=lambda: 0)
        result = adapter.invoke_authorized(req(), 10, lambda: True)
        assert result["request_id"] == 7 and result["digest"] == "a"*64
        value = json.loads(result["json"])
        assert value == {"value": expected, "scores": {"alpha": score, "beta": score},
                         "threshold": 0.5}
        assert len(calls) == 1
    adapter = System1(lambda *a: None, lambda p: True, "b"*64, clock=lambda: 0)
    value = json.loads(adapter.invoke_authorized(req({"name": "Empty", "items": []}),
                       10, lambda: True)["json"])
    assert value["value"] == [] and value["scores"] == {}


def test_order_and_batches():
    for definition in (DEF, {"name": "Topics", "items": list(reversed(DEF["items"]))}):
        for size in (1, 8):
            def transport(route, payload, deadline):
                return {"answers": {key: {"type": "noul", "noul":
                    0.9 if "Alpha" in q["instructions"] else 0.1}
                    for key, q in reversed(list(payload["questions"].items()))}}
            adapter = System1(transport, lambda p: True, "b"*64,
                              batch_size=size, clock=lambda: 0)
            value = json.loads(adapter.invoke_authorized(req(definition), 10,
                               lambda: True)["json"])
            assert value["value"] == ["alpha"] and value["scores"] == {"alpha": 0.9, "beta": 0.1}
    big = {"name": "Topics", "items": [
        {"id": str(i), "name": "Test", "definition": "x"*1500} for i in range(13)]}
    assert len(list(batches(compile_questions(big), 12))) > 1
    rejects(lambda: normalize({"name": "x", "items": [DEF["items"][0]]*2}))
    rejects(lambda: compile_questions({"name": "x", "items": [
        dict(DEF["items"][0], include=["x"*512]*12)]}))
    rejects(lambda: list(batches([], True)))


def test_invalid_answers():
    for answers in ({}, {"unknown": {"type": "noul", "noul": 1}},
                    {"0": {"type": "noul", "noul": True}, "1": {"type": "noul", "noul": 0}},
                    {"0": {"type": "noul", "noul": float("nan")}, "1": {"type": "noul", "noul": 0}},
                    {"0": {"type": "noul", "noul": 2}, "1": {"type": "noul", "noul": 0}},
                    {"0": {"type": "other", "noul": 1}, "1": {"type": "noul", "noul": 0}}):
        adapter = System1(lambda *a: {"answers": answers}, lambda p: True,
                          "b"*64, clock=lambda: 0)
        rejects(lambda: adapter.invoke_authorized(req(), 10, lambda: True))
    adapter = System1(lambda *a: None, lambda p: True, "b"*64, clock=lambda: 0)
    bad = req()
    bad["role"]["digest"] = "c"*64
    rejects(lambda: adapter.invoke_authorized(bad, 10, lambda: True))
    bad = req()
    bad["input"]["TEXT"] = "x"*1601
    rejects(lambda: adapter.invoke_authorized(bad, 10, lambda: True))
    rejects(lambda: LocalHTTP(clock=lambda: 0)("/v1/systemone", None, 10))


def test_authority_pin_deadline():
    for fault, expected in (("authority", PermissionError), ("pin", ValueError),
                            ("deadline", TimeoutError)):
        state = {"allowed": True, "pin": True, "now": 0, "calls": 0}
        def transport(route, payload, deadline):
            state["calls"] += 1
            if fault == "authority":
                state["allowed"] = False
            elif fault == "pin":
                state["pin"] = False
            else:
                state["now"] = deadline
            return {"answers": {"0": {"type": "noul", "noul": 1}}}
        adapter = System1(transport, lambda p: state["pin"], "b"*64,
                          batch_size=1, clock=lambda: state["now"])
        rejects(lambda: adapter.invoke_authorized(req(), 10, lambda: state["allowed"]), expected)
        assert state["calls"] == 1


def test_cs_integration():
    # Selected fixture provider name is deliberately not model-specific.
    # Retain actual BOOT/AC/CS/Runner service and change trusted test wiring.
    for revoked in (False, True):
        boot, service, sessions, _, _ = fixture()
        try:
            roles = Roles({REF: {"kind": "role", "protocol": "fixture",
                "version": 1, "role_id": "review", "system_prompt": "Native task contract",
                "output_schema": SCHEMA}})
            service.worker._roles = roles
            service.prepare = lambda alias, prompt, read: {
                "role": REF, "role_digest": roles.pin(REF), "TEXT": read(prompt),
                "DEFINITION": DEF}
            calls = []
            def transport(route, payload, deadline):
                calls.append(route)
                if revoked:
                    sessions.pop("token-a", None)
                return {"answers": {key: {"type": "noul", "noul": 0.75}
                                    for key in payload["questions"]}}
            native = Ollama(lambda *a: {"models": [{"name": "fixture", "digest": "a"*64}]})
            service.worker._providers["ollama"] = System1(
                transport, native.check_pin, roles.pin(REF), provider="ollama", batch_size=1)
            admitted = boot.execute("qc $out $source", "token-a").require_success()
            advance(boot)
            assert admitted.poll().is_failure() is revoked
            if revoked:
                assert boot.execute("get $out", "token-b").value is True
                assert len(calls) == 1
            else:
                value = boot.execute("get $out", "token-a").value
                assert value == {"value": ["alpha", "beta"], "scores": {"alpha": 0.75, "beta": 0.75},
                                 "threshold": 0.5}
                assert len(calls) == 2
        finally:
            boot.close()


SYSTEM1_CASES = (("SYSTEM1.native_scores", test_native_scores),
                 ("SYSTEM1.order_batches", test_order_and_batches),
                 ("SYSTEM1.invalid_answers", test_invalid_answers),
                 ("SYSTEM1.authority_pin_deadline", test_authority_pin_deadline),
                 ("SYSTEM1.cs_integration", test_cs_integration))
