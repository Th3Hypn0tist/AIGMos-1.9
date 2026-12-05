# deps: ["HC.CS"]
# libs: ["ERROR", "TEST_RUNNER"]
# target: CP
"""Native test command. Selected groups and all. UNLOCKED."""

from system.hc.cs.outcome import success
from system.lib.test_runner import run_tests


def register(registry, errors, groups, emit):
    def handle(arguments, context):
        if arguments == "all":
            cases = tuple(case for name in sorted(groups) for case in groups[name])
        else:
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
        return arguments if arguments in groups or arguments == "all" else "[REDACTED]"

    registry.register_source("/system/library/commands/test.py", handle, redact=redact)
