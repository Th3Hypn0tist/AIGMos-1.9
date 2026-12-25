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
    def handle(raw, context):
        try:
            args = parse_arguments(raw, min_args=1, max_args=2)
        except ValueError:
            errors.fail("CS_ARGUMENT", "Expected Expose identity and optional local/lan/public mode", "EXPOSE")
        name = args[0]
        mode = args[1] if len(args) == 2 else "local"
        if mode == "local":
            expose.start_service(name)
            return success()
        shared = getattr(expose, "start_shared_service", None)
        if mode not in ("lan", "public") or not callable(shared):
            errors.fail("EXPOSE_SHARE", "Sharing unavailable for selected Expose authority", "EXPOSE")
        return success({"visibility": mode, "password": shared(name, mode), "expires_seconds": 600})
    return handle
