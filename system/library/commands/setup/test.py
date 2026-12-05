# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: CP
"""Explicit local pre-BOOT test report action, not a normal runtime command."""
import json
from system.hc.cs.outcome import success


def bind(errors, execute, run_tests):
    if not callable(run_tests):
        raise ValueError("Selected test runner required")

    def handle(raw, context):
        if raw.strip():
            errors.fail("CS_ARGUMENT", "Setup test takes no arguments", "SETUP", cs=context)
        passed, lines = run_tests()
        if (type(passed) is not bool or type(lines) is not list
                or len(lines) > 4096 or not all(type(line) is str and
                    len(line) <= 65536 and
                    not any(ord(c) < 32 or ord(c) == 127 for c in line)
                    for line in lines)):
            errors.fail("SETUP_TEST", "Invalid native test report", "SETUP", cs=context)
        report = ["PASS" if passed else "FAIL / UNAVAILABLE", *lines]
        execute("set $onboarding:test_report " +
                json.dumps([report], ensure_ascii=True)).require_success()
        # The report was collected successfully; its boolean is the suite
        # result. A failed suite is shown, never treated as a passed suite.
        return success(passed)
    return handle
