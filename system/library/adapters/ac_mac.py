# deps: []
# libs: []
# target: CP
"""Candidate AC decision message authentication. Transport must verify HTTPS.
No management operations, no credentials, no resource access.
"""
import json
import hmac
import secrets

_FIELDS = {"instance", "subject", "kind", "action", "target", "nonce"}


def _encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")


class DecisionMAC:
    def __init__(self, key, instance):
        if type(key) is not bytes or len(key) != 32:
            raise ValueError("Expected 32-byte binding key")
        if type(instance) is not str or not instance:
            raise ValueError("Expected instance")
        self._key = key
        self._instance = instance

    def _mac(self, direction, body):
        return hmac.digest(self._key, direction + b"\x00" + _encode(body), "sha256").hex()

    def _valid(self, query):
        return (type(query) is dict and set(query) == _FIELDS
                and all(type(v) is str and 0 < len(v) <= 4096 for v in query.values())
                and query["instance"] == self._instance
                and query["kind"] in ("commands", "resources")
                and (query["kind"] != "commands" or query["action"] == "execute")
                and len(query["nonce"]) == 64
                and all(c in "0123456789abcdef" for c in query["nonce"]))

    def request(self, subject, kind, action, target):
        query = {"instance": self._instance, "subject": subject, "kind": kind,
                 "action": action, "target": target, "nonce": secrets.token_hex(32)}
        if not self._valid(query):
            raise ValueError("Invalid decision query")
        return {"query": query, "mac": self._mac(b"ac.request.v1", query)}

    def respond(self, envelope, decide):
        if type(envelope) is not dict or set(envelope) != {"query", "mac"}:
            raise ValueError("Invalid envelope")
        query, tag = envelope["query"], envelope["mac"]
        if (not self._valid(query) or type(tag) is not str or len(tag) != 64
                or not tag.isascii()
                or not hmac.compare_digest(tag, self._mac(b"ac.request.v1", query))):
            raise ValueError("Invalid request authentication")
        try:
            verdict = decide(query.copy())
        except Exception:
            verdict = "deny"
        body = {"query": query.copy(), "decision": "allow" if verdict == "allow" else "deny"}
        return {"body": body, "mac": self._mac(b"ac.response.v1", body)}

    def verify(self, request, response):
        """Use only against the current outstanding request; discard after use."""
        try:
            body, tag = response["body"], response["mac"]
            if (set(response) != {"body", "mac"} or set(body) != {"query", "decision"}
                    or not self._valid(request["query"]) or body["query"] != request["query"]
                    or body["decision"] not in ("allow", "deny")
                    or type(tag) is not str or len(tag) != 64 or not tag.isascii()
                    or not hmac.compare_digest(tag, self._mac(b"ac.response.v1", body))):
                return "deny"
            return body["decision"]
        except Exception:
            return "deny"

    def check(self, transport, subject, kind, action, target):
        """One synchronous exchange; transport is trusted verified HTTPS binding."""
        try:
            request = self.request(subject, kind, action, target)
            expected = {"query": request["query"].copy(), "mac": request["mac"]}
            return self.verify(expected, transport(request))
        except Exception:
            return "deny"
