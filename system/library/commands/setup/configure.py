# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: CP
"""Selected pre-BOOT configuration draft command."""
from system.hc.cs.parser import parse_arguments
from system.hc.cs.outcome import success

ROOT = "#SETUPS:menupanel:onboarding:dialog:"


def bind(errors, execute):
    def handle(raw, context):
        try:
            field, = parse_arguments(raw, exact=1)
            if field not in ("event", "runner"):
                raise ValueError("Unknown draft field")
        except ValueError:
            errors.fail("CS_ARGUMENT", "Invalid setup field", "SETUP", cs=context)
        result = execute("dialog " + ROOT + field + ".json").require_success().value
        if result is None:
            return success(None)
        if type(result) is not int or not 1 <= result <= 9999:
            errors.fail("SETUP_VALUE", "Invalid queue capacity", "SETUP", cs=context)
        execute("set $onboarding:" + field + " " + str(result)).require_success()
        return success(result)
    return handle
