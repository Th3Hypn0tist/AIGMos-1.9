# deps: ["Q", "HC.CS"]
# libs: ["STRUCTURED"]
# target: CP
"""Explicit generic classifier binding over the existing stateless QC worker.

Model/profile, role pin and protocol are trusted alias configuration.
No inference, new scheduler, persistence or authority in this module.
A successful classification covers every supplied ID exactly once.
Technical failures have no semantic decisions. UNLOCKED port ABI.
"""
import math
from system.lib.classification import normalize
from system.lib.structured import encode, decode, validate
from system.cm.q.profiles import _digest
from system.hc.cs.outcome import Outcome, PendingOutcome


DECISIONS_SCHEMA = {"type": "object", "properties": {
    "decisions": {"type": "array", "items": {"type": "object", "properties": {
        "id": {"type": "string"}, "accepted": {"type": "boolean"}},
        "required": ["id", "accepted"], "additionalProperties": False}}},
    "required": ["decisions"], "additionalProperties": False}
SCORES_SCHEMA = {"type": "object", "properties": {
    "value": {"type": "array", "items": {"type": "string"}},
    "scores": {"type": "object", "additionalProperties": True},
    "threshold": {"type": "number", "minimum": 0, "maximum": 1}},
    "required": ["value", "scores", "threshold"], "additionalProperties": False}


class Classifier:
    def __init__(self, role, digest, protocol, threshold=None):
        if (type(role) is not str or not role.startswith("#ROLES:")
                or not role.endswith(".role") or not _digest(digest)
                or len(digest) != 64 or protocol not in ("decisions", "native_scores")
                or (protocol == "decisions" and threshold is not None)
                or (protocol == "native_scores" and
                    (type(threshold) not in (int, float) or not 0 <= threshold <= 1))):
            raise ValueError("Invalid classifier binding")
        self._role, self._digest = role, digest
        self._protocol, self._threshold = protocol, threshold

    def prepare(self, plan):
        if (plan["role"] != self._role or plan["role_digest"] != self._digest
                or type(plan["TEXT"]) is not str or not plan["TEXT"].strip()
                or len(plan["TEXT"].encode("utf-8")) > 1048576):
            raise ValueError("Invalid classifier input or role")
        return dict(plan, DEFINITION=normalize(plan["DEFINITION"]))

    def check_role(self, role):
        expected = DECISIONS_SCHEMA if self._protocol == "decisions" else SCORES_SCHEMA
        if role["digest"] != self._digest or encode(role["schema"]) != encode(expected):
            raise ValueError("Classifier role schema mismatch")

    def project(self, plan, value):
        plan = self.prepare(plan)
        ids = [row["id"] for row in plan["DEFINITION"]["items"]]
        expected = set(ids)
        if self._protocol == "decisions":
            validate(DECISIONS_SCHEMA, value)
            decisions = {}
            for row in value["decisions"]:
                ident = row["id"]
                if ident not in expected or ident in decisions:
                    raise ValueError("Invalid classifier decision identity")
                decisions[ident] = (row["accepted"], None)
            if set(decisions) != expected:
                raise ValueError("Incomplete classifier coverage")
        else:
            validate(SCORES_SCHEMA, value)
            if value["threshold"] != self._threshold or set(value["scores"]) != expected:
                raise ValueError("Invalid classifier score coverage")
            decisions = {}
            for ident, score in value["scores"].items():
                if type(score) not in (int, float) or not math.isfinite(score) or not 0 <= score <= 1:
                    raise ValueError("Invalid classifier score")
                decisions[ident] = (score >= self._threshold, score)
            selected = value["value"]
            if (len(selected) != len(set(selected)) or set(selected) !=
                    {ident for ident, (accepted, _) in decisions.items() if accepted}):
                raise ValueError("Inconsistent classifier decision")
        ports = {"ACCEPTED": [], "REJECTED": [], "ERROR": None}
        for ident in ids:
            accepted, score = decisions[ident]
            ports["ACCEPTED" if accepted else "REJECTED"].append({"id": ident, "score": score})
        return ports


def completion_ports(outcome):
    """Trusted consumer projection. Never read a previous STATE target.

    Pending is None. A failed Outcome is ERROR only (not a negative result).
    The successful envelope is the value of the correlated completion.
    No automatic error-state write, extra command or exception suppression.
    """
    if isinstance(outcome, PendingOutcome):
        outcome = outcome.poll()
    if outcome is None:
        return None
    if not isinstance(outcome, Outcome):
        raise ValueError("Invalid classifier completion")
    if outcome.is_failure():
        return {"ACCEPTED": None, "REJECTED": None,
                "ERROR": {"code": outcome.error.record["code"]}}
    value = outcome.value
    if (type(value) is not dict or set(value) != {"ACCEPTED", "REJECTED", "ERROR"}
            or value["ERROR"] is not None or type(value["ACCEPTED"]) is not list
            or type(value["REJECTED"]) is not list):
        raise ValueError("Not a classifier completion")
    return decode(encode(value))
