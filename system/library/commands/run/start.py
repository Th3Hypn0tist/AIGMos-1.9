# deps: ["HC.CS"]
# libs: []
# target: MP
"""Selected run.start command. Trusted binding; UNLOCKED."""
from system.hc.cs.outcome import success


def bind(ter, one):
    def handle(raw, context):
        ter.start(one(raw))
        return success()
    return handle
