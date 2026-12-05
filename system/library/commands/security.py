# deps: ["HC.CS", "AC", "IAM"]
# libs: ["ERROR"]
# target: MP
"""Trusted selected security command composition, UNLOCKED grammar.

The independently provisioned authority callback must authorize the exact
mutation, including all affected descendants/principals and escalation
effects. Command execute permission alone is insufficient. No default
management authority, IAM tier mapping, credential argument or parent
mutation. Register only with a private persistence composition.
"""
import json
from system.hc.cs.outcome import success


def register(registry, errors, boundary, access, iam, authority):
    if not callable(authority):
        raise ValueError("Explicit management authority required")

    def require(command, details):
        actor = boundary.management_actor(command)
        try:
            allowed = authority(actor, command, details) is True
        except Exception:
            allowed = False
        if not allowed:
            errors.fail("AC_DENIED", "Management denied", "AC")

    def invalid():
        errors.fail("CS_ARGUMENT", "Invalid management arguments", "AC")

    def grant_handler(grant):
        command = "ac.grant" if grant else "ac.revoke"
        def handler(raw, context):
            parts = raw.split()
            if len(parts) not in (4, 5):
                invalid()
            kind, target, action, principal = parts[:4]
            if ((principal == "all" and len(parts) != 4)
                    or (principal in ("user", "group") and len(parts) != 5)
                    or principal not in ("all", "user", "group")
                    or kind not in ("commands", "resources")):
                invalid()
            value = parts[4] if len(parts) == 5 else None
            require(command, (kind, target, action, principal, value))
            access.change_grant(kind, target, action, principal, value,
                                grant, iam.has_principal)
            return success()
        return handler

    def memberships(raw, context):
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

    registry.register("ac.grant", grant_handler(True), effect="control")
    registry.register("ac.revoke", grant_handler(False), effect="control")
    registry.register("iam.memberships.set", memberships, effect="control")
