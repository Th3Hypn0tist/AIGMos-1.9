# deps: ["HC.CS"]
# libs: ["ERROR", "PANEL_LIB"]
# target: CP
"""Selected dialog command. Only a trusted synchronous host may bind it."""
from system.hc.cs.parser import parse_arguments
from system.hc.cs.outcome import success
from system.lib.panel.dialog import DialogSession


def bind(errors, active_session):
    if not callable(active_session):
        raise ValueError("Dialog host provider required")

    def handle(raw, context):
        try:
            address, = parse_arguments(raw, exact=1)
        except ValueError:
            errors.fail("CS_ARGUMENT", "Invalid dialog arguments", "DIALOG", cs=context)
        session = active_session()
        if not isinstance(session, DialogSession):
            errors.fail("DIALOG_HOST", "No active synchronous dialog host", "DIALOG", cs=context)
        try:
            return success(session.run(address))
        except ValueError:
            errors.fail("DIALOG_INVALID", "Invalid or changed dialog", "DIALOG", cs=context)
    return handle
