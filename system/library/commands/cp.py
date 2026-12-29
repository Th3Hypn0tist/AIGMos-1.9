# deps: ["HC.CS"]
# libs: []
# target: MP
"""Copy a typed selected symbol result through the existing publication owner."""
from system.hc.cs.parser import parse_arguments
from system.hc.cs.outcome import success
from system.library.commands.get import read_value


def bind(errors, state, fail, publish=None, expressions=None):
    if publish is None:
        publish = lambda address, value, context: state.set(address, value)
    def handle(raw, context):
        try:
            source, target = parse_arguments(raw, exact=2)
        except ValueError:
            fail()
        value = read_value(errors, state, source, expressions)
        publish(target, value, context)
        return success()
    return handle

