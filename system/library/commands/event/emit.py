# deps: ["HC.CS"]
# libs: []
# target: MP
"""Selected event.emit command. Trusted binding; UNLOCKED."""
from system.hc.cs.outcome import success


def bind(ter, one):
    def handle(raw, context):
        ter.emit(one(raw))
        return success()
    return handle
