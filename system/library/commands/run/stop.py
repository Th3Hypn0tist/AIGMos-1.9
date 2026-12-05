# deps: ["HC.CS"]
# libs: []
# target: MP
"""Selected run.stop command. Trusted binding; UNLOCKED."""
from system.hc.cs.outcome import success


def bind(ter, one):
    def handle(raw, context):
        ter.stop(one(raw))
        return success()
    return handle
