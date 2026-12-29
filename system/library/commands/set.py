# deps: ["HC.CS"]
# libs: []
# target: MP
"""Selected set command. Trusted binding; UNLOCKED."""
import json
from system.hc.cs.parser import is_symbol_reference
from system.hc.cs.outcome import success
from system.library.commands.get import read_value, array_index, indexed_array


def bind(errors, state, fail, publish=None):
    if publish is None:
        publish = lambda address, value, context: state.set(address, value)
    def handle(raw, context):
        parts = raw.split(None, 1)
        if len(parts) != 2:
            fail()
        address, raw_value = parts
        if raw_value.split(None, 1)[0] == "--index":
            selected = raw_value.split(None, 2)
            if len(selected) != 3:
                fail()
            index = array_index(errors, address, selected[1])
            try:
                replacement = json.loads(selected[2])
            except ValueError:
                fail()
            current = indexed_array(errors, state, address, index)
            publish(address, current[:index] + [replacement] + current[index + 1:], context)
            return success()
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
                value = read_value(errors, state, text)
            else:
                value = text
        else:
            try:
                value = json.loads(raw_value)
            except ValueError:
                fail()
        publish(address, value, context)
        return success()
    return handle
