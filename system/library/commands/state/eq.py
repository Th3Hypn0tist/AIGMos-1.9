# deps: ["HC.CS"]
# libs: []
# target: MP
"""Selected state.eq command. Trusted binding; UNLOCKED."""
import json
from system.hc.cs.outcome import success


def bind(state, fail):
    def handle(raw, context):
        parts = raw.split(None, 1)
        if len(parts) != 2:
            fail()
        try:
            expected = json.loads(parts[1])
        except ValueError:
            fail()
        present, actual = state.get_entry(parts[0])
        return success(present and type(actual) is type(expected)
                       and actual == expected)
    return handle
