# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: MP
"""Exact selected Expose identity; no direct transport control."""
from system.hc.cs.parser import parse_arguments
from system.hc.cs.outcome import success


def bind_action(errors, action):
    def handle(raw, context):
        try:
            name, = parse_arguments(raw, exact=1)
        except ValueError:
            errors.fail("CS_ARGUMENT", "Expected Expose identity", "EXPOSE")
        action(name)
        return success()
    return handle


def bind(errors, expose):
    return bind_action(errors, expose.start_service)
