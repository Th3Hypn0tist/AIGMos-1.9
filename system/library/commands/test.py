# deps: ["HC.CS"]
# libs: ["ERROR", "TEST_RUNNER"]
# target: CP
"""Native test command. Selected groups and all. UNLOCKED."""

from system.hc.cs.outcome import success
from system.lib.test_runner import run_tests


def register(registry, errors, groups, emit, aliases=None):
    # Aliases are selected subsets of existing suites, not additional
    # entries in the all-suite execution list.
    groups = {name: tuple(cases) for name, cases in groups.items()}
    aliases = {} if aliases is None else {
        name: tuple(cases) for name, cases in aliases.items()}
    all_cases = tuple(case for name in sorted(groups) for case in groups[name])
    for name, cases in aliases.items():
        if (name == "all" or name in groups or not cases
                or any(case not in all_cases for case in cases)):
            raise ValueError("Invalid test group alias")
    def handle(arguments, context):
        if arguments == "all":
            cases = all_cases
        else:
            cases = groups.get(arguments, aliases.get(arguments))
        if not cases:
            errors.fail("TEST_GROUP", "Test group unavailable",
                        "TEST", cs=context)
        count, failed = run_tests(cases, emit)
        if failed:
            errors.fail("TEST_FAILED", "Native test group failed",
                        "TEST", cs=context)
        return success()

    def redact(arguments):
        return arguments if arguments in groups or arguments in aliases or arguments == "all" else "[REDACTED]"

    registry.register_source("/system/library/commands/test.py", handle, redact=redact)
