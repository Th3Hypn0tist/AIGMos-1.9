# deps: ["HC.CS"]
# libs: []
# target: MP
"""Selected get command. Trusted binding; UNLOCKED."""
from system.hc.cs.outcome import success


def bind(errors, state, one, expressions):
    def handle(raw, context):
        address = one(raw)
        if address.startswith("?") and expressions is not None:
            return success(expressions.evaluate(address))
        present, value = state.get_entry(address)
        if not present:
            errors.fail("STATE_MISSING", "State entry does not exist", "CS.BASIC")
        return success(value)
    return handle
