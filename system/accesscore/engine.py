# deps: []
# libs: []
# target: MP
"""Local AccessCore decision engine. UNLOCKED policy storage ABI.

Identity and structural authority are injected by trusted composition.
No authentication, execution, resource resolution or policy grants from
request context. Exact grants or explicit colon-boundary scopes only.
"""


def _text(value):
    return (type(value) is str and bool(value)
            and not any(c.isspace() or c == "\x00" for c in value))


def _rule(row):
    if (type(row) is not dict
            or set(row) != {"subject", "action", "resource", "scope", "decision"}
            or not all(_text(row[k]) for k in ("subject", "action", "resource"))
            or row["scope"] not in ("exact", "branch")
            or row["decision"] not in ("allow", "deny")
            or type(row["scope"]) is not str or type(row["decision"]) is not str
            or "*" in row["resource"] or row["resource"].endswith(":")):
        raise ValueError("Invalid AccessCore rule")
    return tuple(row[k] for k in ("subject", "action", "resource", "scope", "decision"))


class AccessCore:
    def __init__(self, rules, structural_check, ancestor_checks=()):
        if not callable(structural_check):
            raise ValueError("Structural authority required")
        self._structural = structural_check
        self._ancestors = tuple(ancestor_checks)
        if not all(callable(check) for check in self._ancestors):
            raise ValueError("Invalid ancestor authority")
        self.replace_rules(rules)

    def replace_rules(self, rules):
        """Trusted policy provisioning only; validate before atomic swap."""
        if type(rules) not in (tuple, list):
            raise ValueError("Invalid AccessCore policy")
        candidate = tuple(_rule(row) for row in rules)
        self._rules = candidate

    def decide(self, subject, action, resource, context=None):
        if context is None:
            context = {}
        if (not all(_text(v) for v in (subject, action, resource))
                or type(context) is not dict):
            return "deny"
        try:
            if self._structural(subject, action, resource, context) != "allow":
                return "deny"
            allowed = False
            for who, verb, target, scope, decision in self._rules:
                if who != subject or verb != action:
                    continue
                if resource != target and not (
                        scope == "branch" and resource.startswith(target + ":")):
                    continue
                if decision == "deny":
                    return "deny"
                allowed = True
            if not allowed:
                return "deny"
            for ceiling in self._ancestors:
                if ceiling(subject, action, resource, context) != "allow":
                    return "deny"
            return "allow"
        except Exception:
            return "deny"
