# deps: ["HC.CS"]
# libs: ["ERROR", "ONBOARD_CONFIG"]
# target: CP
"""Stage an ordered subset of build-selected Expose binding identities."""
import json
from system.hc.cs.outcome import success
from system.lib.onboarding import valid_draft


def bind(errors, execute, available):
    available = list(available)
    if not valid_draft("expose_order", available):
        raise ValueError("Invalid selected Expose catalog")

    def handle(raw, context):
        if raw.strip():
            errors.fail("CS_ARGUMENT", "Expose order takes no arguments", "SETUP", cs=context)
        before = execute("get $onboarding:expose_order").require_success().value
        if not valid_draft("expose_order", before) or any(name not in available for name in before):
            errors.fail("SETUP_VALUE", "Unselected Expose binding", "SETUP", cs=context)
        order = []
        while True:
            remaining = [name for name in available if name not in order]
            options = ["Save: " + (" -> ".join(order) if order else
                                   "no bindings" if available else "no build-selected transports"),
                       "Keep current / Back"] + remaining
            execute("set $onboarding:expose_order_options " +
                    json.dumps(options)).require_success()
            choice = execute("dialog #SETUPS:menupanel:expose:dialog:order.json").require_success().value
            if choice is None or choice == 1:
                return success(before)
            if choice == 0:
                if execute("get $onboarding:expose_order").require_success().value != before:
                    errors.fail("SETUP_VALUE", "Expose draft changed", "SETUP", cs=context)
                execute("set $onboarding:expose_order " +
                        json.dumps(order)).require_success()
                return success(order)
            order.append(remaining[choice-2])
    return handle
