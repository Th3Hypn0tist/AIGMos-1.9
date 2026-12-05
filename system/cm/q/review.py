# deps: ["Q"]
# libs: ["STRUCTURED"]
# target: CP
"""Evidence-grounded QC task and inert feedback proposal (Q-07).

Reference: KE a1b0b9b588235dc1eb3963c0cb2c66f57cf749bc core/review.py.
No inference, source discovery, identity resolution, list mutation,
authority or persistence here. Selected QC uses the existing actor and
CS publication path. The trusted owner must bind a volatile result
target explicitly; syntax alone is not a storage guarantee.
"""
from system.cm.q.profiles import _digest
from system.lib.classification import normalize, _text
from system.lib.structured import encode, decode, validate


SCHEMA = {"type": "object", "additionalProperties": False,
          "required": ["decision", "quote", "name", "definition"],
          "properties": {
              "decision": {"type": "string", "enum": [
                  "ACCEPT", "REJECT", "UNRESOLVED", "NEW_PROPOSAL"]},
              "quote": {"type": "string", "maxLength": 500},
              "name": {"type": "string", "maxLength": 256},
              "definition": {"type": "string", "maxLength": 1600}}}


def _exact(value, keys):
    if type(value) is not dict or set(value) != set(keys):
        raise ValueError("Invalid review structure")


class Review:
    def __init__(self, role, digest, volatile_target):
        if (type(role) is not str or not role.startswith("#ROLES:")
                or not role.endswith(".role") or not _digest(digest)
                or len(digest) != 64 or not callable(volatile_target)):
            raise ValueError("Invalid review binding")
        self._role, self._digest = role, digest
        self._volatile_target = volatile_target

    def prepare(self, plan):
        if (plan["role"] != self._role or plan["role_digest"] != self._digest
                or self._volatile_target(plan.get("target")) is not True):
            raise ValueError("Invalid review role or result target")
        text = _text(plan["TEXT"], 2400)
        definition = plan["DEFINITION"]
        _exact(definition, ("candidate", "address"))
        candidate = definition["candidate"]
        _exact(candidate, ("id", "name", "definition"))
        candidate = normalize({"name": "review", "items": [candidate]})["items"][0]
        address = _text(definition["address"], 4096)
        return dict(plan, TEXT=text, DEFINITION={
            "candidate": {k: candidate[k] for k in ("id", "name", "definition")},
            "address": address})

    def check_role(self, role):
        if role["digest"] != self._digest or encode(role["schema"]) != encode(SCHEMA):
            raise ValueError("Review role schema mismatch")

    def project(self, plan, value):
        plan = self.prepare(plan)
        validate(SCHEMA, value)
        decision, quote = value["decision"], value["quote"]
        text = plan["TEXT"]
        anchor, proposal = None, None
        if decision == "UNRESOLVED":
            if quote or value["name"] or value["definition"]:
                raise ValueError("Unexpected unresolved evidence or proposal")
        else:
            if not quote.strip():
                raise ValueError("Missing review quote")
            start = text.find(quote)
            if start < 0 or text.find(quote, start + 1) >= 0:
                raise ValueError("Missing or ambiguous review quote")
            anchor = {"address": plan["DEFINITION"]["address"],
                      "start": start, "end": start + len(quote), "quote": quote}
        if decision == "NEW_PROPOSAL":
            proposal = {"name": _text(value["name"], 256),
                        "definition": _text(value["definition"], 1600)}
        elif value["name"] or value["definition"]:
            raise ValueError("Unexpected review proposal")
        # This label describes inert data, never a permission or proof
        # of semantic truth. The anchor uses Unicode character offsets
        # relative to the exact supplied TEXT, not a byte/file offset.
        return {"decision": decision, "candidate": plan["DEFINITION"]["candidate"],
                "anchor": anchor, "proposal": proposal,
                "authority": "ram_proposal_only"}

    def feedback(self, plan, review, base, item_id):
        """Return a proposed append-only revision, never apply it.

        Revalidate against the original evidence/plan; the authority
        label alone is insufficient. Revision comparison and operator
        authorization belong to the separate persistence operation.
        """
        _exact(review, ("decision", "candidate", "anchor", "proposal", "authority"))
        if review["decision"] != "NEW_PROPOSAL":
            raise ValueError("Feedback requires new proposal")
        _exact(review["anchor"], ("address", "start", "end", "quote"))
        _exact(review["proposal"], ("name", "definition"))
        raw = {"decision": "NEW_PROPOSAL", "quote": review["anchor"]["quote"],
               "name": review["proposal"]["name"], "definition": review["proposal"]["definition"]}
        verified = self.project(plan, raw)
        if encode(verified) != encode(review):
            raise ValueError("Feedback evidence mismatch")
        _exact(base, ("list_id", "revision", "definition"))
        ident, revision = base["list_id"], base["revision"]
        if (type(ident) is not str or not 1 <= len(ident) <= 64
                or ident[0] not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
                or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for c in ident)
                or type(revision) is not int or not 1 <= revision < 9007199254740991):
            raise ValueError("Invalid feedback list revision")
        definition = normalize(base["definition"])
        item = {"id": item_id, **verified["proposal"]}
        if any(row["name"].strip().casefold() == item["name"].strip().casefold()
               for row in definition["items"]):
            raise ValueError("Feedback name already present")
        revised = normalize({"name": definition["name"], "items": definition["items"] + [item]})
        return {"list_id": ident, "expected_latest": revision, "definition": revised,
                "evidence": verified["anchor"], "requires_operator_approval": True}
