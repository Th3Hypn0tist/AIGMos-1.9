# deps: ["HC.CS", "TEST"]
# libs: ["ERROR", "LOGGING", "SYMBOL_SYNTAX"]
# target: CP
"""Native CS regression cases, executed only on the target by test cs."""

from system.hc.cs.command_registry import CommandRegistry, command_name_from_source
from system.hc.cs.dispatcher import Dispatcher
from system.hc.cs.outcome import success
from system.hc.cs.parser import parse_line, parse_arguments, parse_assignment
from system.lib.contracts.errors import ErrorSystem
from system.lib.contracts.logging import LogSystem


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def fixture(mode="off"):
    logging = LogSystem(mode=mode)
    errors = ErrorSystem(failed_cs_sink=logging.record_failure)
    registry = CommandRegistry()
    registry.register("sample", lambda args, ctx: success(args))
    registry.register("none", lambda args, ctx: success())
    registry.register("null", lambda args, ctx: success(None))
    registry.register("zero", lambda args, ctx: success(0))
    registry.register("false", lambda args, ctx: success(False))
    registry.register("empty", lambda args, ctx: success([]))

    def fail(args, ctx):
        errors.fail("CS_TEST", "Expected failure", "TEST", cs=ctx)

    registry.register("fail", fail)
    registry.seal()
    return Dispatcher(registry, errors, logging), errors, logging


def test_parser():
    check(parse_line("  sample hello world  ") == ("sample", "hello world"),
          "Command head or arguments changed")


def test_payloads():
    cs, errors, logging = fixture()
    for line, expected in (("sample ERROR", "ERROR"), ("sample OK", "OK"),
                           ("sample", ""), ("null", None), ("zero", 0),
                           ("false", False), ("empty", [])):
        result = cs.execute(line)
        check(result.status == "OK" and result.payload_present,
              "Payload classified incorrectly: " + line)
        check(type(result.cso()) is type(expected) and result.cso() == expected,
              "Payload changed: " + line)
    check(not errors.snapshot() and not logging.snapshot(), "Unexpected trace")


def test_no_payload():
    cs, errors, logging = fixture()
    result = cs.execute("none")
    check(result.status == "OK" and not result.payload_present
          and result.cso() == "OK", "Missing payload semantics")


def test_failure_trace():
    for mode in ("off", "cs"):
        cs, errors, logging = fixture(mode)
        result = cs.execute("fail")
        check(result.is_failure() and result.cso() == "ERROR", "Failure lost")
        check(len(errors.snapshot()) == 1, "Error duplicated")
        check(len(logging.snapshot()) == 1, "CS failure trace duplicated or missing")
        check(logging.snapshot()[0]["status"] == "ERROR", "Wrong trace status")
        try:
            result.require_success()
        except Exception as error:
            check(error is result.error, "Error identity changed")
        else:
            raise AssertionError("Hard failure did not propagate")


def test_unknown():
    cs, errors, logging = fixture()
    result = cs.execute("sample.unregistered")
    check(result.is_failure(), "Unknown command accepted")
    check(result.error.record["code"] == "CS_UNKNOWN", "Wrong failure code")


def test_malformed():
    cs, errors, logging = fixture()
    for line in ("", "sample\nnone", "sample\x00"):
        result = cs.execute(line)
        check(result.is_failure() and result.error.record["code"] == "CS_PARSE",
              "Invalid input accepted")


def test_logging_success():
    cs, errors, logging = fixture("cs")
    cs.execute("sample ERROR")
    cs.execute("sample ERROR")
    rows = logging.snapshot()
    check(len(rows) == 2 and all(r["status"] == "OK" for r in rows),
          "Success trace classification")
    check(rows[0]["invocation_id"] != rows[1]["invocation_id"],
          "Distinct invocations collapsed")
    check(all(r["parameters"] == "[REDACTED]" for r in rows),
          "Unclassified parameters exposed")


def test_registry():
    registry = CommandRegistry()
    registry.register("sample", lambda args, ctx: success())
    try:
        registry.register("sample", lambda args, ctx: success())
    except ValueError:
        pass
    else:
        raise AssertionError("Duplicate registration accepted")
    registry.seal()
    try:
        registry.register("other", lambda args, ctx: success())
    except ValueError:
        pass
    else:
        raise AssertionError("Sealed registry changed")



def reject_arguments(raw, **bounds):
    try:
        parse_arguments(raw, **bounds)
    except ValueError:
        return
    raise AssertionError("Invalid argument tail accepted")


def test_argv_quotes():
    check(parse_arguments('one "two words" \x27three words\x27 "" a"b"c') ==
          ["one", "two words", "three words", "", "abc"], "Quoted argv")


def test_argv_escapes():
    check(parse_arguments(r'a\ b "x\"y" "x\qy" "x\\y"') ==
          ["a b", 'x"y', r"x\qy", r"x\y"], "Escape grammar")
    check(parse_arguments(r"'x\y'") == [r"x\y"], "Single quotes")


def test_argv_literal_symbols():
    raw = "$system.config:boot #SETUPS:menu:entry.json &work !trigger @event"
    check(parse_arguments(raw) == raw.split(), "Symbol or filename altered")
    check(parse_arguments('"; echo nope" "$(bad)"') ==
          ["; echo nope", "$(bad)"], "Literal text evaluated")


def test_argv_bounds():
    check(parse_arguments("", exact=0) == [], "Empty argv")
    check(parse_arguments("one two", min_args=1, max_args=2) ==
          ["one", "two"], "Argument range")
    reject_arguments("one two", exact=1)
    reject_arguments("", min_args=1)
    reject_arguments("one two", max_args=1)
    reject_arguments("one", exact=True)
    reject_arguments("one", min_args=2, max_args=1)


def test_argv_invalid():
    for raw in ('"open', "'open", "tail\\", '"tail\\', "a\nb",
                "a\rb", "a\x00b", None):
        reject_arguments(raw)
    # Quoted and structured payloads stay raw unless a handler opts in.
    check(parse_line('sample {"text":"a b"}') ==
          ("sample", '{"text":"a b"}'), "Raw payload changed")
    cs, _, _ = fixture()
    check(cs.execute('sample "open').cso() == '"open', "Raw handler changed")


def test_assignment_parse():
    for line, expected in (
        ("$system:boot = value", ("set", "$system:boot = value")),
        ("#SETUPS:menu:entry.json=a=b", ("set", "#SETUPS:menu:entry.json = a=b")),
        ("$system.config:empty =", ("set", "$system.config:empty =")),
        ('sample {"a":"b=c"}', ("sample", '{"a":"b=c"}')),
        ("$system:boot", ("$system:boot", "")),
    ):
        check(parse_line(line) == expected, "Assignment dispatch changed")
    check(parse_assignment(" #FILES:file.json = a=b ") ==
          ("#FILES:file.json", "a=b"), "Assignment split")


def test_assignment_invalid():
    cs, _, _ = fixture()
    for line in ("$=x", "$a::b = x", "#a b = x", "$a: = x",
                 "$a = x\nsample"):
        result = cs.execute(line)
        check(result.is_failure() and result.error.record["code"] == "CS_PARSE",
              "Invalid assignment accepted")


def test_command_source_names():
    for path, name in (
        ("/system/library/commands/foo.py", "foo"),
        ("/system/library/commands/foo/bar/baz.py", "foo.bar.baz"),
        ("/library/commands/foo.py", "u.foo"),
        ("/library/commands/foo/bar/baz.py", "u.foo.bar.baz"),
    ):
        check(command_name_from_source(path) == name, "Wrong command identity")


def test_command_source_invalid():
    for path in (
        "/system/library/commands/../foo.py",
        "/system/library/commands/a//b.py",
        "/system/library/commands/a.b.py",
        "/system/library/commands/u/foo.py",
        "/system/library/commands/u.py",
        "/library/commands/__init__.py",
        "/library/commands/foo.json",
        "/library/commands/foo\\bar.py",
        "/other/commands/foo.py",
        "library/commands/foo.py",
        "/library/commands/foo.py\x00",
    ):
        try:
            command_name_from_source(path)
        except ValueError:
            continue
        raise AssertionError("Invalid source accepted: " + path)


def test_command_source_registry():
    registry = CommandRegistry()
    system = "/system/library/commands/foo.py"
    child = "/system/library/commands/foo/bar.py"
    user = "/library/commands/foo.py"
    for path, name in ((system, "foo"), (child, "foo.bar"), (user, "u.foo")):
        check(registry.register_source(path, lambda raw, ctx: success(raw),
                                       effect="read") == name, "Binding name")
    try:
        registry.register("foo", lambda raw, ctx: success())
    except ValueError:
        pass
    else:
        raise AssertionError("Cross-binding duplicate accepted")
    registry.seal()
    check(registry.names() == ("foo", "foo.bar", "u.foo"), "Registry inventory")
    check(registry.source_path("foo.bar") == child, "Source identity lost")
    check(registry.resolve("foo.bar.baz") is None, "Parent fallback")
    check(registry.resolve("u.foo.bar") is None, "Namespace fallback")
    check(registry.source_path("foo.bar.baz") is None, "Invented source path")
    try:
        registry.register_source("/library/commands/new.py", lambda r, c: success())
    except ValueError:
        pass
    else:
        raise AssertionError("Sealed registry mutated")


def test_native_group_aliases():
    from system.library.commands.test import register
    observed = []
    report = []
    errors = ErrorSystem()
    logging = LogSystem()
    registry = CommandRegistry()
    a = ("HC.INPUT.fixture", lambda: observed.append("input"))
    b = ("HC.STATE.fixture", lambda: observed.append("state"))
    register(registry, errors, {"hc": (a, b)}, report.append,
             aliases={"input": ("hc", (a,)), "state": ("hc", (b,))})
    registry.seal()
    cs = Dispatcher(registry, errors, logging)
    check(not cs.execute("test input").is_failure(), "Input group rejected")
    check(observed == ["input"], "Input group executed another suite")
    check(not cs.execute("test state").is_failure(), "State group rejected")
    check(not cs.execute("test all").is_failure(), "All group rejected")
    check(observed == ["input", "state", "input", "state"],
          "All repeated aliased cases")
    check(cs.execute("test missing").error.record["code"] == "TEST_GROUP",
          "Unknown test group accepted")
    check(any(row.startswith("TOTAL 2 | OK 2 | ERROR 0") for row in report),
          "All summary count changed")


def test_native_live_report():
    from system.library.commands.test import register
    observed = []

    def fixture_one():
        check(observed == ["TEST | START | all", "loaded"],
              "Start indicator was not emitted before materialization")

    def fixture_two():
        check(observed[-1].startswith("fixture.one | OK |"),
              "First case was not reported before next case")
        raise AssertionError("fixture failure")

    def load():
        observed.append("loaded")
        return (("fixture.one", fixture_one), ("fixture.two", fixture_two))

    errors, registry = ErrorSystem(), CommandRegistry()
    register(registry, errors, {"fixture": load}, progress=observed.append)
    registry.seal()
    result = Dispatcher(registry, errors, LogSystem()).execute("test all")
    check(result.is_failure() and result.error.record["code"] == "TEST_FAILED",
          "Live reporting changed failure status")
    report = result.error.record["message"].splitlines()
    check(report == [line for line in observed if line != "loaded"],
          "Progress changed the final report")
    check(any(line.startswith("TOTAL 2 | OK 1 | ERROR 1") for line in report),
          "Live total mismatch")
    check(any("fixture failure" in line for line in report), "Failure detail missing")


def test_native_lazy_groups():
    from system.library.commands.test import register
    observed, calls, reports = [], [], []
    a = ("fixture.a", lambda: calls.append("a"))
    b = ("fixture.b", lambda: calls.append("b"))
    c = ("fixture.c", lambda: calls.append("c"))

    def load(name, cases):
        def selected():
            observed.append(name)
            return cases
        return selected

    errors = ErrorSystem()
    registry = CommandRegistry()
    register(registry, errors, {
        "other": load("other", (c,)),
        "hc": load("hc", (a, b)),
    }, reports.append, aliases={"input": ("hc", load("input", (a,)))})
    registry.seal()
    cs = Dispatcher(registry, errors, LogSystem())
    check(not observed, "BOOT loaded native fixtures")
    check(cs.execute("test unknown").error.record["code"] == "TEST_GROUP"
          and not observed, "Unknown group loaded fixtures")
    check(not cs.execute("test input").is_failure(), "Lazy alias failed")
    check(set(observed) == {"input", "hc"} and len(observed) == 2
          and calls == ["a"], "Alias loaded unrelated suite")
    check(not cs.execute("test input").is_failure() and len(observed) == 2,
          "Group loaded twice")
    check(not cs.execute("test all").is_failure(), "Lazy all failed")
    check(observed[-1] == "other" and len(observed) == 3
          and calls == ["a", "a", "a", "b", "c"], "All order or alias deduplication")
    check(any(row.startswith("TOTAL 3 | OK 3 | ERROR 0") for row in reports),
          "All count changed")

    bad = CommandRegistry()
    register(bad, errors, {"hc": load("bad-parent", (a,))},
             reports.append, aliases={"bad": ("hc", load("bad-alias", (b,)))})
    bad.seal()
    before = list(calls)
    check(Dispatcher(bad, errors, LogSystem()).execute("test bad").is_failure()
          and calls == before, "Non-subset lazy alias executed")


def test_diagnostic_buffers():
    from system.lib.contracts.errors import Error
    errors = ErrorSystem(limit=0)
    logging = LogSystem(mode="off", limit=1)
    errors.bind_failed_cs_sink(logging.record_failure)
    for index in (1, 2):
        context = {"invocation_id": index, "command": "sample",
                   "parameters": {"safe": [index, ("tuple",)]}}
        try:
            errors.fail("CS_TEST", "Expected failure", "TEST", cs=context)
        except Error:
            pass
        context["parameters"]["safe"][0] = 99
    check(len(errors.snapshot()) == 2, "Zero capacity must retain all")
    check(len(logging.snapshot()) == 1, "Newest log limit")
    check(logging.snapshot()[0]["parameters"]["safe"] == [2, ("tuple",)],
          "Shared primitive lost diagnostic value semantics")
    check(errors.snapshot()[0]["cs"]["parameters"]["safe"][0] == 1,
          "Diagnostic context aliased caller")
    errors.configure(1)
    check(errors.snapshot()[0]["cs"]["invocation_id"] == 2,
          "Newest Error Buffer retention")
    logging.configure("cs", 0)
    logging.record_success({"invocation_id": 3, "command": "sample", "parameters": ""})
    check(len(logging.snapshot()) == 2 and len(errors.snapshot()) == 1,
          "Buffer ownership merged")


def test_scoped_error_context():
    from system.lib.contracts.errors import Error
    errors = ErrorSystem()
    logging = LogSystem(mode="off", limit=2)
    errors.bind_failed_cs_sink(logging.record_failure)
    registry = CommandRegistry()

    def lower(raw, ctx):
        errors.fail("LOWER", "Expected failure", "STATE")

    def outer(raw, ctx):
        return cs.execute("lower private")

    registry.register("lower", lower)
    registry.register("outer", outer)
    registry.seal()
    cs = Dispatcher(registry, errors, logging)
    result = cs.execute("outer secret")
    rows = errors.snapshot()
    check(result.is_failure() and len(rows) == 1, "Nested failure duplicated")
    check(rows[0]["cs"]["command"] == "lower" and
          rows[0]["cs"]["parameters"] == "[REDACTED]", "Origin context lost")
    traces = logging.snapshot()
    check([row["command"] for row in traces] == ["lower", "outer"] and
          len({row["invocation_id"] for row in traces}) == 2 and
          all(row["status"] == "ERROR" for row in traces),
          "Nested actual invocations must have distinct failure traces")
    check(result.error.record["cs"]["command"] == "lower",
          "Forwarded Error changed origin")
    try:
        errors.fail("OUTSIDE", "Expected non-CS failure", "BOOT")
    except Error as error:
        check("cs" not in error.record, "CS scope leaked outside invocation")
    check(logging.snapshot() == traces, "Non-CS failure fabricated trace")


def test_symbol_structure():
    from system.lib.contracts.symbol_syntax import (
        ROOTS, split_reference, is_symbol_reference,
    )
    from system.hc.cs.parser import is_symbol_reference as parser_reference
    check(parser_reference is is_symbol_reference, "Parallel CS grammar")
    for root in ROOTS:
        address = root + "name.part:0001:file.json"
        check(split_reference(address) == (root, ("name.part", "0001", "file.json")),
              "Symbol identity normalized")
        check(is_symbol_reference(address, root), "Explicit lexical root rejected")
        check(split_reference(root, root, allow_bare=True) == (root, ()),
              "Explicit bare-root query")
        check(not is_symbol_reference(root, root), "Bare root accepted as entry")
    for address in ("", None, "$", "$a:", "$a::b", "#:x", "$a b", "$a\x00b", "/a"):
        try:
            split_reference(address)
        except ValueError:
            pass
        else:
            raise AssertionError("Malformed symbol accepted")
    # Optional owner roots are recognized explicitly but are not implicit
    # state-reference expansion or assignment targets.
    check(not parser_reference("?value") and not parser_reference(">tcp:main"),
          "Implicit reference grammar expanded")
    check(parse_line("$system.boot:ready = value") ==
          ("set", "$system.boot:ready = value"), "Named KV list changed")
    check(not parser_reference("#DATA:ääkköset"), "Legacy alphabet silently changed")


CASES = (
    ("CS.parser", test_parser),
    ("CS.assignment_parse", test_assignment_parse),
    ("CS.assignment_invalid", test_assignment_invalid),
    ("CS.argv_quotes", test_argv_quotes),
    ("CS.argv_escapes", test_argv_escapes),
    ("CS.argv_literal_symbols", test_argv_literal_symbols),
    ("CS.argv_bounds", test_argv_bounds),
    ("CS.argv_invalid", test_argv_invalid),
    ("CS.payloads", test_payloads),
    ("CS.no_payload", test_no_payload),
    ("CS.failure_trace", test_failure_trace),
    ("CS.unknown", test_unknown),
    ("CS.malformed", test_malformed),
    ("CS.logging_success", test_logging_success),
    ("CS.registry", test_registry),
    ("CS.command_source_names", test_command_source_names),
    ("CS.command_source_invalid", test_command_source_invalid),
    ("CS.command_source_registry", test_command_source_registry),
    ("CS.native_group_aliases", test_native_group_aliases),
    ("CS.native_live_report", test_native_live_report),
    ("CS.diagnostic_buffers", test_diagnostic_buffers),
    ("CS.native_lazy_groups", test_native_lazy_groups),
    ("CS.scoped_error_context", test_scoped_error_context),
    ("CS.symbol_structure", test_symbol_structure),
)
