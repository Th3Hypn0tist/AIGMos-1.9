# deps: ["HC.CS"]
# libs: ["ERROR", "STRUCTURED", "TOOL_DEFINITIONS"]
# target: CP
"""Validate and save an inert Tool V1 definition, never grant or invoke."""
from system.hc.cs.outcome import success
from system.lib.structured import decode
from system.lib.tools import Tools


def save(errors, state, registry, ref, row, context):
    """Selected Tool owner, shared by every ordinary definition write."""
    try:
        if (type(ref) is not str or not ref.startswith("#T:") or
                ref[3:].split(":")[0].casefold() == "system"):
            raise ValueError("System tools are read only")
        selected = Tools({ref: row}).resolve(ref)
        if registry.effect(selected["handler"]["ref"]) not in ("read", "compute", "result"):
            raise ValueError("Tool handler is not selected read/compute/result CS")
    except (ValueError, KeyError, TypeError):
        errors.fail("TOOL_DEFINITION", "Tool definition rejected", "TOOL", cs=context)
    state.set(ref, selected)
    return success()


def bind(errors, state, registry):
    def handle(raw, context):
        try:
            request = decode(raw, 65536)
            if type(request) is not dict or set(request) != {"symbol", "definition"}:
                raise ValueError("Invalid tool save request")
        except (ValueError, KeyError, TypeError):
            errors.fail("TOOL_DEFINITION", "Tool definition rejected", "TOOL", cs=context)
        return save(errors, state, registry, request["symbol"], request["definition"], context)
    return handle
