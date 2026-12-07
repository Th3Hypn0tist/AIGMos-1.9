# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: MP
"""Read the actual Expose owner inventory."""
from system.hc.cs.outcome import success


def bind(errors, expose):
    def handle(raw, context):
        if raw.strip():
            errors.fail("CS_ARGUMENT", "Expose status takes no arguments", "EXPOSE")
        return success(expose.report())
    return handle
