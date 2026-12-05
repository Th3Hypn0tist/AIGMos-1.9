# deps: ["HC.CS"]
# libs: []
# target: MP
"""Selected run.flush command. Trusted binding; UNLOCKED."""
from system.hc.cs.outcome import success


def bind(ter, one):
    def handle(raw, context):
        ter.stop(one(raw), flush=True)
        return success()
    return handle
