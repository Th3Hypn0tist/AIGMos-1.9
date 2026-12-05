# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: CP
"""Activate the selected Expose View instance through the host binding."""
from system.hc.cs.outcome import success


def bind(errors, open_menu):
    def handle(raw, context):
        if raw.strip():
            errors.fail("CS_ARGUMENT", "Expose menu takes no arguments", "SETUP", cs=context)
        open_menu()
        return success()
    return handle
