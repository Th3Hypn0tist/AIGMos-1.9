# deps: ["HC.CS"]
# libs: ["ERROR", "STRUCTURED", "TOOL_DEFINITIONS"]
# target: CP
"""Validate and save an inert Tool V1 definition, never grant or invoke."""
from system.hc.cs.outcome import success
from system.lib.structured import decode
from system.lib.tools import Tools, _segment


def allowed_handler(registry, name):
    return (type(name) is str and all(_segment(part) for part in name.split("."))
            and registry.effect(name) in ("read", "compute", "result"))


def handler_inventory(registry):
    """Selected effect-class inventory; descriptors still need owner validation."""
    return [name for name in registry.names() if allowed_handler(registry, name)]


def save(errors, state, registry, ref, row, context):
    """Selected Tool owner, shared by every ordinary definition write."""
    try:
        if (type(ref) is not str or not ref.startswith("#T:") or
                ref[3:].split(":")[0].casefold() == "system"):
            raise ValueError("System tools are read only")
        selected = Tools({ref: row}).resolve(ref)
        if not allowed_handler(registry, selected["handler"]["ref"]):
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
