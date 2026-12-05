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

    registry.register("cw.revision", handler("revision", ()), effect="read")
    registry.register("cw.entity", handler("entity", ("expected", "address")), effect="read")
    registry.register("cw.property", handler("property", ("expected", "address", "key")), effect="read")
    registry.register("cw.list", handler("list", ("expected",), ("after", "limit")), effect="read")
    registry.register("cw.apply", handler("apply", ("expected", "request_id", "operations")), effect="write")
