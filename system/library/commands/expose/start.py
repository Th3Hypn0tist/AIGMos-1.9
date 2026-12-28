# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: MP
"""Exact selected Expose identity; no direct transport control."""
from system.hc.cs.parser import parse_arguments, is_symbol_reference
from system.hc.cs.outcome import success


def selected_identity(errors, operand, read):
    # Explicit symbolic input uses the existing restricted CS getter. The
    # value is only an identity; never a command, argument list or mode.
    if operand.startswith(("#", "$")):
        if not callable(read) or not is_symbol_reference(operand, "$#"):
            errors.fail("CS_ARGUMENT", "Unselected Expose identity input", "EXPOSE")
        outcome = read("get " + operand).require_success()
        if not outcome.payload_present or type(outcome.value) is not str:
            errors.fail("CS_ARGUMENT", "Expected Expose identity value", "EXPOSE")
        operand = outcome.value
        if not operand.startswith(">"):
            errors.fail("CS_ARGUMENT", "Expected exact Expose identity", "EXPOSE")
    return operand


def bind_action(errors, action, read=None):
    def handle(raw, context):
        try:
            name, = parse_arguments(raw, exact=1)
        except ValueError:
            errors.fail("CS_ARGUMENT", "Expected Expose identity", "EXPOSE")
        action(selected_identity(errors, name, read))
        return success()
    return handle


def bind(errors, expose, read=None):
    def handle(raw, context):
        try:
            args = parse_arguments(raw, min_args=1, max_args=2)
        except ValueError:
            errors.fail("CS_ARGUMENT", "Expected Expose identity and optional local/lan/public mode", "EXPOSE")
        mode = args[1] if len(args) == 2 else "local"
        if mode != "local" and args[0].startswith(("#", "$")):
            errors.fail("EXPOSE_SHARE", "Sharing requires an explicit local operator identity", "EXPOSE")
        name = selected_identity(errors, args[0], read)
        if mode == "local":
            expose.start_service(name)
            return success()
        shared = getattr(expose, "start_shared_service", None)
        if mode not in ("lan", "public") or not callable(shared):
            errors.fail("EXPOSE_SHARE", "Sharing unavailable for selected Expose authority", "EXPOSE")
        return success({"visibility": mode, "password": shared(name, mode), "expires_seconds": 600})
    return handle
