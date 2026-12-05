# deps: ["HC.CS", "DWH"]
# libs: ["ERROR"]
# target: CP
"""Explicit selected CW command bindings; candidate grammar UNLOCKED.

No arbitrary SQL, caller-supplied database names or inferred mount.
The selected capability resolves the exact configured mount on each use.
"""
import json
from system.hc.cs.outcome import success
from system.lib.contracts.errors import Error
from system.library.commands.cw.revision import bind as bind_revision
from system.library.commands.cw.entity import bind as bind_entity
from system.library.commands.cw.property import bind as bind_property
from system.library.commands.cw.list import bind as bind_list
from system.library.commands.cw.apply import bind as bind_apply


def register(registry, errors, capabilities):
    # Snapshot exact mount names; capability objects are trusted.
    bindings = dict(capabilities)

    def fail():
        errors.fail("CS_ARGUMENT", "Invalid CW command arguments", "DWH")

    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate key")
            result[key] = value
        return result

    def reject_constant(value):
        raise ValueError("Invalid constant")

    def handler(operation, fields, optional=()):
        def run(raw, context):
            parts = raw.split(None, 1)
            if not parts or parts[0] not in bindings:
                fail()
            try:
                args = json.loads(parts[1], object_pairs_hook=unique,
                                  parse_constant=reject_constant) if len(parts) == 2 else {}
                if (type(args) is not dict or not set(fields).issubset(args)
                        or not set(args).issubset(set(fields).union(optional))):
                    fail()
                return success(getattr(bindings[parts[0]], operation)(**args))
            except Error:
                raise
            except Exception:
                errors.fail("CW_OPERATION", "CW operation failed", "DWH")
        return run

    registry.register_source("/system/library/commands/cw/revision.py",
                             bind_revision(handler), effect="read")
    registry.register_source("/system/library/commands/cw/entity.py",
                             bind_entity(handler), effect="read")
    registry.register_source("/system/library/commands/cw/property.py",
                             bind_property(handler), effect="read")
    registry.register_source("/system/library/commands/cw/list.py",
                             bind_list(handler), effect="read")
    registry.register_source("/system/library/commands/cw/apply.py",
                             bind_apply(handler), effect="write")
