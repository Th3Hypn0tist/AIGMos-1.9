# deps: ["HC.CS"]
# libs: ["ERROR", "SYMBOL_SYNTAX"]
# target: MP
"""Transitional trusted composition of selected concrete basic commands.

This file is not an executable command. Only explicitly imported and
registered source files enter the exact CS registry. No source scanning,
callback loading or permission from path existence.
"""
from system.hc.cs.parser import parse_arguments
from system.lib.contracts.symbol_syntax import reference_owner
from system.library.commands.get import bind as bind_get
from system.library.commands.set import bind as bind_set
from system.library.commands.add import bind as bind_add
from system.library.commands.delete import bind as bind_delete
from system.library.commands.ls import bind as bind_ls
from system.library.commands.cat import bind as bind_cat
from system.library.commands.state.eq import bind as bind_state_eq
from system.library.commands.cp import bind as bind_cp
from system.library.commands.dispatch import bind as bind_dispatch
from system.library.commands.run import bind as bind_run
from system.library.commands.run.start import bind as bind_run_start
from system.library.commands.run.stop import bind as bind_run_stop
from system.library.commands.run.flush import bind as bind_run_flush
from system.library.commands.run.validate import bind as bind_run_validate
from system.library.commands.event.emit import bind as bind_event_emit


def register(registry, errors, state, ter, expose, expressions=None, *, validators=None, writers=None, scoped_publish=None, before_delete=None, routine_operations=None):
    validation = dict(validators or {})
    owners = dict(writers or {})

    def publish(address, value, context):
        if scoped_publish is not None and scoped_publish(address, value):
            return
        head = reference_owner(address)
        validator = validation.get(head)
        if validator is not None:
            value = validator(address, value, context)
        owner = owners.get(head)
        if owner is not None:
            owner(address, value, context).require_success()
        else:
            state.set(address, value)

    def fail():
        errors.fail("CS_ARGUMENT", "Invalid command arguments", "CS.BASIC")

    def one(raw):
        try:
            parts = parse_arguments(raw, exact=1)
        except ValueError:
            fail()
        if not parts[0]:
            fail()
        return parts[0]

    registry.register_source("/system/library/commands/get.py",
                             bind_get(errors, state, expressions), effect="read")
    registry.register_source("/system/library/commands/set.py",
                             bind_set(errors, state, fail, publish), effect="write")
    registry.register_source("/system/library/commands/add.py",
                             bind_add(errors, state, fail, publish), effect="write")
    registry.register_source("/system/library/commands/delete.py",
                             bind_delete(errors, state, publish, before_delete), effect="write")
    registry.register_source("/system/library/commands/ls.py",
                             bind_ls(errors, state, expose, ter, routine_operations), effect="read")
    registry.register_source("/system/library/commands/cat.py",
                             bind_cat(errors, state, expressions, ter), effect="read")
    registry.register_source("/system/library/commands/cp.py",
                             bind_cp(errors, state, fail, publish, expressions), effect="write")
    registry.register_source("/system/library/commands/state/eq.py",
                             bind_state_eq(state, fail), effect="compute")
    if ter is not None:
        registry.register_source("/system/library/commands/dispatch.py",
                                 bind_dispatch(errors, state, ter), effect="control")
        registry.register_source("/system/library/commands/run/__init__.py",
                                 bind_run(errors, state, ter), effect="control")
        registry.register_source("/system/library/commands/run/start.py",
                                 bind_run_start(ter, one), effect="control")
        registry.register_source("/system/library/commands/run/stop.py",
                                 bind_run_stop(ter, one), effect="control")
        registry.register_source("/system/library/commands/run/flush.py",
                                 bind_run_flush(ter, one), effect="control")
        registry.register_source("/system/library/commands/run/validate.py",
                                 bind_run_validate(errors, state, ter, one), effect="compute")
        registry.register_source("/system/library/commands/event/emit.py",
                                 bind_event_emit(ter, one), effect="control")
    return ("get", "ls", "state.eq")
