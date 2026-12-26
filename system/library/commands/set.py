# deps: ["HC.CS"]
# libs: []
# target: MP
"""Selected set command. Trusted binding; UNLOCKED."""
import json
from system.hc.cs.parser import is_symbol_reference
from system.hc.cs.outcome import success


def bind(errors, state, fail, publish=None):
    if publish is None:
        publish = lambda address, value, context: state.set(address, value)
    def handle(raw, context):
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
        publish(address, value, context)
        return success()
    return handle
