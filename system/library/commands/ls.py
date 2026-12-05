# deps: ["HC.CS"]
# libs: []
# target: MP
"""Selected ls command. Trusted binding; UNLOCKED."""
from system.hc.cs.outcome import success


def bind(errors, state, expose, one):
    def handle(raw, context):
        address = one(raw)
        if address == ">":
            if expose is None:
                errors.fail("CS_UNAVAILABLE", "Expose unavailable", "CS.BASIC")
            return success(list(expose.inventory()))
        return success(state.list_entries(address))
    return handle
