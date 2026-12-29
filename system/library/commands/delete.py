# deps: ["HC.CS"]
# libs: []
# target: MP
"""Selected delete command. Trusted binding; UNLOCKED."""
from system.hc.cs.outcome import success


def bind(state, one, before_delete=None):
    def handle(raw, context):
        address = one(raw)
        if before_delete is not None:
            before_delete(address, context)
        state.delete(address)
        return success()
    return handle
