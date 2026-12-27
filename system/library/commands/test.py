# deps: ["HC.CS"]
# libs: ["ERROR", "TEST_RUNNER"]
# target: CP
"""Native test command. Selected groups and all. UNLOCKED."""

from system.hc.cs.outcome import success
from system.lib.test_runner import run_tests


def register(registry, errors, groups, emit=None, aliases=None, *, progress=None):
    """Explicit test groups: iterable cases or trusted zero-argument loaders.

    Each alias declares (parent_group, source), and is validated as a
    subset before use. No module name is derived from command input.
    """
    def source(value):
        return value if callable(value) else tuple(value)

    def materialize(value):
        return tuple(value()) if callable(value) else value

    groups = {name: source(cases) for name, cases in groups.items()}
    aliases = {} if aliases is None else dict(aliases)
    for name, spec in tuple(aliases.items()):
        if (name == "all" or name in groups or type(spec) is not tuple
                or len(spec) != 2 or spec[0] not in groups):
            raise ValueError("Invalid test group alias")
        aliases[name] = (spec[0], source(spec[1]))
    if "all" in groups:
        raise ValueError("Reserved test group")
    loaded = {}

    def group_cases(name):
        if name not in loaded:
            loaded[name] = materialize(groups[name])
        return loaded[name]

    def alias_cases(name):
        if name not in loaded:
            parent, loader = aliases[name]
            cases = materialize(loader)
            if not cases or any(case not in group_cases(parent) for case in cases):
                raise ValueError("Invalid test group alias")
            loaded[name] = cases
        return loaded[name]

    for name, (parent, loader) in aliases.items():
        if not callable(groups[parent]) and not callable(loader):
            alias_cases(name)

    def handle(arguments, context):
        # The report remains the ordinary CS result. An explicitly selected
        # local presentation sink may additionally render it as it is produced.
        report = []

        def publish(line):
            clean = "".join(c if c.isprintable() else " " for c in line)[:8192]
            if emit is None:
                report.append(clean)
            else:
                emit(line)
            if progress is not None:
                try:
                    progress(clean)
                except Exception:
                    # Presentation failure must not change native fixture results.
                    pass

        if arguments == "all" or arguments in groups or arguments in aliases:
            publish("TEST | START | " + arguments)
        if arguments == "all":
            cases = tuple(case for name in sorted(groups) for case in group_cases(name))
            for name in aliases:
                alias_cases(name)
        elif arguments in groups:
            cases = group_cases(arguments)
        elif arguments in aliases:
            cases = alias_cases(arguments)
        else:
            cases = ()
        if not cases:
            errors.fail("TEST_GROUP", "Test group unavailable",
                        "TEST", cs=context)
        count, failed = run_tests(cases, publish)
        report_text = "\n".join(report) if emit is None else ""
        if failed:
            errors.fail("TEST_FAILED", report_text or "Native test group failed",
                        "TEST", cs=context)
        return success(report_text) if emit is None else success()

    def redact(arguments):
        return arguments if arguments in groups or arguments in aliases or arguments == "all" else "[REDACTED]"

    registry.register_source("/system/library/commands/test.py", handle, redact=redact, effect="control")
