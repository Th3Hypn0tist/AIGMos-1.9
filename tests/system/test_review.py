# deps: ["Q", "HC.CS", "AC"]
# libs: ["STRUCTURED"]
# target: CP
"""Native evidence review, inert feedback and actual QC regressions."""
import json
from pathlib import Path
from system.cm.q.review import Review
from system.cm.q.roles import Roles
from tests.system.test_qc_service import fixture, advance


REF = "#ROLES:system:evidence_review.role"
CANDIDATE = {"id": "a", "name": "Alpha", "definition": "Alpha topic"}
ADDRESS = "#ABS:Source:s:Chat:c:Message:m"
TEXT = "Ääni. Beta is documented here."
REPLY = {"decision": "NEW_PROPOSAL", "quote": "Beta is documented",
         "name": "Beta", "definition": "Beta topic"}


def binding():
    roles = Roles.from_roots(Path(__file__).resolve().parents[2] / "system/library/roles", None)
    digest = roles.pin(REF)
    # This fixture uses the selected MEM backend, not a syntax-derived
    # assumption about dollar addresses in other installations.
    task = Review(REF, digest, lambda target: target == "$out")
    plan = {"role": REF, "role_digest": digest, "TEXT": TEXT,
            "DEFINITION": {"candidate": CANDIDATE, "address": ADDRESS}, "target": "$out"}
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
    for decision in ("ACCEPT", "REJECT", "UNRESOLVED", "NEW_PROPOSAL"):
        raw = dict(REPLY, decision=decision)
        if decision != "NEW_PROPOSAL":
            raw.update(name="", definition="")
        if decision == "UNRESOLVED":
            raw["quote"] = ""
        result = task.project(plan, raw)
        assert result["decision"] == decision and result["candidate"] == CANDIDATE
        assert result["authority"] == "ram_proposal_only"
        if decision == "UNRESOLVED":
            assert result["anchor"] is None
        else:
            anchor = result["anchor"]
            assert anchor == {"address": ADDRESS, "start": 6, "end": 24, "quote": REPLY["quote"]}
            assert TEXT[anchor["start"]:anchor["end"]] == anchor["quote"]
        assert result["proposal"] == (
            {"name": "Beta", "definition": "Beta topic"} if decision == "NEW_PROPOSAL" else None)


def test_invalid_evidence():
    _, task, plan = binding()
    for raw in (dict(REPLY, quote="invented"), dict(REPLY, quote=""),
                dict(REPLY, quote="beta is documented"),
                dict(REPLY, decision="ACCEPT"), dict(REPLY, decision="UNRESOLVED"),
                dict(REPLY, name=" "), dict(REPLY, definition=""),
                dict(REPLY, authority="grant"), dict(REPLY, decision=True)):
        rejects(lambda: task.project(plan, raw))
    rejects(lambda: task.project(dict(plan, TEXT=TEXT + " " + TEXT), REPLY))
    rejects(lambda: task.project(dict(plan, TEXT="x"*2401), REPLY))
    rejects(lambda: task.project(dict(plan, role_digest="b"*64), REPLY))
    rejects(lambda: task.project(dict(plan, target="#STORE:out"), REPLY))
    rejects(lambda: task.project(dict(plan, DEFINITION={"candidate": CANDIDATE,
        "address": ADDRESS, "model": "other"}), REPLY))
    rejects(lambda: task.project(dict(plan, DEFINITION={"candidate": dict(CANDIDATE, id=" "),
        "address": ADDRESS}), REPLY))


def test_feedback():
    _, task, plan = binding()
    review = task.project(plan, REPLY)
    base = {"list_id": "topics", "revision": 2,
            "definition": {"name": "Topics", "items": [CANDIDATE]}}
    prior = json.dumps(base, sort_keys=True)
    proposed = task.feedback(plan, review, base, "b")
    assert proposed["requires_operator_approval"] is True
    assert proposed["expected_latest"] == 2 and proposed["list_id"] == "topics"
    assert [row["id"] for row in proposed["definition"]["items"]] == ["a", "b"]
    assert proposed["evidence"] == review["anchor"]
    assert json.dumps(base, sort_keys=True) == prior
    rejects(lambda: task.feedback(plan, review, base, "a"))
    rejects(lambda: task.feedback(plan, review, dict(base, revision=True), "b"))
    rejects(lambda: task.feedback(plan, review, dict(base, list_id="../topics"), "b"))
    rejects(lambda: task.feedback(plan, dict(review, anchor=dict(review["anchor"], start=0)), base, "b"))
    rejects(lambda: task.feedback(plan, dict(review, authority="approved"), base, "b"))
    rejects(lambda: task.feedback(dict(plan, TEXT="No matching evidence."), review, base, "b"))
    duplicate = dict(base, definition={"name": "Topics", "items": [
        CANDIDATE, {"id": "c", "name": "beta", "definition": "Existing"}]})
    rejects(lambda: task.feedback(plan, review, duplicate, "b"))


def test_qc_review():
    for fault in ("none", "quote", "target", "role_denied", "revoked"):
        boot, service, _, state, trace = fixture(
            role_resource=None if fault == "role_denied" else REF)
        try:
            roles, task, plan = binding()
            service.worker._roles = roles
            service.worker._tasks["default"] = task
            # The source text is read from the actual guarded STATE at
            # dequeue. No additional inference service or persistence.
            service.prepare = lambda alias, prompt, read: {
                "role": REF, "role_digest": roles.pin(REF),
                "TEXT": read(prompt), "DEFINITION": plan["DEFINITION"]}
            boot.execute("set $source " + json.dumps(TEXT), "token-a").require_success()
            raw = dict(REPLY, quote="invented") if fault == "quote" else REPLY
            state["response"] = json.dumps(raw)
            if fault == "revoked":
                state["revoke"] = True
            target = "$done" if fault == "target" else "$out"
            admitted = boot.execute("qc " + target + " $source", "token-a").require_success()
            assert admitted.poll() is None
            advance(boot)
            result = admitted.poll()
            assert result is not None
            if fault == "none":
                assert result.require_success().value == task.project(plan, REPLY)
                assert boot.execute("get $out", "token-a").value == result.value
            else:
                assert result.is_failure()
                if fault in ("role_denied", "revoked"):
                    assert result.error.record["code"] == "AC_DENIED"
                assert boot.execute("get $out", "token-b").value is True
            assert len(trace) == (0 if fault in ("target", "role_denied") else 1)
            assert boot.execute("get $done", "token-b").value is False
            if trace:
                assert trace[0]["input"]["TEXT"] == TEXT
                assert trace[0]["input"]["DEFINITION"] == plan["DEFINITION"]
                assert TEXT not in trace[0]["role"]["system"]
        finally:
            boot.close()


REVIEW_CASES = (("REVIEW.decisions", test_decisions),
                ("REVIEW.invalid_evidence", test_invalid_evidence),
                ("REVIEW.feedback", test_feedback),
                ("REVIEW.qc_review", test_qc_review))
