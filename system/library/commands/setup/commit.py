# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: CP
"""Selected pre-BOOT explicit configuration publication command."""
from system.hc.cs.outcome import success


def bind(errors, execute, publish):
    def handle(raw, context):
        if raw.strip():
            errors.fail("CS_ARGUMENT", "Setup commit takes no arguments", "SETUP", cs=context)
        event = execute("get $onboarding:event").require_success().value
        runner = execute("get $onboarding:runner").require_success().value
        choice = execute("dialog #SETUPS:menupanel:onboarding:dialog:commit.json").require_success().value
        if choice is None or choice == 0:
            return success(False)
        if type(choice) is not int or choice != 1:
            errors.fail("SETUP_VALUE", "Invalid confirmation", "SETUP", cs=context)
        try:
            publish(event, runner)
        except (OSError, ValueError):
            errors.fail("SETUP_CONFIG", "Configuration publication failed", "SETUP", cs=context)
        return success(True)
    return handle
