# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: CP
"""Snapshot local occupied ports on each explicit menu action."""
import json
from system.hc.cs.outcome import success


def bind(errors, execute, read_ports):
    def handle(raw, context):
        if raw.strip():
            errors.fail("CS_ARGUMENT", "Port inventory takes no arguments", "SETUP", cs=context)
        lines = read_ports()
        execute("set $onboarding:expose_port_report " +
                json.dumps([lines], ensure_ascii=True)).require_success()
        execute("dialog #SETUPS:menupanel:expose:dialog:ports.json").require_success()
        return success()
    return handle
