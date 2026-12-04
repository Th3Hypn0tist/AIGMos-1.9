# deps: ["HC.CS"]
# libs: ["ERROR", "TEST_RUNNER"]
# target: CP
"""Native test command. Initial selected group: cs. UNLOCKED."""

from system.cs.outcome import success
from system.lib.test_runner import run_tests


def register(registry, errors, groups, emit):
    def handle(arguments, context):
        cases = groups.get(arguments)
        if not cases:
            errors.fail("TEST_GROUP", "Test group unavailable",
                        "TEST", cs=context)
        count, failed = run_tests(cases, emit)
        if failed:
            errors.fail("TEST_FAILED", "Native test group failed",
                        "TEST", cs=context)
        return success()

    def redact(arguments):
        return arguments if arguments in groups else "[REDACTED]"

    registry.register("test", handle, redact=redact)
