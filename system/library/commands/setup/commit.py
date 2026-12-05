# deps: ["HC.CS"]
# libs: ["ERROR", "ONBOARD_CONFIG"]
# target: CP
"""Validate, preview and explicitly publish the complete selected config."""
import json
from system.hc.cs.outcome import success
from system.lib.onboarding import DRAFT_DEFAULTS


def bind(errors, execute, prepare, publish):
    def draft():
        return {field: execute("get $onboarding:" + field).require_success().value
                for field in DRAFT_DEFAULTS}

    def handle(raw, context):
        if raw.strip():
            errors.fail("CS_ARGUMENT", "Setup commit takes no arguments", "SETUP", cs=context)
        before = draft()
        try:
            candidate = prepare(before)
        except (OSError, ValueError):
            errors.fail("SETUP_CONFIG", "Invalid selected configuration", "SETUP", cs=context)
        lines = json.dumps(candidate, indent=2, ensure_ascii=True,
                           allow_nan=False).splitlines()
        execute("set $onboarding:preview " +
                json.dumps([lines, lines])).require_success()
        choice = execute("dialog #SETUPS:menupanel:onboarding:dialog:commit.json").require_success().value
        if choice is None or choice == 0:
            return success(False)
        if type(choice) is not int or choice != 1 or draft() != before:
            errors.fail("SETUP_VALUE", "Invalid or changed confirmation", "SETUP", cs=context)
        try:
            publish(candidate)
        except (OSError, ValueError):
            errors.fail("SETUP_CONFIG", "Configuration publication failed", "SETUP", cs=context)
        return success(True)
    return handle
