# deps: ["Q", "HC.CS", "AC"]
# libs: ["STRUCTURED"]
# target: CP
"""Native generic classifier and actual selected QC completion tests."""
import json
from system.cm.q.classifier import Classifier, DECISIONS_SCHEMA, SCORES_SCHEMA, completion_ports
from system.cm.q.roles import Roles
from system.library.adapters.system1 import System1
from tests.system.test_qc_service import fixture, advance

REF = "#ROLES:review.role"
DEF = {"name": "Topics", "items": [
    {"id": "a", "name": "Alpha", "definition": "Alpha subject"},
    {"id": "b", "name": "Beta", "definition": "Beta subject"}]}


def binding(protocol="decisions"):
    schema = DECISIONS_SCHEMA if protocol == "decisions" else SCORES_SCHEMA
    roles = Roles({REF: {"kind": "role", "protocol": "fixture",
                        "version": 1, "role_id": "review",
                        "system_prompt": "Classify each supplied ID.", "output_schema": schema}})
    digest = roles.pin(REF)
    task = Classifier(REF, digest, protocol, None if protocol == "decisions" else 0.5)
    plan = {"role": REF, "role_digest": digest, "TEXT": "Alpha", "DEFINITION": DEF}
    return roles, task, plan


def rejects(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("Expected failure")


def test_decisions():
    roles, task, plan = binding()
    task.check_role(roles.structured(REF, roles.pin(REF), lambda x: None))
    for accepted in ([], ["a"], ["a", "b"]):
        value = {"decisions": [{"id": i, "accepted": i in accepted} for i in ("b", "a")]}
        ports = task.project(plan, value)
        assert ports == {"ACCEPTED": [{"id": i, "score": None} for i in accepted],
                         "REJECTED": [{"id": i, "score": None} for i in ("a", "b") if i not in accepted],
                         "ERROR": None}
    for rows in ([{"id": "a", "accepted": False}],
                 [{"id": "a", "accepted": False}, {"id": "a", "accepted": True}],
                 [{"id": "a", "accepted": False}, {"id": "z", "accepted": True}],
                 [{"id": "a", "accepted": 0}, {"id": "b", "accepted": True}]):
        rejects(lambda: task.project(plan, {"decisions": rows}))
    rejects(lambda: task.prepare(dict(plan, role_digest="b"*64)))
    rejects(lambda: task.prepare(dict(plan, DEFINITION={"name":"x","items":[DEF["items"][0]]*2})))


def test_native_scores():
    _, task, plan = binding("native_scores")
    value = {"value": ["b"], "scores": {"a": 0.2, "b": 0.5}, "threshold": 0.5}
    assert task.project(plan, value) == {"ACCEPTED": [{"id":"b","score":0.5}],
        "REJECTED":[{"id":"a","score":0.2}], "ERROR":None}
    for changed in (dict(value, value=[]), dict(value, value=["b","b"]),
                    dict(value, threshold=0.4), dict(value, scores={"a":False,"b":0.5}),
                    dict(value, scores={"a":0.2,"b":1.1}), dict(value, scores={"a":0.2})):
        rejects(lambda: task.project(plan, changed))
    empty = dict(plan, DEFINITION={"name":"x","items":[]})
    assert task.project(empty, {"value":[],"scores":{},"threshold":0.5}) == {
        "ACCEPTED":[], "REJECTED":[], "ERROR":None}


def test_qc_completion():
    for valid in (True, False):
        boot, service, _, state, trace = fixture()
        try:
            roles, task, plan = binding()
            service.worker._roles = roles
            service.worker._tasks["default"] = task
            service.prepare = lambda alias, prompt, read: dict(plan, TEXT=read(prompt))
            state["response"] = json.dumps({"decisions": [
                {"id":"a","accepted":True}, {"id":"b" if valid else "z","accepted":False}]})
            admitted = boot.execute("qc $out $source", "token-a").require_success()
            assert completion_ports(admitted) is None
            advance(boot)
            ports = completion_ports(admitted)
            assert trace[0]["input"]["TEXT"] == "initial"
            assert trace[0]["input"]["DEFINITION"]["items"][0]["id"] == "a"
            if valid:
                assert ports == {"ACCEPTED":[{"id":"a","score":None}],
                                 "REJECTED":[{"id":"b","score":None}],"ERROR":None}
                assert boot.execute("get $out","token-a").value == ports
            else:
                assert ports["ACCEPTED"] is None and ports["REJECTED"] is None
                assert ports["ERROR"]["code"]
                assert boot.execute("get $out","token-a").value is True
        finally:
            boot.close()


def test_native_qc():
    boot, service, _, _, _ = fixture()
    try:
        roles, task, plan = binding("native_scores")
        service.worker._roles = roles
        service.worker._tasks["default"] = task
        service.prepare = lambda alias, prompt, read: dict(plan, TEXT=read(prompt))
        def transport(route, payload, deadline):
            assert route == "/v1/systemone"
            return {"answers": {key: {"type":"noul","noul":0.75 if key=="0" else 0.25}
                                for key in payload["questions"]}}
        service.worker._providers["ollama"] = System1(transport, lambda p: True,
            roles.pin(REF), provider="ollama")
        admitted = boot.execute("qc $out $source","token-a").require_success()
        advance(boot)
        assert completion_ports(admitted) == {"ACCEPTED":[{"id":"a","score":0.75}],
            "REJECTED":[{"id":"b","score":0.25}],"ERROR":None}
    finally:
        boot.close()


CLASSIFIER_CASES = (("CLASSIFIER.decisions", test_decisions),
                    ("CLASSIFIER.native_scores", test_native_scores),
                    ("CLASSIFIER.qc_completion", test_qc_completion),
                    ("CLASSIFIER.native_qc", test_native_qc))
