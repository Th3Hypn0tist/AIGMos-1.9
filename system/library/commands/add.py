# deps: ["HC.CS"]
# libs: []
# target: MP
"""Literal append via the existing selected STATE facade; UNLOCKED."""
import json
from system.hc.cs.parser import parse_arguments, is_symbol_reference
from system.hc.cs.outcome import success


def append_value(root, present, current, value):
    """Pure append transform shared by the append command family.

    & uses an array. $/# use a numeric-key object, preserving gaps.
    Never mutate the caller's value or reinterpret an explicit null as
    an absent entry. The owning STATE adapter publishes the result.
    """
    if root == "&":
        if not present:
            return [value]
        if type(current) is not list:
            raise ValueError("Ordered list required")
        return current + [value]
    if root not in ("$", "#"):
        raise ValueError("Invalid append root")
    if not present:
        return {"0": value}
    if type(current) is not dict:
        raise ValueError("Numeric-key object required")
    maximum = -1
    for key in current:
        if (type(key) is not str or not key
                or any(c not in "0123456789" for c in key)):
            raise ValueError("Invalid numeric key")
        maximum = max(maximum, int(key))
    result = dict(current)
    result[str(maximum + 1)] = value
    return result


def bind(errors, state, fail, publish=None):
    if publish is None:
        publish = lambda address, value, context: state.set(address, value)
    def handle(raw, context):
        parts = raw.split(None, 2)
        if len(parts) == 3 and parts[1] == "--json":
            if not is_symbol_reference(parts[0], "&"):
                fail()
            address = parts[0]
            try:
                value = json.loads(parts[2])
            except ValueError:
                fail()
        else:
            try:
                address, value = parse_arguments(raw, exact=2)
            except ValueError:
                fail()
        if not is_symbol_reference(address, "$#&"):
            fail()
        # The existing guarded STATE performs read and write authorization
        # independently; no adapter handle or raw state bypass.
        present, current = state.get_entry(address)
        try:
            updated = append_value(address[0], present, current, value)
        except (ValueError, OverflowError):
            errors.fail("STATE_APPEND", "Append target rejected", "CS.ADD")
        publish(address, updated, context)
        return success()
    return handle
