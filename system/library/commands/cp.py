# deps: ["HC.CS"]
# libs: []
# target: MP
"""Canonical copy of a JSON STATE value between explicitly authorized symbols."""
from system.hc.cs.parser import parse_arguments
from system.hc.cs.outcome import success


def bind(errors, state, fail):
    def handle(raw, context):
        try:
            source, target = parse_arguments(raw, exact=2)
        except ValueError:
            fail()
        present, value = state.get_entry(source)
        if not present:
            errors.fail("STATE_MISSING", "State entry does not exist", "CS.BASIC")
        state.set(target, value)
        return success()
    return handle
