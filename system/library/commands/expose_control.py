# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: MP
"""Selected local Expose CS composition (raw local or AC-guarded facade)."""
from system.library.commands.expose.start import bind as start
from system.library.commands.expose.stop import bind as stop
from system.library.commands.expose.status import bind as status


def register(registry, errors, expose, read=None):
    if expose is None:
        return
    for name, factory, effect in (("start", start, "control"),
                                  ("stop", stop, "control"),
                                  ("status", status, "read")):
        registry.register_source("/system/library/commands/expose/" + name + ".py",
                                 (factory(errors, expose) if name == "status"
                                  else factory(errors, expose, read)), effect=effect)
