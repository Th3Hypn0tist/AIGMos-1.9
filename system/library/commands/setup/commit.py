# deps: ["HC.CS"]
# libs: ["ERROR", "ONBOARD_CONFIG"]
# target: CP
"""Validate, preview and explicitly publish the complete selected config."""
import json
from system.hc.cs.outcome import success
from system.lib.onboarding import DRAFT_DEFAULTS, library_bindings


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
        library = execute("dialog #SETUPS:menupanel:onboarding:dialog:system_library.json").require_success().value
        if library is None:
            return success(False)
        if type(library) is not int or library not in (0, 1):
            errors.fail("SETUP_VALUE", "Invalid System Library selection", "SETUP", cs=context)
        candidate["system_library_import"] = library == 1
        if library == 1:
            candidate["config.json"]["state"]["bindings"].update(library_bindings())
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
