# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: MP
"""Selected basic commands, trusted composition receives private callbacks.

UNLOCKED grammar candidate. No adapter handles, raw config, path access,
authorization grants or command evaluation from JSON values.
"""
import json
from system.hc.cs.outcome import success
from system.hc.cs.parser import parse_arguments, is_symbol_reference


def register(registry, errors, state, ter, expose, expressions=None):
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

    def get(raw, context):
        address = one(raw)
        if address.startswith("?") and expressions is not None:
            return success(expressions.evaluate(address))
        present, value = state.get_entry(address)
        if not present:
            errors.fail("STATE_MISSING", "State entry does not exist", "CS.BASIC")
        return success(value)

    def set_value(raw, context):
        parts = raw.split(None, 1)
        if len(parts) != 2:
            fail()
        address, raw_value = parts
        if raw_value == "=" or raw_value.startswith("= "):
            if not is_symbol_reference(address, "$#"):
                fail()
            text = raw_value[1:].strip()
            # Preserve the legacy literal assignment convention; typed
            # JSON remains the explicit set command's existing grammar.
            if len(text) >= 2 and text[0] in ('"', "'") and text[-1] == text[0]:
                value = text[1:-1]
            elif is_symbol_reference(text):
                if not is_symbol_reference(text, "$#"):
                    fail()
                present, value = state.get_entry(text)
                if not present or value is None:
                    errors.fail("STATE_MISSING", "Assignment source unavailable", "CS.BASIC")
            else:
                value = text
        else:
            try:
                value = json.loads(raw_value)
            except ValueError:
                fail()
        state.set(address, value)
        return success()

    def delete(raw, context):
        state.delete(one(raw))
        return success()

    def ls(raw, context):
        address = one(raw)
        if address == ">":
            if expose is None:
                errors.fail("CS_UNAVAILABLE", "Expose unavailable", "CS.BASIC")
            return success(list(expose.inventory()))
        return success(state.list_entries(address))

    def start(raw, context):
        ter.start(one(raw))
        return success()

    def stop(raw, context):
        ter.stop(one(raw))
        return success()

    def flush(raw, context):
        ter.stop(one(raw), flush=True)
        return success()

    def emit(raw, context):
        ter.emit(one(raw))
        return success()

    def compare(raw, context):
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

    # ls may invoke a transport endpoint callback; it is not classified
    # as a restricted read until that callback contract is verified.
    for name, handler, effect in (("get", get, "read"), ("set", set_value, "write"),
                                 ("delete", delete, "write"), ("ls", ls, "unclassified"),
                                 ("state.eq", compare, "compute")):
        registry.register(name, handler, effect=effect)
    if ter is not None:
        for name, handler in (("run.start", start), ("run.stop", stop),
                              ("run.flush", flush), ("event.emit", emit)):
            registry.register(name, handler, effect="control")
    return ("get", "ls", "state.eq")
