# deps: ["HC.CS"]
# libs: []
# target: MP
"""Select one admitted CS line from ordinary symbolic data."""
from system.hc.cs.outcome import success
from system.hc.cs.parser import parse_arguments


def bind(errors, state, ter):
    def handle(raw, context):
        def fail():
            errors.fail("CS_ARGUMENT", "Invalid symbolic dispatch selection", "CS.BASIC")
        try:
            selection, actions = parse_arguments(raw, exact=2)
        except ValueError:
            fail()
        if not selection.startswith("$") or not actions.startswith("#"):
            fail()
        present, key = state.get_entry(selection)
        found, mapping = state.get_entry(actions)
        if (not present or not found or type(key) is not str or type(mapping) is not dict
                or any(type(value) is not str or not value.strip() or value.lstrip().startswith(("$", "#", "&"))
                       or any(c in value for c in ("\r", "\n", "\x00"))
                       for value in mapping.values())):
            fail()
        if key in mapping:
            return ter.run_once(mapping[key], state.get_entry)
        return success()
    return handle
