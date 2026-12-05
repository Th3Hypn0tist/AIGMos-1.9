# deps: ["HC.CS"]
# libs: ["ERROR", "ONBOARD_CONFIG"]
# target: CP
"""Selected pre-BOOT configuration draft command."""
import json
from system.hc.cs.parser import parse_arguments
from system.hc.cs.outcome import success
from system.lib.onboarding import DRAFT_DEFAULTS, valid_draft

ROOT = "#SETUPS:menupanel:onboarding:dialog:"


def bind(errors, execute):
    def handle(raw, context):
        try:
            field, = parse_arguments(raw, exact=1)
            if field not in DRAFT_DEFAULTS:
                raise ValueError("Unknown draft field")
        except ValueError:
            errors.fail("CS_ARGUMENT", "Invalid setup field", "SETUP", cs=context)
        result = execute("dialog " + ROOT + field + ".json").require_success().value
        if result is None:
            return success(None)
        if not valid_draft(field, result):
            errors.fail("SETUP_VALUE", "Invalid configuration value", "SETUP", cs=context)
        execute("set $onboarding:" + field + " " +
                json.dumps(result, ensure_ascii=True)).require_success()
        return success(result)
    return handle
