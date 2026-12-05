# deps: ["HC.CS", "IAM"]
# libs: []
# target: MP
"""Concrete IAM membership mutation through selected management authority."""
import json
from system.hc.cs.outcome import success


def bind(iam, require, invalid):
    def handle(raw, context):
        parts = raw.split(None, 1)
        if len(parts) != 2:
            invalid()
        uid = parts[0]
        try:
            groups = json.loads(parts[1])
        except ValueError:
            invalid()
        if (type(groups) is not list
                or not all(type(g) is str and g for g in groups)
                or len(set(groups)) != len(groups)):
            invalid()
        require("iam.memberships.set", (uid, tuple(groups)))
        iam.set_memberships(uid, groups)
        return success()
    return handle
