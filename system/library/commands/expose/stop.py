# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: MP
"""Stop a selected Expose service."""
from system.library.commands.expose.start import bind_action


def bind(errors, expose, read=None):
    return bind_action(errors, expose.stop_service, read)
