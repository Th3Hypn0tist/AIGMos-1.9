# deps: ["HC.CS"]
# libs: []
# target: MP
"""Selected read-only routine draft validation. Trusted binding; UNLOCKED."""
from system.hc.cs.outcome import success


def bind(errors, state, ter, one):
    def handle(raw, context):
        address = one(raw)
        present, commands = state.get_entry(address)
        if not present:
            errors.fail("STATE_MISSING", "State entry does not exist", "CS.BASIC")
        return success(ter.validate_routine(commands))
    return handle
