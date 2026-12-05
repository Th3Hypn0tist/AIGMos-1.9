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
from system.hc.cs.outcome import success
from system.library.commands.ac.grant import bind as bind_grant
from system.library.commands.ac.revoke import bind as bind_revoke
from system.library.commands.iam.memberships.set import bind as bind_memberships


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

    registry.register_source("/system/library/commands/ac/grant.py",
                             bind_grant(grant_handler), effect="control")
    registry.register_source("/system/library/commands/ac/revoke.py",
                             bind_revoke(grant_handler), effect="control")
    registry.register_source("/system/library/commands/iam/memberships/set.py",
                             bind_memberships(iam, require, invalid), effect="control")
