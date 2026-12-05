# deps: ["HC.CS"]
# libs: []
# target: MP
"""Selected delete command. Trusted binding; UNLOCKED."""
from system.hc.cs.outcome import success


def bind(state, one):
    def handle(raw, context):
        state.delete(one(raw))
        return success()
    return handle
