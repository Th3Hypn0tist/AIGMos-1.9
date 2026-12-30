# deps: ["HC.CS", "IMPORT.CODE", "MEM", "FILE"]
# libs: ["DEPENDENCY_REGISTRY", "DEPENDENCY_VALIDATOR", "ADAPTER_REGISTRY", "SOURCE_SNAPSHOT", "MODULE_MANIFEST", "LOCAL_PROFILE", "ERROR", "LOGGING"]
# target: CP
"""Native build checks, including the selected local CP checkout launcher."""
from pathlib import Path
import subprocess
import sys
import tempfile
from system.lib.build.dependency_registry import (
    DependencyRegistry, LEGACY, MARKUP_CANDIDATE, parse_header,
)
from system.lib.build.dependency_validator import validate, ValidationError
from system.lib.build.snapshot import Snapshot
from system.lib.build.local_profile import OWNERSHIP, ROOTS, selection, LOCAL_CP_ROOTS, PANEL_CP_ROOTS, VIEW_CP_ROOTS, ONBOARD_CP_ROOTS, CS_VIEW_ROOTS, TEST_CP_ROOTS, STATIC_CP_ROOTS


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def runner_round_steps(boot, rounds):
    """Bound fixture advancement in complete TER runner scheduling rounds."""
    steps = boot._scheduler.steps
    ter = next(step.__self__ for step in steps if step.__name__ == "runner_step")
    return rounds * len(steps) * max(1, len(ter.runners))


def rejects(operation, fragment):
    try:
        operation()
    except ValueError as error:
        check(fragment in str(error), "Unexpected error: " + str(error))
        return
    raise AssertionError("Expected failure: " + fragment)


def source(deps="[]", libs="[]", target="MP", body="pass\n"):
    return ('# deps: ' + deps + '\n# libs: ' + libs + '\n# target: '
            + target + '\n' + body).encode("utf-8")


def test_dialects():
    check(parse_header(source(), LEGACY)[4] == ("MP", "CP"), "Legacy MP")
    check(parse_header(source(), MARKUP_CANDIDATE)[4] == ("MP",), "Candidate MP")
    check(parse_header(source(target="BOTH"), MARKUP_CANDIDATE)[4] == ("MP", "CP"), "Candidate BOTH")
    rejects(lambda: parse_header(source(target="BOTH"), LEGACY), "Invalid target")
    rejects(lambda: parse_header(source(), "latest"), "Unknown header dialect")
    rejects(lambda: parse_header(source(deps='["A","A"]'), LEGACY), "Duplicate")
    rejects(lambda: parse_header(source(deps='["A"]', libs='["A"]'), LEGACY), "both categories")
    rejects(lambda: parse_header(source(body='# prune: ["Q"]\npass\n'), LEGACY), "Prune requires")


def registry(rows):
    r = DependencyRegistry()
    for path, owner, category, raw in rows:
        r.register_provider(owner, category)
        r.add_source(path, owner, raw, LEGACY)
    return r


def test_declaration_errors():
    for deps, libs, phrase in (
        ('["ABSENT"]', "[]", "Unknown or misclassified"),
        ("[]", '["B"]', "Unknown or misclassified"),
        ('["B"]', "[]", "Forbidden dependency"),
    ):
        r = registry((("a.py", "A", "core", source(deps, libs)),
                      ("b.py", "B", "core", source())))
        rejects(lambda: validate(r, ("a.py", "b.py"), "CP"), phrase)
    r = registry((("a.py", "A", "system", source('["B"]')),
                  ("b.py", "B", "core", source())))
    rejects(lambda: validate(r, ("a.py",), "CP"), "Missing selected provider")


def test_closure_and_cycles():
    r = registry((("a.py", "A", "system", source(libs='["B"]')),
                  ("b.py", "B", "system_lib", source(libs='["C"]')),
                  ("c.py", "C", "system_lib", source())))
    p = ("a.py", "b.py", "c.py")
    report = validate(r, p, "CP", allowed_interfaces=(("A","B"),("B","C")))
    check(report["derived"] == (("A","C"),), "Derived closure")
    r = registry((("a.py", "A", "system_lib", source(libs='["B"]')),
                  ("b.py", "B", "system_lib", source(libs='["A"]'))))
    rejects(lambda: validate(r, ("a.py","b.py"), "CP",
                             allowed_interfaces=(("A","B"),("B","A"))), "Dependency cycle")
    r = registry((("a.py", "A", "core", source(libs='["L"]')),
                  ("l.py", "L", "system_lib", source(deps='["B"]')),
                  ("b.py", "B", "core", source())))
    rejects(lambda: validate(r, ("a.py","l.py","b.py"), "CP",
                             allowed_interfaces=(("A","L"),("L","B"))), "Forbidden dependency")


def test_import_and_target():
    r = registry((("a.py", "A", "system", source(body="import b\n")),
                  ("b.py", "B", "core", source())))
    rejects(lambda: validate(r, ("a.py","b.py"), "CP"), "Undeclared import")
    rejects(lambda: validate(r, ("a.py",), "CP", platform_modules=("b",)),
            "Import not in selected composition")
    for body, phrase in (("import missing\n", "Unresolved import"),
                         ("from math import *\n", "Wildcard import"),
                         ("__import__('math')\n", "Unresolved dynamic"),
                         ("eval('1')\n", "Unresolved dynamic")):
        r = registry((("a.py", "A", "system", source(body=body)),))
        rejects(lambda: validate(r, ("a.py",), "CP", platform_modules=("math",)), phrase)
    r = registry((("a.py", "A", "system", source(target="CP")),))
    rejects(lambda: validate(r, ("a.py",), "MP"), "Incompatible target")


def test_inventory():
    with tempfile.TemporaryDirectory() as root:
        base = Path(root) / "system"
        base.mkdir()
        (base / "a.py").write_bytes(source())
        (base / "bad.py").write_bytes(b"pass\n")
        (base / "data.txt").write_bytes(b"resource")
        snap = Snapshot(root)
        check(snap.identity == Snapshot(root).identity, "Unstable snapshot")
        inv = snap.inventory()
        check("system/bad.py" in inv["header_errors"], "Missing invalid header finding")
        report = snap.select({"system/a.py":"A"}, {"A":"system"}, iter(("A",)),
                             "CP", allowed_interfaces=(), platform_modules=())
        check(report["roots"] == ["A"], "Lost iterator roots")
        check(report["unmapped_python"] == ["system/bad.py"], "Lost unmapped source")
        check("system/data.txt" in report["excluded"], "Lost resource inventory")
        (base / "a.py").write_bytes(source(body="x = 1\n"))
        check(snap.identity != Snapshot(root).identity, "Changed source identity")
        check(snap.inventory() == inv, "Snapshot not detached")


def real_snapshot():
    return Snapshot(Path(__file__).resolve().parents[2])


def test_real_closure():
    snap = real_snapshot()
    cp = selection(snap, "CP")
    mp = selection(snap, "MP")
    check(cp["selected"] == mp["selected"], "Shared source selection changed")
    # Assert the minimal closure positively. Adding an optional module to
    # OWNERSHIP must not make it an implicit member of the base build.
    base_owners = {"BOOT", "HC.CS", "HC.STATE", "HC.INPUT", "HC.TER",
                   "HC.EXPOSE", "SYMBOL_SYNTAX", "DIAGNOSTIC_BUFFER", "ERROR",
                   "LOGGING", "ADAPTER_REGISTRY", "MOUNT_REGISTRY", "BASIC", "MEM"}
    expected = {p for p, owner in OWNERSHIP.items() if owner in base_owners}
    check(set(cp["selected"]) == expected,
          "Unexpected closure: added=" + str(sorted(set(cp["selected"]) - expected)) +
          " missing=" + str(sorted(expected - set(cp["selected"]))))
    from system.lib.build.local_profile import INSTALL_CP_ROOTS, LIB_CP_ROOTS
    optional = selection(snap, "CP", ROOTS + INSTALL_CP_ROOTS + LIB_CP_ROOTS)
    check(set(optional["selected"]) - expected ==
          {p for p, owner in OWNERSHIP.items() if owner in ("INSTALL", "LIB")},
          "Optional install/library closure")
    rejects(lambda: selection(snap, "MP", ROOTS + INSTALL_CP_ROOTS), "Incompatible target")
    from system.lib.build.local_profile import WEBENGINE_CP_ROOTS
    web = selection(snap, "CP", ROOTS + WEBENGINE_CP_ROOTS)
    check(set(web["selected"]) - expected ==
          {p for p, owner in OWNERSHIP.items() if owner in ("WEBENGINE", "WEB_PUBLIC_ASSETS", "PUBLIC_HTTP")},
          "WebEngine optional closure")
    rejects(lambda: selection(snap, "MP", ROOTS + WEBENGINE_CP_ROOTS), "Incompatible target")
    from system.lib.build.local_profile import WEB_AUTHORING_CP_ROOTS
    authoring = selection(snap, "CP", ROOTS + WEB_AUTHORING_CP_ROOTS)
    check(set(authoring["selected"]) - expected ==
          {p for p, owner in OWNERSHIP.items() if owner in ("WEB_AUTHORING", "REST", "REST_HTTP", "WEB_PUBLIC_ASSETS")},
          "Authoring must not depend on sibling SYSTEM modules")
    from system.lib.build.local_profile import REST_CP_ROOTS
    rest = selection(snap, "CP", ROOTS + REST_CP_ROOTS)
    check(set(rest["selected"]) - expected ==
          {p for p, owner in OWNERSHIP.items() if owner in ("REST", "REST_HTTP", "EXP", "WEB_PUBLIC_ASSETS")},
          "REST must not pull WebEngine or authoring")
    check("system/cm/q/worker.py" in cp["excluded"], "Q inclusion")
    check("system/cm/accesscore/engine.py" in cp["excluded"], "AC inclusion")
    check("system/library/adapters/file.py" in selection(snap,"CP",ROOTS+("FILE",))["selected"],
          "CP selection")
    rejects(lambda: selection(snap,"MP",ROOTS+("FILE",)), "Incompatible target")
    check(cp == selection(snap, "CP", tuple(reversed(ROOTS))), "Nondeterministic closure")
    local = selection(snap, "CP", LOCAL_CP_ROOTS)
    check(set(local["selected"]) == set(cp["selected"]) |
          {"system/library/adapters/sqlite.py", "system/library/commands/import/code.py",
           "system/library/commands/help.py"},
          "Local CP closure")
    rejects(lambda: selection(snap, "MP", LOCAL_CP_ROOTS), "Incompatible target")
    dev = selection(snap, "CP", LOCAL_CP_ROOTS + TEST_CP_ROOTS)
    check(set(dev["selected"]) - set(local["selected"]) ==
          {"system/library/commands/test.py", "system/lib/test_runner.py"},
          "Native test selection closure")
    rejects(lambda: selection(snap, "MP", ROOTS + TEST_CP_ROOTS), "Incompatible target")


PROBE = """
import json
import sys
from pathlib import Path
artifact = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(artifact))
from system.boot import Boot
from system.library.adapters.mem import create_adapter as mem
from system.library.commands.basic import register
from system.lib.contracts.errors import ErrorSystem
config = {"state":{"bindings":{"$MEM":{"adapter":"mem","config":{}}},
                   "backend":"mem","structured":False},
          "event":{"capacity":4},"runner":{"capacity":4}}
boot = Boot(sys.argv[2], str(artifact), ("$MEM",), (), "$MEM",
            {"mem": (mem, ("storage","navigation"))},
            lambda registry,state,ter,expose: register(registry,ErrorSystem(),state,ter,expose),
            lambda state,components: ({},{},{}), lambda root,components: True,
            reader=lambda path: json.dumps(config), script_reader=lambda root: None)
boot.start()
try:
    assert boot.execute("set $I:sample:value 42").cso() == "OK"
    assert boot.execute("get $I:sample:value").cso() == 42
    assert boot.execute("ls >").cso() == []
    for name, module in tuple(sys.modules.items()):
        if name.startswith("system."):
            location = getattr(module, "__file__", None)
            if location is not None:
                assert Path(location).resolve().is_relative_to(artifact), location
    from importlib.util import find_spec
    assert find_spec("system.cm") is None
finally:
    boot.close()
"""


def test_emit_and_isolation():
    snap = real_snapshot()
    with tempfile.TemporaryDirectory() as root:
        for target in ("CP","MP"):
            output = Path(root) / target
            report = selection(snap, target)
            snap.emit(output, report)
            import hashlib
            for path, digest in report["selected"].items():
                check(hashlib.sha256((output/path).read_bytes()).hexdigest() == digest,
                      "Artifact hash mismatch")
            actual = {p.relative_to(output).as_posix() for p in output.rglob("*") if p.is_file()}
            check(actual == set(report["selected"]) | {"build-report.json"}, "Extra artifact files")
            result = subprocess.run([sys.executable, "-I", "-B", "-c", PROBE, str(output), target],
                                    cwd=root, capture_output=True, text=True, timeout=30)
            check(result.returncode == 0, "Isolated BOOT: " + result.stderr)


def test_emit_rejects():
    with tempfile.TemporaryDirectory() as root:
        base = Path(root) / "system"
        base.mkdir()
        (base/"a.py").write_bytes(source())
        snap = Snapshot(root)
        report = snap.select({"system/a.py":"A"},{"A":"system"},("A",),"CP",
                             allowed_interfaces=(),platform_modules=())
        rejects(lambda: snap.emit(base/"output", report), "outside source")
        report["selected"]["system/a.py"] = "invalid"
        rejects(lambda: snap.emit(Path(root)/"output", report), "provenance mismatch")
        check(not (Path(root)/"output").exists(), "Invalid emission created output")



def local_run(root, commands):
    entry = Path(__file__).resolve().parents[2] / "AIGMos.py"
    return subprocess.run([sys.executable, "-B", str(entry), "--root", str(root)],
                          input=commands, capture_output=True, text=True,
                          cwd=root, timeout=30)


def local_config(root, change=None):
    import json
    example = (Path(__file__).resolve().parents[2] /
               "development/config.local.json.example")
    config = json.loads(example.read_text(encoding="utf-8"))
    if change is not None:
        change(config)
    (root / "config").mkdir(exist_ok=True)
    (root / "config/config.json").write_text(json.dumps(config), encoding="utf-8")
    (root / "config/exposes.json").write_text('{"boot_order": []}', encoding="utf-8")


def test_local_runtime_restart():
    import os
    if os.name != "posix":
        return
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        local_config(root)
        (root / "boot.cs").write_text("$system:boot = ready\n", encoding="utf-8")
        first = local_run(root, "get $system:boot\nset $system:count 42\n"
                                "$MEM:temporary = transient\n"
                                "get $MEM:temporary\nls >\n")
        check(first.returncode == 0, "Local BOOT: " + first.stderr)
        check(first.stdout.splitlines()[1:] ==
              ["ready", "OK", "OK", "transient", "[]"], "Local CS output")
        check((root / "state.sqlite").is_file(), "No persistent SQLite store")
        (root / "boot.cs").unlink()
        second = local_run(root, "get $system:boot\nget $system:count\nls $MEM\n")
        check(second.returncode == 0, "Local restart: " + second.stderr)
        check(second.stdout.splitlines()[1:] == ["ready", "42", "[]"],
              "Local persistence or volatile mount changed")


def test_local_runtime_fail_closed():
    import os
    if os.name != "posix":
        return
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        missing = local_run(root, "")
        check(missing.returncode != 0 and "CONFIG_READ" in missing.stderr,
              "Missing config accepted")
        local_config(root, lambda config: config["ac"].update(enabled=True))
        active = local_run(root, "set $system:boot true\n")
        check(active.returncode != 0 and "BOOT_AC_REQUIRED" in active.stderr,
              "Active AC silently bypassed")
        local_config(root, lambda config: config.update(exp={"source": "not-selected"}))
        optional = local_run(root, "")
        check(optional.returncode != 0 and "BOOT_DEPENDENCY" in optional.stderr
              and "Invalid selected EXP source" in optional.stderr,
              "Unselected configuration silently ignored or cause lost")
        local_config(root, lambda cfg: cfg["state"]["bindings"].update(
            {"#CHAT": {"adapter": "sqlite", "config": {"path": "old-chat.sqlite"}}}))
        retired = local_run(root, "")
        check(retired.returncode != 0 and "BOOT_DEPENDENCY" in retired.stderr
              and "Retired #CHAT mount" in retired.stderr,
              "Retired mount accepted or cause lost")
        check(not (root / "state.sqlite").exists(), "Rejected boot opened storage")


def test_local_diagnostic_config():
    import os
    if os.name != "posix":
        return
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        local_config(root, lambda cfg: cfg.update(
            errors={"buffer": 1}, logging={"mode": "cs", "buffer": 3}))
        result = local_run(root, "set $system:count 42\nget $system:count\n")
        check(result.returncode == 0 and result.stdout.splitlines()[1:] == ["OK", "42"],
              "Local config rejected selected diagnostics: " + result.stderr)
        local_config(root, lambda cfg: cfg.update(logging={"mode": "ac"}))
        denied = local_run(root, "")
        check(denied.returncode != 0 and "BOOT_LOG_CONFIG" in denied.stderr,
              "Local profile silently downgraded ac logging")


def test_local_runtime_cs_failure():
    import os
    if os.name != "posix":
        return
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        local_config(root)
        result = local_run(root, "unknown\n$system:boot = ready\nget $system:boot")
        check(result.returncode == 1, "CS failure exit status lost")
        check(result.stdout.splitlines()[1:] == ["ERROR", "OK", "ready"],
              "CS error stopped unrelated local invocations")
        check("CS_UNKNOWN" in result.stderr, "Missing shared CS diagnostic")


def test_local_import_code():
    import os
    if os.name != "posix":
        return
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        local_config(root)
        source = root / "library/setups/menu"
        source.mkdir(parents=True)
        text = '{"label":"Test"}'
        (source / "entry.json").write_text(text, encoding="utf-8")
        (source / "old.py").write_text("pass", encoding="utf-8")
        first = local_run(root, "set $system:count 42\n"
                               "set #SETUPS:other:keep 1\n"
                               "$source:path = library/setups/menu\n"
                               "import.code $source:path #SETUPS:menu\n"
                               "get #SETUPS:menu:entry.json\n")
        check(first.returncode == 0, "Import failed: " + first.stderr)
        check(first.stdout.splitlines()[1:] == ["OK", "OK", "OK", "OK", text],
              "File text or command output changed")
        (source / "old.py").unlink()
        second = local_run(root, "import.code library/setups/menu #SETUPS:menu\n"
                                "ls #SETUPS:menu\nget #SETUPS:other:keep\n"
                                "get $system:count\n")
        check(second.returncode == 0, "Reimport failed: " + second.stderr)
        check(second.stdout.splitlines()[1:] == ["OK", "['entry.json']", "1", "42"],
              "Replacement or isolation failed")
        third = local_run(root, "get #SETUPS:menu:entry.json\n")
        check(third.returncode == 0 and third.stdout.splitlines()[1:] == [text],
              "Imported resource not durable")


def test_local_import_rejects():
    import os
    if os.name != "posix":
        return
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        local_config(root)
        source = root / "files"
        source.mkdir()
        (source / "ok.json").write_text("{}", encoding="utf-8")
        (source / "bad.txt").write_bytes(b"\xff")
        (root / "empty").mkdir()
        (root / "alias").symlink_to(source, target_is_directory=True)
        result = local_run(root, "set #SETUPS:menu:keep 7\n"
                                 "import.code files #SETUPS:menu\n"
                                 "import.code empty #SETUPS:menu\n"
                                 "import.code alias #SETUPS:menu\n"
                                 "import.code ../outside #SETUPS:menu\n"
                                 "get #SETUPS:menu:keep\n")
        check(result.returncode == 1, "Invalid import accepted")
        check(result.stdout.splitlines()[1:] ==
              ["OK", "ERROR", "ERROR", "ERROR", "ERROR", "7"],
              "Rejected import changed destination")
        local_config(root, lambda cfg: cfg["state"]["bindings"]["#SETUPS"]
                     ["config"].update(path="state.sqlite"))
        alias = local_run(root, "")
        check(alias.returncode != 0 and "BOOT_DEPENDENCY" in alias.stderr
              and "SQLite bindings alias the same physical store: #SETUPS" in alias.stderr,
              "Shared physical SQLite path accepted or cause lost")


def test_local_import_protected_config():
    import os
    if os.name != "posix":
        return
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        local_config(root)
        (root / "config" / "owner.json").write_text(
            '{"private":"synthetic-only"}', encoding="utf-8")
        (root / "library" / "setups").mkdir(parents=True)
        (root / "library" / "setups" / "config.json").write_text(
            "public-resource", encoding="utf-8")
        os.link(root / "config" / "owner.json", root / "alias.json")
        result = local_run(root,
            "set #SETUPS:protected:keep 7\n"
            "$source:path = config/owner.json\n"
            "set #SETUPS:source:path \"config/config.json\"\n"
            "import.code config/config.json #SETUPS:protected\n"
            "import.code config/owner.json #SETUPS:protected\n"
            "import.code config #SETUPS:protected\n"
            "import.code . #SETUPS:protected\n"
            "import.code $source:path #SETUPS:protected\n"
            "import.code #SETUPS:source:path #SETUPS:protected\n"
            "import.code alias.json #SETUPS:protected\n"
            "get #SETUPS:protected:keep\n"
            "import.code library/setups #SETUPS:allowed\n"
            "get #SETUPS:allowed:config.json\n")
        check(result.returncode == 1, "Protected source accepted")
        check(result.stdout.splitlines()[1:] ==
              ["OK"] * 3 + ["ERROR"] * 7 + ["7", "OK", "public-resource"],
              "Protected rejection mutated state or blocked permitted resource")
        check(result.stderr.count("IMPORT_SOURCE") == 7, "Wrong failure identity")
        check("synthetic-only" not in result.stdout + result.stderr,
              "Protected content in report")


def test_import_selected_source_policy():
    from importlib import import_module
    from system.hc.cs.command_registry import CommandRegistry
    from system.hc.cs.dispatcher import Dispatcher
    from system.lib.contracts.errors import ErrorSystem
    from system.lib.contracts.logging import LogSystem
    import_code = import_module("system.library.commands.import.code")

    class StateFixture:
        def __init__(self):
            self.tree = {"keep": 7}
            self.replacements = 0

        def get_entry(self, address):
            return True, "owner_alias"

        def replace_tree(self, target, items):
            self.tree = dict(items)
            self.replacements += 1

    with tempfile.TemporaryDirectory() as directory:
        base = Path(directory)
        root = base / "bundle" / "instance"
        (root / "config").mkdir(parents=True)
        (root / "config.json").write_text("synthetic-root", encoding="utf-8")
        (root / "config" / "owner.json").write_text("synthetic-owner", encoding="utf-8")
        checkout = base / "checkout"
        (checkout / "config").mkdir(parents=True)
        (checkout / "config" / "owner.json").write_text("synthetic-checkout", encoding="utf-8")
        (checkout / "library" / "setups").mkdir(parents=True)
        (checkout / "library" / "setups" / "entry.json").write_text("public", encoding="utf-8")
        state = StateFixture()
        errors = ErrorSystem()
        registry = CommandRegistry()
        registry.register_source("/system/library/commands/import/code.py",
            import_code.bind(errors, state, root, {
                "root_alias": (root, "config.json"),
                "owner_alias": (root / "config", "owner.json"),
                "parent_alias": (base, "bundle"),
                "checkout_alias": (checkout, "config/owner.json"),
                "allowed_alias": (checkout, "library/setups"),
            }), effect="write")
        registry.seal()
        cs = Dispatcher(registry, errors, LogSystem())
        for source in ("root_alias", "owner_alias", "parent_alias",
                       "checkout_alias", "$source:path"):
            result = cs.execute("import.code " + source + " #SETUPS:test")
            check(result.is_failure() and result.error.record["code"] == "IMPORT_SOURCE",
                  "Selected alias exposed protected configuration")
            check(state.tree == {"keep": 7} and state.replacements == 0,
                  "Rejected source changed destination")
        check(not cs.execute("import.code allowed_alias #SETUPS:test").is_failure()
              and state.tree == {"entry.json": "public"} and state.replacements == 1,
              "Bundled source selection no longer works")


def test_panel_closure():
    snap = real_snapshot()
    panel = selection(snap, "CP", PANEL_CP_ROOTS)
    local = selection(snap, "CP", LOCAL_CP_ROOTS)
    expected = {p for p, owner in OWNERSHIP.items()
                if owner in ("PANEL_LIB", "MENUPANEL", "DIALOG")}
    check(set(panel["selected"]) - set(local["selected"]) == expected,
          "Panel selection closure")
    check(expected.issubset(local["excluded"]), "Panel not physically excludable")
    rejects(lambda: selection(snap, "MP", ROOTS + ("MENUPANEL",)),
            "Incompatible target")


def test_view_closure():
    snap = real_snapshot()
    panel = selection(snap, "CP", PANEL_CP_ROOTS)
    view = selection(snap, "CP", VIEW_CP_ROOTS)
    expected = {p for p, owner in OWNERSHIP.items()
                if owner in ("VIEW_ENGINE", "VIEW_MENU_HOST")}
    check(set(view["selected"]) - set(panel["selected"]) == expected,
          "View source closure")
    check(expected.issubset(panel["excluded"]), "View not excludable")
    rejects(lambda: selection(snap, "MP", ROOTS + ("VIEW_ENGINE",)),
            "Incompatible target")


def test_onboarding_closure():
    snap = real_snapshot()
    before = selection(snap, "CP", VIEW_CP_ROOTS)
    after = selection(snap, "CP", ONBOARD_CP_ROOTS)
    expected = {p for p, owner in OWNERSHIP.items()
                if owner in ("SETUP", "ONBOARD_CONFIG", "EXPOSE_PORTS")}
    check(set(after["selected"]) - set(before["selected"]) == expected,
          "Onboarding source closure")
    check(expected.issubset(before["excluded"]), "Onboarding not excludable")


def test_onboarding_provision():
    import os
    import json
    from AIGMos import onboard
    if os.name != "posix":
        return

    class Renderer:
        def interact(self, kind, title, data):
            if kind == "integer":
                return 32 if title.startswith("Event") else 48
            if kind == "text":
                return {"Instance name": "Demo instance", "Instance IP": "192.0.2.10",
                        "Instance group": "test", "STATE SQLite path": "custom-state.sqlite",
                        "SETUPS SQLite path": "custom-setups.sqlite"}[title]
            if title == "Import bundled System Library?":
                return 0
            if kind == "preview":
                bundle = json.loads("\n".join(data["preview"][1]))
                candidate = bundle["config.json"]
                check(bundle["system_library_import"] is False, "Library skip not confirmed")
                from AIGMos import default_exposes
                check(bundle["exposes.json"] == default_exposes(), "Expose preview missing")
                check(candidate["instance_name"] == "Demo instance", "Preview identity")
                check(candidate["state"]["bindings"]["#SETUPS"]["config"]["path"] ==
                      "custom-setups.sqlite", "Preview binding")
                check(candidate["runner"]["modes"] == "once" and
                      candidate["input"]["root"] == "$I" and
                      candidate["ac"]["enabled"] is False, "Fixed fields missing")
            return 1

    def run(views, bind, finished, start):
        bind(Renderer())
        check(start() is True, "Setup not selected")
        panel = views.current.panel()
        panel.select("1")
        for shortcut, expected in (("n", "Demo instance"), ("i", "192.0.2.10"),
                                   ("g", "test"), ("s", "custom-state.sqlite"),
                                   ("t", "custom-setups.sqlite")):
            check(panel.select(shortcut).value == expected, "Identity/storage draft")
        check(panel.select("e").value == 32, "Event draft")
        check(panel.select("r").value == 48, "Runner draft")
        check(not finished(), "Premature commit")
        check(panel.select("c").value is True and finished(), "Commit")
        return True

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        check(onboard(root, run), "Onboarding failed")
        cfg = json.loads((root / "config/config.json").read_text(encoding="utf-8"))
        check(cfg["event"]["capacity"] == 32 and cfg["runner"]["capacity"] == 48,
              "Draft not persisted")
        check(cfg["instance_name"] == "Demo instance" and cfg["ip"] == "192.0.2.10"
              and cfg["group"] == "test", "Identity not persisted")
        check(list(root.iterdir()) == [root / "config"] and
              {p.name for p in (root / "config").iterdir()} == {"config.json", "exposes.json"},
              "Pre-BOOT created runtime storage or misplaced config")
        first = local_run(root, "ls #SETUPS:menupanel:onboarding:menu\n"
                                "get $system.setup:initialized\n"
                                "set #SETUPS:menupanel:onboarding:dialog:event.json \"custom\"\n")
        check(first.returncode == 0, "First BOOT: " + first.stderr)
        check((root / "custom-state.sqlite").is_file() and
              (root / "custom-setups.sqlite").is_file(), "Selected paths ignored")
        check(first.stdout.splitlines()[1:] == ["['setup']", "True", "OK"],
              "Setup initialization")
        second = local_run(root, "get #SETUPS:menupanel:onboarding:dialog:event.json\n")
        check(second.returncode == 0 and second.stdout.splitlines()[1:] == ["custom"],
              "Normal BOOT overwrote persistent setup")


def test_onboarding_cancel_existing():
    import os
    from AIGMos import onboard
    if os.name != "posix":
        return

    class Renderer:
        def interact(self, kind, title, data):
            return None

    def run(views, bind, finished, start):
        bind(Renderer())
        check(start() is False, "Cancelled startup selected setup")
        panel = views.current.panel()
        panel.select("1")
        check(panel.select("e").value is None, "Cancelled draft")
        check(panel.select("c").value is False and not finished(), "Cancelled commit")
        return False

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        check(not onboard(root, run), "Cancelled onboarding succeeded")
        check(not list(root.iterdir()), "Cancelled onboarding wrote files")
        (root / "config").mkdir()
        config = root / "config/config.json"
        config.write_text("invalid", encoding="utf-8")
        rejects(lambda: onboard(root, run), "unprovisioned")
        check(config.read_text(encoding="utf-8") == "invalid", "Existing config replaced")
        result = local_run(root, "")
        check(result.returncode != 0 and "CONFIG_READ" in result.stderr,
              "Invalid configuration silently recovered")


def test_onboarding_publication():
    import os
    from system.lib.onboarding import configuration, publish
    if os.name != "posix":
        return
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        cfg = configuration(64, 64)
        exposes = {"boot_order": []}
        rejects(lambda: publish(root, cfg, exposes, lambda value, owner: False), "Invalid selected")
        check(not list(root.iterdir()), "Rejected config wrote files")
        publish(root, cfg, exposes, lambda value, owner: value == cfg and owner == exposes)
        before = (root / "config/config.json").read_bytes()
        owner_before = (root / "config/exposes.json").read_bytes()
        try:
            publish(root, configuration(1, 1), exposes, lambda value, owner: True)
        except FileExistsError:
            pass
        else:
            raise AssertionError("Configuration overwritten")
        check((root / "config/config.json").read_bytes() == before and
              (root / "config/exposes.json").read_bytes() == owner_before, "Existing config changed")
        check(len(list((root / "config").iterdir())) == 2, "Temporary config leaked")


def test_onboarding_full_config_validation():
    from AIGMos import _local_dependencies
    from system.lib.onboarding import configuration
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        cfg = configuration(32, 64)
        check(_local_dependencies(root, cfg, {"exposes": {"boot_order": []}}), "Full configuration rejected")
        for field, value in (("instance_name", ""), ("ip", "not-an-ip"),
                             ("group", "bad\nname")):
            invalid = dict(cfg)
            invalid[field] = value
            check(not _local_dependencies(root, invalid, {"exposes": {"boot_order": []}}), "Invalid identity accepted")
        legacy = {key: value for key, value in cfg.items()
                  if key not in ("instance_name", "ip", "group")}
        check(_local_dependencies(root, legacy, {"exposes": {"boot_order": []}}), "Legacy config rejected")
        alias = configuration(32, 64, state_path="same.sqlite", setups_path="same.sqlite")
        check(not _local_dependencies(root, alias, {"exposes": {"boot_order": []}}), "Aliased storage accepted")


def test_onboarding_start_menu():
    import os
    from AIGMos import onboard
    if os.name != "posix":
        return

    calls = []
    shown = []
    answers = iter([0, 0, 0, 0, 1, None])

    class Renderer:
        def interact(self, kind, title, data):
            shown.append(title)
            if kind == "select":
                check(data["options"] == ["Test all", "Setup"], "Startup menu")
            else:
                check(kind == "preview" and data["options"] == ["Back"], "Test report dialog")
                report = data["preview"][0]
                check(report[0] == ("PASS" if len(calls) == 1 else "FAIL / UNAVAILABLE"),
                      "Suite outcome not displayed")
                check(any(line.startswith("TOTAL ") for line in report), "Missing test summary")
            return next(answers)

    def fake_tests():
        calls.append("test all")
        passed = len(calls) == 1
        return passed, ["TOTAL 1 | OK %d | ERROR %d | 1.000 ms" %
                        (int(passed), int(not passed))]

    def run(views, bind, finished, start):
        bind(Renderer())
        check(start() is True, "Setup not reachable after tests")
        check(not finished(), "Tests committed configuration")
        check(start() is False, "Startup cancel not respected")
        return False

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        check(not onboard(root, run, fake_tests), "Tests unexpectedly installed instance")
        check(not list(root.iterdir()), "Test action created instance files")
    check(calls == ["test all", "test all"], "Test execution count")
    check(shown == ["AIGMos Onboarding", "Native test results",
                    "AIGMos Onboarding", "Native test results",
                    "AIGMos Onboarding", "AIGMos Onboarding"], "Startup did not reopen")


def test_local_cs_view_help():
    import os
    if os.name != "posix":
        return
    selected = selection(real_snapshot(), "CP", CS_VIEW_ROOTS)["selected"]
    check("system/view/cs_host.py" in selected and
          "system/view/engine.py" in selected, "Interactive source closure")
    check("system/library/commands/setup/test.py" not in selected, "Setup in runtime View")
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        local_config(root)
        result = local_run(root, "/help\n/help get\n")
        check(result.returncode == 0, "Help failed: " + result.stderr)
        check("get <address>" in result.stdout and "import.code" in result.stdout,
              "Selected commands not listed")
        check("setup.commit" not in result.stdout, "Unselected command listed")


def test_expose_share_session():
    from AIGMos import default_exposes, expose_options, expose_sharing, chat_expose_entry, local_site_sharing
    from system.library.expose.rest_http_cp import ShareSession, ShareableRESTBinding
    clock = [0]
    invite = ShareSession(lambda: clock[0])
    password = invite.take_password()
    check(invite.take_password() is None and type(invite.password_digest) is bytes,
          "Invitation retained as plaintext after issue")
    check(not invite.valid([]), "Unauthenticated share admitted")
    check(invite.redeem("wrong") is None, "Incorrect password admitted")
    token = invite.redeem(password)
    check(token is not None and invite.redeem(password) is None, "Password replay accepted")
    cookie = invite.cookie + "=" + token
    check(invite.valid([cookie]), "Valid session rejected")
    check(not invite.valid([cookie, cookie]), "Duplicate session cookie accepted")
    check(not invite.valid([invite.cookie + "=wrong"]), "Wrong session accepted")
    clock[0] = 28800
    check(not invite.valid([cookie]), "Expired session admitted")
    invite.close()
    check(not invite.valid([cookie]), "Closed session admitted")
    clock[0] = 0
    invite = ShareSession(lambda: clock[0])
    clock[0] = 600
    check(invite.redeem(invite.take_password()) is None, "Expired invitation admitted")
    clock[0] = 0
    invite = ShareSession(lambda: clock[0])
    password = invite.take_password()
    for _ in range(8):
        check(invite.redeem("wrong") is None, "Wrong password admitted")
    check(invite.redeem(password) is None, "Attempt ceiling bypassed")

    simple = local_site_sharing({})
    check(simple["lan"]["bind_ip"] == "0.0.0.0" and simple["lan"]["scheme"] == "http"
          and "127.0.0.1" in simple["lan"]["hosts"] and "public" not in simple,
          "Default LAN needs TLS or implicitly exposed PUBLIC")
    catalog = default_exposes()
    catalog["instances"][">chat"] = {
        "type": "webengine", "site": "#SITE:chat", "interactive": True,
        "bind_ip": "127.0.0.1", "port": 8886, "sharing": {
            "lan": {"bind_ip": "192.168.1.5", "host": "chat.example.test",
                    "certfile": "/nonexistent/cert.pem", "keyfile": "/nonexistent/key.pem"},
            "public": {"bind_ip": "192.168.1.5", "host": "chat.example.test",
                       "certfile": "/nonexistent/cert.pem", "keyfile": "/nonexistent/key.pem"}}}
    check(expose_options(catalog)[">chat"] == ("webengine", "127.0.0.1", 8886),
          "Owner sharing configuration changed default local bind")
    row = catalog["instances"][">chat"]["sharing"]
    row["public"]["public_ip"] = "1.2.3.4"
    selected = expose_sharing(row)
    check(selected["public"]["bind_ip"] == "0.0.0.0",
          "PUBLIC did not select all IPv4 interfaces")
    check(selected["public"]["public_ip"] == "1.2.3.4", "Advertised public IP lost")
    row["public"]["bind_ip"] = "0.0.0.0"
    check(expose_options(catalog)[">chat"][1] == "127.0.0.1",
          "PUBLIC setting changed the default local bind")
    check(chat_expose_entry("chat", None)["port"] == 80, "Chat default differs from WebEngine")
    existing = dict(catalog["instances"][">chat"])
    check(chat_expose_entry("chat", existing)["port"] == 8886, "Existing port changed implicitly")
    changed = chat_expose_entry("chat", existing, 80)
    check(changed["port"] == 80 and changed["sharing"] == existing["sharing"],
          "Explicit port change lost sharing settings")
    from system.library.expose.rest import from_cs
    from system.lib.contracts.errors import ErrorSystem
    def no_read(line):
        raise AssertionError("Listener setup invoked CS")
    mapping = from_cs("$", no_read, ErrorSystem())
    binding = ShareableRESTBinding(mapping, 8886, lambda: {}, selected)
    check(binding.declared_endpoint()["service"] == "rest" and
          all(row["service"] == "rest" for row in binding.declared_endpoint()["sharing_endpoints"].values()),
          "Interactive SITE listener misreported its REST transport")
    from system.view.cs_host import ConsoleSession
    panel = ConsoleSession(lambda _: None, lambda: None, "fixture")
    panel.expose_rows = [({"identity": ">chat", "status": "STOPPED",
                          "endpoint": binding.declared_endpoint()}, ("http://127.0.0.1:8886",))]
    panel.expose_key("V")
    panel.expose_key("V")
    lines = "\n".join(panel.expose_lines())
    check("0.0.0.0:8886" in lines and "Public IPv4: 1.2.3.4" in lines
          and "https://chat.example.test:8886" in lines and "http://127.0.0.1" not in lines,
          "Stopped PUBLIC preview did not project selected endpoint")
    binding.prepare_share("public")
    check(binding.declared_endpoint()["bind_ip"] == "0.0.0.0", "PUBLIC active bind selection")
    binding.close()
    binding.prepare_share("lan")
    try:
        try:
            binding.start()
        except (OSError, ValueError) as error:
            check("TLS certificate" in binding.startup_diagnostic(error), "TLS failure misdiagnosed")
        else:
            raise AssertionError("Missing TLS identity accepted")
        check(binding.endpoint() is None, "Failed TLS startup exposed a listener")
    finally:
        binding.close()
    check(binding.declared_endpoint()["visibility"] == "local", "Shared close did not reset visibility")
    row["lan"]["bind_ip"] = "0.0.0.0"
    rejects(lambda: expose_options(catalog), "explicit external IPv4 bind")

    # A real occupied port must diagnose socket bind rather than TLS.
    import socket
    with socket.socket() as reserve:
        reserve.bind(("127.0.0.1", 0))
        reserve.listen()
        occupied = reserve.getsockname()[1]
        conflict = ShareableRESTBinding(mapping, occupied, lambda: {},
            {"lan": {"bind_ip": "0.0.0.0", "scheme": "http", "hosts": ["127.0.0.1"]}})
        conflict.prepare_share("lan")
        try:
            conflict.start()
        except OSError as error:
            diagnostic = conflict.startup_diagnostic(error)
            check("HTTP 0.0.0.0:" + str(occupied) in diagnostic and "socket bind failed" in diagnostic
                  and "TLS" not in diagnostic, "HTTP bind failure misdiagnosed")
        else:
            raise AssertionError("Occupied listener was accepted")
        finally:
            conflict.close()


    # Exercise the actual HTTP gate independently of certificate provisioning.
    # This fixture is isolated loopback only; the public TLS layer is separate.
    import http.client
    import threading
    from http.server import HTTPServer
    from urllib.parse import urlencode
    from system.library.expose.rest_http_cp import _ShareHandler
    class Mapping:
        mode = "#"
        max_body_bytes = 1024
        def reject(self, status, code):
            return status, b"{}"
        def handle(self, method, path, body, content_type):
            return 200, b'"private"'
    server = HTTPServer(("127.0.0.1", 0), _ShareHandler)
    server.share = ShareSession()
    otp = server.share.take_password()
    server.mapping = Mapping()
    server.scheme = "https"
    server.visibility = "public"
    server.public_assets = {"/": ("text/html", b"private site")}
    host = "127.0.0.1:" + str(server.server_port)
    server.allowed_hosts = (host,)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    def request(method, path, headers=None, body=None):
        client = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=2)
        try:
            client.request(method, path, body=body, headers=headers or {})
            response = client.getresponse()
            return response.status, response.read(), response.getheader("Set-Cookie")
        finally:
            client.close()
    try:
        # Browser form navigation requires a same-origin referrer policy:
        # no-referrer would serialize even a valid form POST Origin as null.
        client = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=2)
        try:
            client.request("GET", "/")
            response = client.getresponse()
            check(response.getheader("Referrer-Policy") == "same-origin",
                  "Login response suppresses the browser's same-origin form Origin")
            response.read()
        finally:
            client.close()
        status, page, _ = request("GET", "/")
        check(status == 200 and b"One-time password" in page and b"private site" not in page,
              "Uninvited root did not present only the login form")
        status, page, _ = request("GET", "/", {"Host": "wrong.invalid"})
        check(status == 403 and b"EXPOSE_HOST" in page, "Host denial was not diagnosed")
        check(request("GET", "/rest/history")[0] == 401, "Uninvited history disclosed")
        headers = {"Content-Type": "application/x-www-form-urlencoded", "Origin": "https://" + host}
        payload = urlencode({"password": otp})
        check(request("POST", "/_expose/login", dict(headers, Origin="https://other.invalid"), payload)[0] == 403,
              "Cross-origin login admitted")
        check(request("POST", "/_expose/login", dict(headers, Origin="null"), payload)[0] == 403,
              "Opaque origin login admitted")
        status, _, cookie = request("POST", "/_expose/login", headers, payload)
        check(status == 303 and cookie and "Secure; HttpOnly; SameSite=Strict; Path=/" in cookie,
              "Invitation did not yield restricted browser cookie")
        check(request("POST", "/_expose/login", headers, payload)[0] == 401, "Password replay accepted")
        auth = {"Cookie": cookie.split(";", 1)[0]}
        check(request("GET", "/rest/history", auth)[1] == b'"private"', "Selected session rejected")
        check(request("GET", "/favicon.ico", auth)[0] == 404,
              "Missing SITE asset reached the REST action mapping")
        check(request("POST", "/rest/send", dict(auth, **{"Content-Type":"application/json"}), '"x"')[0] == 403,
              "POST without same-origin proof admitted")
        server.share.close()
        check(request("GET", "/rest/history", auth)[0] == 401, "Revoked session admitted")
        server.scheme = "http"
        server.visibility = "lan"
        server.share = ShareSession(secure=False)
        otp = server.share.take_password()
        status, _, cookie = request("POST", "/_expose/login",
                                    dict(headers, Origin="http://" + host),
                                    urlencode({"password": otp}))
        check(status == 303 and cookie and "Secure;" not in cookie and "HttpOnly;" in cookie,
              "LAN HTTP invitation did not yield usable session")
        auth = {"Cookie": cookie.split(";", 1)[0]}
        check(request("GET", "/rest/history", auth)[1] == b'"private"', "LAN session rejected")
        from system.library.expose.rest_http_cp import is_lan
        check(not is_lan("1.2.3.4") and is_lan("192.168.1.5") and is_lan("127.0.0.1"),
              "LAN peer filter failed")
    finally:
        server.shutdown()
        thread.join(timeout=2)
        server.server_close()



def test_expose_menu_ports():
    import os
    from AIGMos import onboard
    from system.lib.expose_ports import parse_socket_table, port_lines
    if os.name != "posix":
        return
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "tcp").write_text("header\n 0: 00000000:0016 00000000:0000 0A\n"
                                  " 1: 00000000:0050 00000000:0000 01\n", encoding="ascii")
        (root / "udp").write_text("header\n 0: 00000000:14E9 00000000:0000 07\n", encoding="ascii")
        report = port_lines(root)
        check(any("22" in line and "ssh" in line for line in report), "Known TCP port")
        check(not any("http" in line for line in report), "Non-listening TCP shown")
        check(any("5353" in line and "mdns" in line for line in report), "UDP port")
        check(any("Unavailable tables" in line for line in report), "Partial scan hidden")

    choices = iter([1, 0])
    titles = []
    class Renderer:
        def interact(self, kind, title, data):
            titles.append(title)
            if title == "Current ports":
                check(data["preview"][0] == ["fixture ports"], "Port report")
                return 0
            return next(choices)

    def run(views, bind, finished, start):
        bind(Renderer())
        check(start() is True, "Setup menu unavailable")
        panel = views.current.panel()
        panel.select("1")
        onboarding = views.current
        panel.select("x").require_success()
        check(views.handle == "|EXPOSE" and views.current is not onboarding,
              "Expose did not activate an independent View")
        expose = views.current
        tool = expose.panel()
        check(tool.root == "#SETUPS:menupanel:expose" and tool is not panel,
              "Expose MenuPanel binding")
        tool.select("1")
        tool.select("p").require_success()
        tool.select("o").require_success()
        tool.back()
        check(tool.at_root and views.back(), "Expose back")
        check(views.current is onboarding and views.current.panel() is panel
              and not panel.at_root, "Onboarding instance or selection lost")
        panel.select("x").require_success()
        check(views.current is expose and views.current.panel() is tool,
              "Expose instance recreated")
        check(views.back(), "Expose return failed")
        check(not finished(), "Expose menu wrote config")
        return False

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        check(not onboard(root, run, port_reader=lambda: ["fixture ports"]), "Unexpected commit")
        check(not list(root.iterdir()), "Expose menu wrote files")
    check(titles == ["AIGMos Onboarding", "Current ports", "Expose boot order"],
          "Unexpected nested menu dialog")


def test_local_native_test_command():
    import os
    if os.name != "posix":
        return
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        local_config(root)
        result = local_run(root, "set $system:keep 42\n/help test\n"
                                 "test input\ntest cs\nget $system:keep\n")
        check(result.returncode == 0, "Native runtime test: " + result.stderr)
        check("test <all|group>" in result.stdout, "Native test help missing")
        check("HC.INPUT.gateway | OK |" in result.stdout and
              "TOTAL 1 | OK 1 | ERROR 0" in result.stdout,
              "INPUT suite not executed through runtime CS")
        check("CS.native_group_aliases | OK |" in result.stdout,
              "CS suite not executed through runtime CS")
        check(result.stdout.splitlines()[-1] == "42", "Live STATE changed")
        bad = local_run(root, "test missing\nget $system:keep\n")
        check(bad.returncode == 1 and "TEST_GROUP" in bad.stderr and
              bad.stdout.splitlines()[-1] == "42", "Invalid group did not fail closed")


def test_static_html():
    import os
    import socket
    import http.client
    from AIGMos import build
    from system.library.expose.static_html import options
    if os.name != "posix":
        return
    check(options({"static": {}}) == ("127.0.0.1", 80), "Static default port")
    from system.library.expose.static_html import instance_options
    from system.lib.expose_ports import endpoint_urls, local_ipv4
    catalog = {"instances": {">front": {"type": "static", "port": 80, "bind_ip": "0.0.0.0"},
                             ">second": {"type": "static", "port": 8886}}, "boot_order": [">front"]}
    check(instance_options(catalog) == {">front": ("0.0.0.0", 80),
                                        ">second": ("127.0.0.1", 8886)}, "Multiple instances")
    rejects(lambda: instance_options({"instances": {">front": {"type": "arbitrary"}}}),
            "Unselected Expose instance")
    rejects(lambda: instance_options(dict(catalog, boot_order=[">missing"])), "Invalid Expose boot order")
    check(endpoint_urls({"scheme": "http", "bind_ip": "0.0.0.0", "port": 80},
                        ("192.168.0.18", "127.0.0.1")) ==
          ("http://192.168.0.18", "http://127.0.0.1"), "Wildcard endpoint projection")
    check(endpoint_urls({"scheme": "https", "bind_ip": "127.0.0.1", "port": 8885},
                        ("192.168.0.18",)) == ("https://127.0.0.1:8885",), "Specific bind projection")
    with tempfile.TemporaryDirectory() as directory:
        fib = Path(directory) / "fib_trie"
        fib.write_text(" |-- 192.168.0.18\n    /32 host LOCAL\n |-- 192.168.0.255\n    /32 link BROADCAST\n")
        check(local_ipv4(fib) == ("192.168.0.18",), "Local route inventory")
    snap = real_snapshot()
    selected = selection(snap, "CP", LOCAL_CP_ROOTS + STATIC_CP_ROOTS)
    check("system/library/expose/static_html.py" in selected["selected"], "Static closure")
    rejects(lambda: selection(snap, "MP", ROOTS + STATIC_CP_ROOTS), "Incompatible target")
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        public = root / "library/statichtml"
        public.mkdir(parents=True)
        page = b"<!doctype html><link rel=stylesheet href=style.css>Static"
        (public / "index.html").write_bytes(page)
        (public / "style.css").write_bytes(b"body { color: red; }")
        (public / "empty").mkdir()
        (public / "escape").symlink_to(root / "config/config.json")
        with socket.socket() as reserve:
            reserve.bind(("127.0.0.1", 0))
            port = reserve.getsockname()[1]
        local_config(root)
        import json
        (root / "config/exposes.json").write_text(json.dumps(
            {"static": {"port": port}, "boot_order": []}), encoding="utf-8")
        boot = build(root, test_enabled=False)
        identity = ">static:" + str(port)
        try:
            boot.start()
            check(boot.execute("expose.status").value[0]["status"] == "STOPPED",
                  "Explicit stopped selection started")
            boot.execute("expose.start " + identity).require_success()
            row = boot.execute("expose.status").require_success().value[0]
            check(row["identity"] == identity and row["status"] == "RUNNING"
                  and row["endpoint"]["port"] == port and row["started_at"],
                  "Static not registered in actual Expose")

            def request(path, method="GET"):
                client = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
                try:
                    client.request(method, path)
                    response = client.getresponse()
                    return response.status, response.read()
                finally:
                    client.close()

            check(request("/") == (200, page), "HTML modified")
            check(request("/style.css?v=1") == (200, b"body { color: red; }"), "Asset failed")
            check(request("/", "HEAD") == (200, b""), "HEAD body")
            for path in ("/../config/config.json", "/%2e%2e/config/config.json",
                         "/escape", "/empty/", "/missing"):
                check(request(path)[0] in (403, 404), "Public boundary escaped: " + path)
            check(request("/", "POST")[0] == 405, "Write request accepted")
            (public / "index.html").write_bytes(b"changed")
            check(request("/") == (200, b"changed"), "Static content cached or transformed")
            boot.execute("expose.stop " + identity).require_success()
            check(boot.execute("expose.status").value[0]["status"] == "STOPPED", "Stop failed")
            with socket.socket() as probe:
                probe.settimeout(0.5)
                check(probe.connect_ex(("127.0.0.1", port)) != 0, "Listener leaked")
            boot.execute("expose.start " + identity).require_success()
            check(request("/") == (200, b"changed"), "Restart failed")
        finally:
            boot.close()
        with socket.socket() as probe:
            probe.settimeout(0.5)
            check(probe.connect_ex(("127.0.0.1", port)) != 0, "BOOT cleanup leaked listener")


def test_local_rest_and_boot_script():
    import json
    import socket
    from AIGMos import build, expose_options
    for mode in ("$", "#"):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            def config(value):
                value["exp"] = {"source": "lib", "path": "library/expressions"}
                value["state"]["bindings"].pop("#SETUPS")
                value["state"]["structured"] = mode == "#"
                if mode == "#":
                    value["state"]["bindings"]["#REST"] = {
                        "adapter": "sqlite", "config": {"path": "rest.db"}}
            local_config(root, config)
            expressions = root / "library/expressions/REST"
            expressions.mkdir(parents=True)
            (expressions / "value.json").write_text(json.dumps("get $boot:value"), encoding="utf-8")
            (expressions / "write.json").write_text(json.dumps("get #REST:write"), encoding="utf-8")
            (expressions / "forbidden.json").write_text(json.dumps("set $boot:value 99"), encoding="utf-8")
            with socket.socket() as reserve:
                reserve.bind(("127.0.0.1", 0))
                port = reserve.getsockname()[1]
            row = {"type": "rest", "mode": mode, "port": port}
            owners = {"instances": {">rest": row}, "boot_order": [">rest"]}
            (root / "config/exposes.json").write_text(json.dumps(owners), encoding="utf-8")
            # An explicitly started service is not started twice by boot_order.
            (root / "boot.cs").write_text(
                "set $boot:value 7\nexpose.start >rest\nget ?REST:value\n",
                encoding="utf-8")
            output = []
            boot = build(root, test_enabled=False)
            try:
                boot.start(script_output=output.append)
                check(output == ["OK", "OK", 7], "Boot result presentation")
                row = boot.execute("expose.status").require_success().value[0]
                check(row["status"] == "RUNNING" and row["endpoint"]["mode"] == mode,
                      "REST selection/lifecycle")
                mapping = boot._expose.bindings[">rest"]._mapping
                check(mapping.handle("GET", "/rest/value") == (200, b"7"), "EXP GET")
                check(mapping.handle("GET", "/rest/forbidden")[0] == 500,
                      "REST expression admitted a write")
                check(boot.execute("get $boot:value").value == 7, "Expression changed STATE")
                result = mapping.handle("POST", "/rest/write", b'{"value":8}', "application/json")
                if mode == "#":
                    check(result == (200, b'{"value":8}'), "Structured REST mapping")
                    check(boot.execute("get #REST:write").value == {"value": 8}, "REST write owner")
                else:
                    check(result[0] == 405, "Dollar REST admitted POST")
            finally:
                boot.close()
            rejects(lambda: expose_options({"instances": {">rest": {
                "type": "rest", "mode": mode, "port": port, "bind_ip": "0.0.0.0"}},
                "boot_order": []}), "Local REST requires loopback")


def test_metamodule_rest_bindings():
    import json
    import shutil
    import socket
    from AIGMos import build, SOURCE_ROOT, expose_options
    from system.lib.onboarding import (configuration, import_system_library,
        provision_user_libraries, base_library_bindings)
    from system.lib.contracts.errors import Error
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        import_system_library(root, SOURCE_ROOT)
        provision_user_libraries(root)
        cfg = configuration(32, 32)
        cfg["state"]["bindings"].update(base_library_bindings())
        for symbol, filename in (("#REST", "rest.sqlite"), ("#MM", "mm.sqlite"), ("#SITE", "site.sqlite")):
            cfg["state"]["bindings"][symbol] = {"adapter": "sqlite", "config": {"path": filename}}
        cfg["exp"] = {"source": "lib", "path": "library/expressions"}
        exp_root = root / "library/expressions"
        exp_root.mkdir(exist_ok=True)
        (root / "config").mkdir()
        (root / "config/config.json").write_text(json.dumps(cfg), encoding="utf-8")
        with socket.socket() as reserve, socket.socket() as reserve_editor, socket.socket() as reserve_routine, socket.socket() as reserve_prompt:
            reserve.bind(("127.0.0.1", 0))
            reserve_editor.bind(("127.0.0.1", 0))
            reserve_routine.bind(("127.0.0.1", 0))
            port, editor_port = reserve.getsockname()[1], reserve_editor.getsockname()[1]
            routine_port = reserve_routine.getsockname()[1]
            reserve_prompt.bind(("127.0.0.1", 0))
            prompt_port = reserve_prompt.getsockname()[1]
        row = {"type": "rest", "mode": "#", "port": port, "rest_modules": ["rest_demo", "scoped_demo"],
               "site": "#SITE:scoped_demo"}
        editor_row = {"type":"rest", "mode":"#", "port":editor_port,
                      "rest_modules":["symbol_editor"], "site":"#SITE:symbol_editor"}
        routine_row = {"type":"rest", "mode":"#", "port":routine_port,
                       "rest_modules":["routine_editor"], "site":"#SITE:routine_editor"}
        prompt_row = {"type":"rest", "mode":"#", "port":prompt_port,
                      "rest_modules":["prompt_editor"], "site":"#SITE:prompt_editor"}
        owner = {"instances": {">rest": row, ">editor": editor_row, ">routine": routine_row,
                               ">prompt": prompt_row}, "boot_order": []}
        (root / "config/exposes.json").write_text(json.dumps(owner), encoding="utf-8")
        rejects(lambda: expose_options({"instances": {">rest": dict(row, post_events={})},
                                         "boot_order": []}), "Select package REST events")
        package = root / "library/metamodules/rest_demo"
        for folder in ("views", "routines"):
            (package / folder).mkdir(parents=True)
        (package / "views/view.tmpl").write_text(
            (SOURCE_ROOT / "library/metamodules/routine_editor/views/view.tmpl").read_text(),
            encoding="utf-8")
        plan = {"module": "rest_demo", "version": 2, "routines": {}, "prompts": [],
                "events": {}, "runners": {}, "views": ["view.tmpl"], "components": []}
        manifest = package / "install.json"
        manifest.write_text(json.dumps(plan), encoding="utf-8")
        routine_source = package / "routines/replace.cs"
        routine_source.write_text("cp #REST:rest_demo:replace $rest_demo:result\n", encoding="utf-8")
        operations = {"open": "get $rest_demo:result",
                      "save": "cp #REST:rest_demo:save $rest_demo:result",
                      "replace": "run &MM.rest_demo.replace"}
        resources = {"save": ["$rest_demo:result"], "replace": ["$rest_demo:result"]}
        full = dict(plan, routines={"&MM.rest_demo.replace": "routines/replace.cs"},
                    rest_operations=operations, rest_resources=resources)
        editor_package = root / "library/metamodules/symbol_editor"
        if not editor_package.exists():
            shutil.copytree(SOURCE_ROOT / "library/metamodules/symbol_editor", editor_package)
        routine_package = root / "library/metamodules/routine_editor"
        if not routine_package.exists():
            shutil.copytree(SOURCE_ROOT / "library/metamodules/routine_editor", routine_package)
        prompt_package = root / "library/metamodules/prompt_editor"
        if not prompt_package.exists():
            shutil.copytree(SOURCE_ROOT / "library/metamodules/prompt_editor", prompt_package)
        scoped = root / "library/metamodules/scoped_demo"
        (scoped / "views").mkdir(parents=True)
        (scoped / "views/index.tmpl").write_text(
            '<layout id="scoped_demo" title="Scoped symbols"><row><symboleditor id="edit" symbol="$scoped_demo:data" '
            'read="/rest/scoped_demo/list" save="/rest/scoped_demo/save" delete="/rest/scoped_demo/delete" '
            'receipts="/rest/scoped_demo/refresh">'
            '</row><row><symbolviewer id="view" symbol="$scoped_demo:data" '
            'read="/rest/scoped_demo/list"></row></layout>', encoding="utf-8")
        scoped_manifest = scoped / "install.json"
        scoped_plan = dict(plan, module="scoped_demo", views=["index.tmpl"], site="scoped_demo",
            rest_operations={"list": "ls $scoped_demo:data --snapshot",
                             "refresh": "ls %scoped_demo --receipts",
                             "save": "cp --selected #REST:scoped_demo:save",
                             "delete": "delete --selected #REST:scoped_demo:delete"},
            rest_resources={"save": {"scopes": ["$scoped_demo:data"]},
                            "delete": {"scopes": ["$scoped_demo:data"]}})
        scoped_manifest.write_text(json.dumps(scoped_plan), encoding="utf-8")
        boot = build(root, test_enabled=False)
        try:
            boot.start()
            call = boot.execute
            def advance_rest_event(label):
                for _ in range(runner_round_steps(boot, 5)):
                    check(not isinstance(boot.step(), Error), label)
            check(call("expose.start >rest").is_failure(), "Uninstalled REST package admitted")
            call("install metamodule rest_demo").require_success()
            manifest.write_text(json.dumps(full), encoding="utf-8")
            check(call("install metamodule rest_demo").is_failure(), "Implicit binding migration admitted")
            # Validate the actual GET effect and POST target declarations before any publication.
            manifest.write_text(json.dumps(dict(full, rest_operations=dict(operations, open="set $rest_demo:result 0"))),
                                encoding="utf-8")
            check(call("install metamodule rest_demo composition").is_failure(), "Write expression admitted")
            check(not (exp_root / "REST/rest_demo/open.json").exists(), "Partial expression publication")
            check(call("get &MM.rest_demo.replace").is_failure(), "Partial routine publication")
            check(call("get #MM.rest_demo:operations").is_failure(), "Partial map publication")
            manifest.write_text(json.dumps(dict(full, rest_resources={"save": ["$other"], "replace": ["$rest_demo:result"]})),
                                encoding="utf-8")
            check(call("install metamodule rest_demo composition").is_failure(), "Undeclared mutation target admitted")
            manifest.write_text(json.dumps(dict(full, rest_resources={"save": ["$rest_demo:result"]})),
                                encoding="utf-8")
            check(call("install metamodule rest_demo composition").is_failure(), "Missing routine resource admitted")
            manifest.write_text(json.dumps(dict(full, rest_operations={"open": {"native": ["$rest_demo:result"]}},
                                                 rest_resources={})), encoding="utf-8")
            check(call("install metamodule rest_demo composition").is_failure(), "Legacy REST compiler admitted")
            manifest.write_text(json.dumps(full), encoding="utf-8")
            call("install metamodule rest_demo composition").require_success()
            call("install metamodule rest_demo").require_success()
            installed = call("get $system.install:modules").require_success().value
            check(call("get #MM.rest_demo:operations").require_success().value == operations,
                  "Authoritative REST operation map missing")
            call("set $install_guard_fixture {}").require_success()
            for ref in ("$system.install:modules", "$system.install:modules:rest_demo",
                        "#MM.rest_demo:operations", "#MM.iam.rest_demo:operations:save"):
                for line in ("set " + ref + " {}", "cp $install_guard_fixture " + ref,
                             "delete " + ref):
                    rejected = call(line)
                    check(rejected.is_failure() and rejected.error.record["code"] == "INSTALL_DEFINITION",
                          "Metadata owner bypass: " + line)
            check(call("get $system.install:modules").require_success().value == installed,
                  "Generic command rewrote installed registry")
            for invalid in (
                    dict(scoped_plan, rest_resources={"save": {"scopes": ["$", "$scoped_demo:data"]},
                         "delete": {"scopes": ["$scoped_demo:data"]}}),
                    dict(scoped_plan, rest_operations={"save": "cp --selected #REST:other:save",
                         "delete": "delete --selected #REST:scoped_demo:delete"})):
                scoped_manifest.write_text(json.dumps(invalid), encoding="utf-8")
                check(call("install metamodule scoped_demo").is_failure(), "Invalid dynamic scope admitted")
            scoped_manifest.write_text(json.dumps(scoped_plan), encoding="utf-8")
            call("install metamodule scoped_demo").require_success()
            call("run.start scoped_demo:rest_save").require_success()
            call("run.start scoped_demo:rest_delete").require_success()
            call("run.start rest_demo:rest_save").require_success()
            call("run.start rest_demo:rest_replace").require_success()
            call("expose.start >rest").require_success()
            binding = boot._expose.bindings[">rest"]
            mapping = binding._mapping
            assets = binding._server.public_assets
            projected = assets["/lib/webengine/site-data.js"][1]
            check(b"symboleditor" in projected and b"symbolviewer" in projected
                  and b"/rest/scoped_demo/list" in projected and b"/rest/scoped_demo/save" in projected,
                  "Named scoped REST editor and viewer not projected")
            javascript = assets["/lib/webengine/site-projectors.js"][1]
            check(b"const namespace=['#','$','&'].includes(root)" in javascript
                  and javascript.count(b"function mountSymbolProjection(") == 1,
                  "Symbol projector source truncated or duplicated")
            call("set $rest_demo:result 0").require_success()
            payload = b'{"value":"set $unrelated 9"}'
            check(mapping.handle("POST", "/rest/rest_demo/open", b"0", "application/json")[0] == 404,
                  "Read operation accepted a write")
            check(mapping.handle("POST", "/rest/rest_demo/unknown", b"0", "application/json")[0] == 404,
                  "Unregistered operation admitted")
            check(call("get #REST:rest_demo:unknown").is_failure(), "Unregistered operation wrote STATE")
            check(mapping.handle("GET", "/rest/rest_demo/save")[0] == 404,
                  "Write operation accepted a read")
            check(mapping.handle("POST", "/rest/rest_demo/save", payload, "application/json") == (204, b""),
                  "Reserved save event not admitted")
            check(mapping.handle("POST", "/rest/rest_demo/replace", b"2", "application/json")[0] == 409,
                  "Same resource through another operation was not BUSY")
            check(mapping.handle("POST", "/rest/rest_demo/save", b"3", "application/json")[0] == 409,
                  "Same input slot not reserved")
            check(call("get #REST:rest_demo:replace").is_failure(), "Conflicting operation wrote input")
            check(call("get #REST:rest_demo:save").value == json.loads(payload), "Accepted input overwritten")
            check(call("get $rest_demo:result").value == 0, "Admission executed before TER")
            for line in ("set #REST:rest_demo:save 3", "set $rest_demo:result 3",
                         "cp $install_guard_fixture #REST:rest_demo:save",
                         "delete $rest_demo:result"):
                denied = call(line)
                check(denied.is_failure() and denied.error.record["code"] == "TER_RESOURCE_BUSY",
                      "Ordinary CS bypassed reserved mutation: " + line)
            call("set $free_fixture 1").require_success()
            check(call("get #REST:rest_demo:save").value == json.loads(payload)
                  and call("get $rest_demo:result").value == 0, "Held resources changed")
            advance_rest_event("Reserved save failed")
            check(mapping.handle("GET", "/rest/rest_demo/open") == (200, payload),
                  "Map GET did not resolve through EXP")
            projection = exp_root / "REST/rest_demo/open.json"
            original = projection.read_bytes()
            projection.write_text(json.dumps("get $different"), encoding="utf-8")
            check(mapping.handle("GET", "/rest/rest_demo/open")[0] == 500,
                  "Changed EXP projection became a second operation authority")
            projection.write_bytes(original)
            check(call("get $unrelated").is_failure(), "HTTP payload executed as command")
            check(call("set &MM.rest_demo.rest_save " + json.dumps(["set $unrelated 9"])).is_failure(),
                  "REST operation projection silently overridden")
            check(mapping.handle("POST", "/rest/rest_demo/replace", b"2", "application/json") == (204, b""),
                  "Owned routine operation not admitted after release")
            advance_rest_event("Owned routine operation failed")
            check(mapping.handle("GET", "/rest/rest_demo/open") == (200, b"2"),
                  "Owned routine operation did not execute")
            # A dynamically reached routine still cannot write an undeclared
            # canonical resource. The existing runner releases on hard fail.
            call("set &MM.rest_demo.replace " + json.dumps(["set $free_fixture 99"])).require_success()
            check(mapping.handle("POST", "/rest/rest_demo/replace", b"4", "application/json")[0] == 204,
                  "Operation admission failed")
            failures = []
            for _ in range(runner_round_steps(boot, 5)):
                outcome = boot.step()
                if isinstance(outcome, Error):
                    failures.append(outcome.record["code"])
            check(failures == ["TER_RESOURCE_SCOPE"] and call("get $free_fixture").value == 1,
                  "Undeclared nested write was not stopped")
            call("set &MM.rest_demo.replace " + json.dumps(["cp #REST:rest_demo:replace $rest_demo:result"])).require_success()
            check(mapping.handle("POST", "/rest/rest_demo/replace", b"2", "application/json")[0] == 204,
                  "Hard fail leaked reserved resources")
            advance_rest_event("Restored owned routine operation failed")
            # Same REST map and TER lease owner, request selects a concrete
            # target instead of a fixed manifest target. No client CS.
            receipt_serial = 0
            def next_receipt():
                nonlocal receipt_serial
                receipt_serial += 1
                return format(receipt_serial, "032x")
            def scoped_post(op, data):
                if "receipt" not in data:
                    data = dict(data, receipt=next_receipt())
                return mapping.handle("POST", "/rest/scoped_demo/" + op,
                                      json.dumps(data).encode(), "application/json")[0]
            def receipts(binding=mapping, module="scoped_demo"):
                status, body = binding.handle("GET", "/rest/" + module + "/refresh")
                check(status == 200, "Receipt EXP failed")
                return {row["id"]: row for row in json.loads(body)}
            one, two = "$scoped_demo:data:one", "$scoped_demo:data:two"
            call("set " + two + " 17").require_success()
            call("set $scoped_demo:database 42").require_success()
            status, body = mapping.handle("GET", "/rest/scoped_demo/list")
            check(status == 200 and json.loads(body) == [{"target":two,"present":True,"expected":17}],
                  "Named scoped projection leaked a sibling or lost a typed value")
            check(mapping.handle("GET", "/rest/scoped_demo/list/other")[0] == 404,
                  "Scoped list admitted an undeclared GET route")
            check(call("ls $ --snapshot").is_failure(), "Bare snapshot scope admitted")
            def snapshot(ref):
                return call("get " + ref + " --snapshot").require_success().value
            def save_req(ref, value):
                return dict(snapshot(ref), target=ref, value=value, receipt=next_receipt())
            def delete_req(ref):
                return dict(snapshot(ref), target=ref, receipt=next_receipt())
            check(snapshot(one) == {"present":False,"expected":None}, "Missing snapshot incorrect")
            absent = {"present":False, "expected":None}
            for bad in (dict(absent, target="$scoped_demo:database", value=1),
                        dict(absent, target="$other", value=1),
                        dict(absent, target="$scoped_demo:data:one\nset $other", value=1),
                        dict(absent, target=one, value=1, command="set $other 8"),
                        {"target":one, "value":1},
                        dict(absent, target=one, value=1, present=0),
                        dict(absent, target=one, value=1, expected=8)):
                check(scoped_post("save", bad) == 400, "Unadmitted target/request accepted")
            check(mapping.handle("POST", "/rest/scoped_demo/save",
                  json.dumps(dict(absent, target=one, value=1)).encode(), "application/json")[0] == 400,
                  "Missing correlation admitted")
            check(scoped_post("save", dict(absent, target=one, value=1, receipt="bad")) == 400,
                  "Malformed correlation admitted")
            stale = dict(absent, target=two, value=2, receipt=next_receipt())
            result = mapping.handle("POST", "/rest/scoped_demo/save",
                                    json.dumps(stale).encode(), "application/json")
            check(result[0] == 409 and json.loads(result[1])["error"]["code"] == "STATE_CHANGED",
                  "Stale draft not rejected by reservation admission")
            check(call("get #REST:scoped_demo:save").is_failure(), "Rejected scope/draft published input")
            check(not receipts(), "Rejected draft created a receipt")
            saving = save_req(one, {"text":"set $other 8"})
            check(scoped_post("save", saving) == 204, "Scoped save admission failed after stale draft")
            check(receipts()[saving["receipt"]]["status"] == "pending", "Admission claimed completion")
            duplicate = mapping.handle("POST", "/rest/scoped_demo/save",
                                       json.dumps(saving).encode(), "application/json")
            check(duplicate[0] == 409 and json.loads(duplicate[1])["error"]["code"] == "TER_RECEIPT_EXISTS",
                  "Duplicate receipt admitted")
            check(scoped_post("delete", {"target":one,"present":True,"expected":None}) == 409,
                  "Scoped resource overlap not BUSY")
            check(scoped_post("save", save_req(two, 2)) == 409, "Shared scoped input not BUSY")
            deleting = delete_req(two)
            check(scoped_post("delete", deleting) == 204, "Independent selected resource blocked")
            check(receipts()[deleting["receipt"]]["status"] == "pending", "Premature delete completion")
            check(call("set " + one + " 9").error.record["code"] == "TER_RESOURCE_BUSY",
                  "Direct CS overwrote selected target")
            check(call("get " + two).value == 17, "Scoped admission executed before TER")
            advance_rest_event("Scoped operations failed")
            check(receipts()[saving["receipt"]]["status"] == "ok"
                  and receipts()[deleting["receipt"]]["status"] == "ok", "Actual TER completion missing")
            check(call("get " + one).value == {"text":"set $other 8"}
                  and call("get " + two).is_failure(), "Scoped native mutation did not complete")
            status, body = mapping.handle("GET", "/rest/scoped_demo/list")
            check(status == 200 and json.loads(body) == [
                  {"target":one,"present":True,"expected":{"text":"set $other 8"}}],
                  "Scoped GET did not project latest committed STATE")
            check(scoped_post("delete", delete_req(one)) == 204, "Scoped lease did not release")
            advance_rest_event("Scoped delete failed")
            check(call("get " + one).is_failure() and call("get $other").is_failure(),
                  "Scoped delete/payload isolation failed")
            # Missing and stored null are distinct, and nested comparisons
            # are typed. A stale mutation must not change its target or input.
            call("set " + one + " null").require_success()
            check(snapshot(one) == {"present":True,"expected":None}, "Stored null lost presence")
            check(scoped_post("save", dict(absent, target=one, value=8)) == 409,
                  "Absent draft overwrote stored null")
            call("set " + one + " " + json.dumps({"nested":[True]})).require_success()
            check(scoped_post("save", {"target":one,"present":True,"expected":{"nested":[1]},"value":8}) == 409,
                  "Typed nested snapshot comparison collapsed bool/int")
            req = save_req(one, ["next"])
            call("set $selected_fixture " + json.dumps(req)).require_success()
            call("set " + one + " 42").require_success()
            rejected = call("cp --selected $selected_fixture")
            check(rejected.is_failure() and rejected.error.record["code"] == "STATE_CHANGED",
                  "Direct selected CS bypassed snapshot comparison")
            check(call("get " + one).value == 42, "Stale selected CS mutated after rejection")
            check(scoped_post("save", save_req(one, None)) == 204, "Fresh selected save was rejected")
            advance_rest_event("Fresh selected save failed")
            check(snapshot(one) == {"present":True,"expected":None}, "Fresh selected save failed")
            check(scoped_post("delete", delete_req(one)) == 204, "Null selected delete was rejected")
            advance_rest_event("Null selected delete failed")
            # Actual production package: one local REST SITE, one operation
            # map and three root presentations. Inventory contains no values.
            call("install metamodule symbol_editor").require_success()
            call("run.start symbol_editor:rest_save").require_success()
            call("run.start symbol_editor:rest_delete").require_success()
            call("expose.start >editor").require_success()
            editor = boot._expose.bindings[">editor"]
            ui = editor._server.public_assets
            check(all(path in ui for path in ("/", "/flat", "/arrays")),
                  "Symbol Editor root pages not published")
            check(b"/rest/symbol_editor/open" in ui["/lib/webengine/site-data.js"][1],
                  "Exact root read not selected")
            root_map = editor._mapping
            call("set $symbol_fixture 1").require_success()
            call("set &symbol_fixture [1,2]").require_success()
            status, body = root_map.handle("GET", "/rest/symbol_editor/list")
            inventory = {row["name"]: row for row in json.loads(body)}
            check(status == 200 and inventory["$symbol_fixture"] == {"name":"$symbol_fixture","read_only":False}
                  and inventory["$system.install:modules"]["read_only"]
                  and inventory["&MM.symbol_editor.rest_save"]["read_only"],
                  "Shared generic inventory missing or protected owner editable")
            def item(ref):
                return "/rest/symbol_editor/open/item-" + ref.encode("ascii").hex()
            for ref, expected in (("$symbol_fixture", 1), ("&symbol_fixture", [1,2])):
                status, body = root_map.handle("GET", item(ref))
                check(status == 200 and json.loads(body) == {"present":True,"expected":expected},
                      "Exact selected root snapshot missing")
            check(root_map.handle("GET", "/rest/symbol_editor/open")[0] == 404
                  and root_map.handle("GET", item("$symbol_fixture") + "/extra")[0] == 404
                  and root_map.handle("GET", item("$symbol_fixture\nset $other 1"))[0] == 404,
                  "Unselected open or injected target admitted")
            for ref in ("$system.install:modules", "#MM.symbol_editor:operations",
                        "&MM.symbol_editor.rest_save", "$bot:input", "#ROLE:system:jeeves"):
                bad = {"target":ref,"present":False,"expected":None,"value":[],
                       "receipt":next_receipt()}
                check(root_map.handle("POST", "/rest/symbol_editor/save", json.dumps(bad).encode(),
                                      "application/json")[0] == 400, "Protected owner admitted: " + ref)
            check(call("get #REST:symbol_editor:save").is_failure(), "Rejected generic write published input")
            req = save_req("$symbol_fixture", 7)
            check(root_map.handle("POST", "/rest/symbol_editor/save", json.dumps(req).encode(),
                                  "application/json")[0] == 204, "Generic root write not admitted")
            advance_rest_event("Generic root mutation failed")
            check(receipts(root_map, "symbol_editor")[req["receipt"]]["status"] == "ok",
                  "symbol_editor execution receipt not completed")
            check(call("get $symbol_fixture").value == 7, "Generic root mutation did not complete")
            # Independently installed Routine Editor: exact name inventory and
            # canonical CS arrays, not an editor-owned routine representation.
            call("install metamodule routine_editor").require_success()
            call("run.start routine_editor:rest_save").require_success()
            call("run.start routine_editor:rest_delete").require_success()
            call("expose.start >routine").require_success()
            routine = boot._expose.bindings[">routine"]
            routine_ui = routine._server.public_assets
            check("/" in routine_ui and "/library" in routine_ui
                  and b'"format":"commands"' in routine_ui["/lib/webengine/site-data.js"][1].replace(b'\\\"', b'"'),
                  "Routine Editor standalone command presentation missing")
            routine_map = routine._mapping
            active = "&MM.routine_editor.fixture"
            call('set ' + active + ' ["get $symbol_fixture"]').require_success()
            status, body = routine_map.handle("GET", "/rest/routine_editor/list")
            rows = {row["name"]: row for row in json.loads(body)}
            check(status == 200 and rows[active] == {"name": active, "read_only": False}
                  and rows["&MM.routine_editor.rest_save"]["read_only"]
                  and "&symbol_fixture" not in rows, "Incorrect routine owner inventory")
            def routine_item(ref):
                return "/rest/routine_editor/open/item-" + ref.encode("ascii").hex()
            status, body = routine_map.handle("GET", routine_item(active))
            check(status == 200 and json.loads(body) ==
                  {"present": True, "expected": ["get $symbol_fixture"]}, "Routine array snapshot")
            check(routine_map.handle("GET", routine_item("&symbol_fixture"))[0] == 404,
                  "Non-routine selected read admitted")
            call('set #R:routine_editor_fixture ["get $symbol_fixture"]').require_success()
            status, body = routine_map.handle("GET", "/rest/routine_editor/browse")
            check(status == 200 and any(row == {"name":"#R:routine_editor_fixture", "read_only":True}
                  for row in json.loads(body)), "Routine library read-only inventory")
            status, body = routine_map.handle("GET", routine_item("#R:routine_editor_fixture"))
            check(status == 200 and json.loads(body)["expected"] == ["get $symbol_fixture"],
                  "Routine library exact source read")
            req = save_req(active, ["get $symbol_fixture", "get $scoped_demo:data"])
            check(routine_map.handle("POST", "/rest/routine_editor/save", json.dumps(req).encode(),
                                    "application/json")[0] == 204, "Routine edit admission failed")
            advance_rest_event("Routine edit failed")
            check(receipts(routine_map, "routine_editor")[req["receipt"]]["status"] == "ok",
                  "routine_editor execution receipt not completed")
            check(call("get " + active).value == req["value"], "Routine editor did not publish actual STATE array")
            bad = {"target":"#R:routine_editor_fixture", "present":True, "expected":["get $symbol_fixture"],
                   "value":[], "receipt":next_receipt()}
            check(routine_map.handle("POST", "/rest/routine_editor/save", json.dumps(bad).encode(),
                                    "application/json")[0] == 400, "Library write admitted through active editor")
            # Prompt Editor reuses the same exact snapshot and receipt path.
            call("install metamodule prompt_editor").require_success()
            call("run.start prompt_editor:rest_save").require_success()
            call("run.start prompt_editor:rest_delete").require_success()
            call("expose.start >prompt").require_success()
            prompt = boot._expose.bindings[">prompt"]
            prompt_map = prompt._mapping
            prompt_ref = "#P:editor_fixture"
            system_ref = "#P:system:coder_prompt"
            call("set " + prompt_ref + " " + json.dumps("original")).require_success()
            status, body = prompt_map.handle("GET", "/rest/prompt_editor/list")
            rows = {row["name"]: row for row in json.loads(body)}
            check(status == 200 and rows[prompt_ref]["read_only"] is False
                  and rows[system_ref]["read_only"] is True, "Prompt inventory owner flags")
            item_path = "/rest/prompt_editor/open/item-" + prompt_ref.encode("ascii").hex()
            check(json.loads(prompt_map.handle("GET", item_path)[1]) ==
                  {"present":True,"expected":"original"}, "Prompt snapshot missing")
            bad = {"target":system_ref,"present":False,"expected":None,"value":"blocked",
                   "receipt":next_receipt()}
            check(prompt_map.handle("POST", "/rest/prompt_editor/save", json.dumps(bad).encode(),
                                    "application/json")[0] == 400, "System prompt mutation admitted")
            check(call("get #REST:prompt_editor:save").is_failure(), "Denied prompt published input")
            req = save_req(prompt_ref, "New prompt\nSecond line")
            check(prompt_map.handle("POST", "/rest/prompt_editor/save", json.dumps(req).encode(),
                                    "application/json")[0] == 204, "Prompt save not admitted")
            advance_rest_event("Prompt save failed")
            check(receipts(prompt_map, "prompt_editor")[req["receipt"]]["status"] == "ok",
                  "prompt_editor execution receipt not completed")
            check(call("get " + prompt_ref).value == req["value"], "Prompt text not published")
            req = delete_req(prompt_ref)
            check(prompt_map.handle("POST", "/rest/prompt_editor/delete", json.dumps(req).encode(),
                                    "application/json")[0] == 204, "Prompt delete not admitted")
            advance_rest_event("Prompt delete failed")
            check(receipts(prompt_map, "prompt_editor")[req["receipt"]]["status"] == "ok",
                  "prompt_editor execution receipt not completed")
            check(call("get " + prompt_ref).is_failure(), "Prompt deletion did not complete")
            # Existing operation keys and effects are sealed; no implicit remap.
            manifest.write_text(json.dumps(dict(full, rest_operations=dict(operations, open="get $different"))),
                                encoding="utf-8")
            check(call("install metamodule rest_demo composition").is_failure(), "Existing map entry overwritten")
            check(mapping.handle("GET", "/rest/rest_demo/open") == (200, b"2"),
                  "Rejected source change modified live EXP")
        finally:
            boot.close()
        # Restore installed map/definitions, not package source files.
        routine_source.unlink()
        manifest.unlink()
        scoped_manifest.unlink()
        boot = build(root, test_enabled=False)
        try:
            boot.start()
            boot.execute("expose.start >rest").require_success()
            mapping = boot._expose.bindings[">rest"]._mapping
            check(mapping.handle("GET", "/rest/rest_demo/open") == (200, b"2"), "Installed map restore")
            check(boot.execute("get #MM.rest_demo:operations").value == operations, "Restored map differs")
            check(boot.execute("get #MM.scoped_demo:operations").value == scoped_plan["rest_operations"],
                  "Restored scoped map differs")
        finally:
            boot.close()


def test_metamodule_expose_projection():
    import json
    import shutil
    import socket
    from AIGMos import build, SOURCE_ROOT
    from system.lib.onboarding import (configuration, import_system_library,
        provision_user_libraries, base_library_bindings)
    from system.library.expose.webengine import project_rest_panels
    from system.lib.contracts.errors import Error
    rejects(lambda: project_rest_panels({"/": [("rest_list", "list",
        {"read": "/rest/expose/status", "key": "identity", "columns": "identity:Expose",
         "action.Start": "/rest/foreign/start"})]}, lambda path: True, lambda path: False),
        "Unadmitted REST list binding")
    symbol_panel = {"symbol": "$demo:data", "read": "/rest/demo/list",
                    "save": "/rest/demo/save", "delete": "/rest/demo/delete",
                    "receipts": "/rest/demo/refresh"}
    specs = {"/": [("symboleditor", "editor", symbol_panel)]}
    rejects(lambda: project_rest_panels(specs, lambda path: True, lambda path: True),
            "Unadmitted REST symbol binding")
    rejects(lambda: project_rest_panels(specs, lambda path: True, lambda path: False,
                                       lambda *_: True), "Unadmitted REST symbol binding")
    rejects(lambda: project_rest_panels(specs, lambda path: True, lambda path: True,
                                       lambda *_: False), "Unadmitted REST symbol binding")
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        import_system_library(root, SOURCE_ROOT)
        provision_user_libraries(root)
        cfg = configuration(32, 32)
        cfg["state"]["bindings"].update(base_library_bindings())
        for symbol, filename in (("#SITE", "site.sqlite"), ("#REST", "rest.sqlite")):
            cfg["state"]["bindings"][symbol] = {"adapter": "sqlite", "config": {"path": filename}}
        cfg["exp"] = {"source": "lib", "path": "library/expressions"}
        (root / "library/expressions").mkdir(exist_ok=True)
        (root / "config").mkdir()
        (root / "config/config.json").write_text(json.dumps(cfg), encoding="utf-8")
        with socket.socket() as a, socket.socket() as b:
            a.bind(("127.0.0.1", 0))
            b.bind(("127.0.0.1", 0))
            manager_port, target_port = a.getsockname()[1], b.getsockname()[1]
        owner = {"instances": {
            ">manager": {"type": "rest", "mode": "#", "port": manager_port,
                         "site": "#SITE:expose", "rest_modules": ["expose"]},
            ">target": {"type": "static", "port": target_port},
        }, "boot_order": []}
        (root / "config/exposes.json").write_text(json.dumps(owner), encoding="utf-8")
        (root / "library/statichtml").mkdir(exist_ok=True)
        (root / "library/statichtml/index.html").write_text("Expose fixture", encoding="utf-8")
        package = root / "library/metamodules/expose"
        if not package.exists():
            shutil.copytree(SOURCE_ROOT / "library/metamodules/expose", package)
        boot = build(root, test_enabled=False)
        try:
            boot.start()
            call = boot.execute
            call("install metamodule expose").require_success()
            call("run.start expose:start").require_success()
            call("run.start expose:stop").require_success()
            call("expose.start >manager").require_success()
            binding = boot._expose.bindings[">manager"]
            assets = binding._server.public_assets
            check("/" in assets and b"rest_list" in assets["/lib/webengine/site-data.js"][1],
                  "Published REST list panel absent")
            mapping = binding._mapping
            def status():
                code, payload = mapping.handle("GET", "/rest/expose/status")
                check(code == 200, "REST status expression")
                return {row["identity"]: row["status"] for row in json.loads(payload)}
            check(status()[">target"] == "STOPPED", "Initial Expose status")
            for action, expected in (("start", "RUNNING"), ("stop", "STOPPED")):
                check(mapping.handle("POST", "/rest/expose/" + action, b'">target"',
                                     "application/json") == (204, b""), "REST event admission")
                for _ in range(12):
                    check(not isinstance(boot.step(), Error), "Expose event runner failed")
                check(status()[">target"] == expected, "Lifecycle routine not executed")
            call('set #REST:expose:start "expose.start >target"').require_success()
            check(call("expose.start #REST:expose:start").is_failure(), "Command payload admitted")
            call('set #REST:expose:start ">target"').require_success()
            check(call("expose.start #REST:expose:start lan").is_failure(), "REST sharing admitted")
            check(status()[">target"] == "STOPPED", "Rejected operation changed lifecycle")
        finally:
            boot.close()


def test_protected_configuration_layout():
    import os
    import json
    if os.name != "posix":
        return
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        local_config(root)
        main = root / "config/config.json"
        owner = root / "config/exposes.json"
        cfg = json.loads(main.read_text(encoding="utf-8"))
        # No fallback to the old root location.
        main.rename(root / "config.json")
        result = local_run(root, "")
        check(result.returncode != 0 and "config/config.json" in result.stderr
              and "onboarding requires" in result.stderr,
              "Legacy location silently accepted")
        (root / "config.json").rename(main)
        owner.unlink()
        result = local_run(root, "")
        check(result.returncode != 0 and "CONFIG_READ" in result.stderr
              and "config/exposes.json" in result.stderr,
              "Missing selected owner accepted")
        owner.write_text('{"static":{"port":true}}', encoding="utf-8")
        result = local_run(root, "")
        check(result.returncode != 0 and "CONFIG_INVALID" in result.stderr
              and "config/exposes.json" in result.stderr,
              "Malformed owner accepted")
        owner.write_text('{"boot_order":[]}', encoding="utf-8")
        cfg["expose"] = {}
        main.write_text(json.dumps(cfg), encoding="utf-8")
        result = local_run(root, "")
        check(result.returncode != 0 and "CONFIG_OWNERSHIP" in result.stderr,
              "Root-owned Expose accepted")
        del cfg["expose"]
        cfg["state"]["bindings"]["$SQLITE"]["config"]["path"] = "config/private.sqlite"
        main.write_text(json.dumps(cfg), encoding="utf-8")
        result = local_run(root, "")
        check(result.returncode != 0 and "BOOT_DEPENDENCY" in result.stderr,
              "Storage admitted under protected config")
        check(not (root / "state.sqlite").exists() and
              not (root / "config/private.sqlite").exists(), "Rejected config opened storage")


def test_onboarding_missing_root():
    import os
    from AIGMos import needs_onboarding, onboard
    if os.name != "posix":
        return

    class Renderer:
        def interact(self, kind, title, data):
            return 1

    def commit(views, bind, finished, start):
        bind(Renderer())
        assert start()
        panel = views.current.panel()
        panel.select("1")
        assert panel.select("c").require_success().value is True
        assert finished()

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "config").mkdir()
        owner = root / "config/exposes.json"
        original = b'{"static":{"port":8080},"boot_order":[]}\n'
        owner.write_bytes(original)
        legacy = root / "config.json"
        legacy.write_text("obsolete", encoding="utf-8")
        check(needs_onboarding(root), "Existing owner/legacy file blocked onboarding")
        check(onboard(root, commit), "Missing root did not provision")
        check(not needs_onboarding(root), "Canonical document not detected")
        check(owner.read_bytes() == original and legacy.read_text() == "obsolete",
              "Existing configuration overwritten")
        # Present but malformed is not equivalent to absent.
        (root / "config/config.json").write_text("invalid", encoding="utf-8")
        check(not needs_onboarding(root), "Invalid root triggered onboarding")
        rejects(lambda: onboard(root, commit), "unprovisioned")


# Common-manifest preflight is part of the same native BUILD test group.
def _manifest_spec():
    from system.lib.build.module_manifest import ManifestSpec
    return ManifestSpec(Path(__file__).resolve().parents[2])


def _manifest_fixtures():
    import json
    path = (Path(__file__).resolve().parents[2] / "developer/tests/"
            "AIGMos_1.9_Common_Module_Manifest_Spec_Fixtures_v0.1.0.json")
    return json.loads(path.read_text(encoding="utf-8"))


def _manifest(kind, identity, category):
    fixture = next(c["manifest"] for c in _manifest_fixtures()["schema_cases"]
                   if c["expected_valid"] and c["manifest"]["type"] == kind)
    fixture["module_id"], fixture["dependency_class"] = identity, category
    return fixture


def _manifest_bytes(value):
    import json
    return json.dumps(value, ensure_ascii=False).encode("utf-8")


def test_manifest_schema_fixtures():
    from system.lib.build.module_manifest import ManifestError
    spec = _manifest_spec()
    fixtures = _manifest_fixtures()["schema_cases"]
    check(len(fixtures) == 22, "Unexpected fixture baseline")
    for case in fixtures:
        try:
            spec.parse(_manifest_bytes(case["manifest"]))
            valid = True
        except ManifestError:
            valid = False
        check(valid == case["expected_valid"], "Manifest fixture mismatch: " + case["id"])


def test_manifest_matrix_existing_validator():
    fixtures = _manifest_fixtures()["matrix_cases"]
    check(len(fixtures) == 24, "Unexpected matrix baseline")
    for case in fixtures:
        r = DependencyRegistry()
        dest = "external_module" if case["provider"] == "external" else case["provider"]
        r.register_provider("A", case["consumer"])
        r.register_provider("B", dest)
        r.add_source("a.py", "A", source('["B"]'), LEGACY)
        paths = ("a.py",)
        if dest != "external_module":
            r.add_source("b.py", "B", source(), LEGACY)
            paths += ("b.py",)
        try:
            validate(r, paths, "CP", allowed_interfaces=(("A", "B"),),
                     external_targets={"B": ("CP",)})
            allowed = True
        except ValidationError:
            allowed = False
        check(allowed == case["expected_allowed"], "Runtime matrix mismatch: " + str(case))


def test_manifest_strict_metadata():
    spec = _manifest_spec()
    rejects(lambda: spec.parse(b'{"kind":"a","kind":"b"}'), "duplicate JSON member")
    rejects(lambda: spec.parse(b'{"x":NaN}'), "non-finite")
    rejects(lambda: spec.parse(b'{"x":1e400}'), "non-finite")
    m = _manifest("backend", "B", "core")
    m["version"] = True
    rejects(lambda: spec.parse(_manifest_bytes(m)), "wrong JSON type")
    m = _manifest("backend", "B", "core")
    m["lifecycle"]["runtime_resources"] = [
        {"id": "worker", "managed_by": "runtime", "release_ref": "ref:a"},
        {"id": "worker", "managed_by": "module", "release_ref": "ref:b"}]
    rejects(lambda: spec.parse(_manifest_bytes(m)), "duplicate local identity")


def _surface(identity="http"):
    return {"id": identity, "direction": "outbound", "transport": "tcp", "protocol": "http",
            "method": "POST", "destination": {"endpoint_ref": "config.demo.url"},
            "purpose": "synthetic_test", "data_out": ["request"], "data_in": ["reply"],
            "managed_by": "backend"}


def test_manifest_communication_ids():
    spec = _manifest_spec()
    m = _manifest("backend", "B", "core")
    m["external_communication"] = [_surface(), dict(_surface(), purpose="different")]
    rejects(lambda: spec.parse(_manifest_bytes(m)), "duplicate local identity")
    m["external_communication"] = [dict(_surface(), protocol=" ")]
    rejects(lambda: spec.parse(_manifest_bytes(m)), "blank communication detail")


def _manifest_selection(root):
    cmd = "system/library/commands/demo/run.py"
    engine = "system/library/backends/demo/run.py"
    ownership = {cmd: "C", engine: "B", "system/unused.py": "U"}
    categories = {"C": "system", "B": "core", "U": "system"}
    paths = {owner: "system/" + owner + "/module.json" for owner in categories}
    for path, raw in ((cmd, source('["B"]', body="def run():\n    pass\n")),
                      (engine, source(body="def run():\n    pass\n")),
                      ("system/unused.py", source())):
        target = Path(root) / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    command, backend = _manifest("command", "C", "system"), _manifest("backend", "B", "core")
    command["requires"] = [{"kind": "module", "ref": "B", "origin": "source_header"}]
    command["entrypoints"]["commands"]["demo.run"]["backend_operation"] = {
        "module_id": "B", "operation_id": "run"}
    backend["external_communication"] = [_surface()]
    for owner, manifest, artifact, name, entry in (
            ("C", command, cmd, "demo.run", "commands"), ("B", backend, engine, "run", "operations")):
        target = Path(root) / paths[owner]
        target.parent.mkdir()
        entrypoint = manifest["entrypoints"][entry][name]
        entrypoint["implementation"]["artifact_ref"] = artifact
        entrypoint["interface_ref"] = "bindings.json#/interface"
        manifest["resources"] = ["bindings.json"]
        manifest["provides"] = [name]
        manifest["lifecycle"]["cleanup_plan_ref"] = "bindings.json#/cleanup"
        (target.parent / "bindings.json").write_bytes(_manifest_bytes({
            "interface": {"module_id": owner, "operation_id": name, "type": manifest["type"],
                          "inputs": [], "outputs": []},
            "cleanup": {"module_id": owner, "actions": []}}))
        target.write_bytes(_manifest_bytes(manifest))
    unused = Path(root) / paths["U"]
    unused.parent.mkdir()
    unused.write_bytes(b"not a manifest; deliberately unselected")
    return ownership, categories, paths, command, backend


def _selected_manifests(root, ownership, categories, paths):
    snap = Snapshot(root)
    report = snap.select(ownership, categories, ("C",), "CP", allowed_interfaces=(),
                         platform_modules=(), manifest_spec=_manifest_spec(), manifest_paths=paths)
    return snap, report


def test_manifest_selected_inventory():
    with tempfile.TemporaryDirectory() as root:
        ownership, categories, paths, _, _ = _manifest_selection(root)
        snap, report = _selected_manifests(root, ownership, categories, paths)
        m = report["manifest_preflight"]
        check(m["module_ids"] == ["B", "C"], "Incorrect manifest owner closure")
        check(m["external_communication"] == [{"module_id": "B", "surface": _surface()}],
              "Wrong external inventory")
        check(m["admission"] == "not_performed" and m["communication_implementation_evidence"] == "unverified", "False conformance")
        check(m["manifest_files"]["B"]["sha256"] == snap.inventory()["files"][paths["B"]], "Missing manifest provenance")
        rejects(lambda: snap.emit(Path(root) / "out", report), "admission incomplete")
        check(not (Path(root) / "out").exists(), "Partial package emitted")
        # The existing source-only development path remains unchanged.
        legacy = snap.select(ownership, categories, ("C",), "CP", allowed_interfaces=(), platform_modules=())
        check("manifest_preflight" not in legacy, "Implicit manifest admission")


def test_manifest_selection_fail_closed():
    with tempfile.TemporaryDirectory() as root:
        ownership, categories, paths, command, backend = _manifest_selection(root)
        rejects(lambda: _selected_manifests(root, ownership, categories, {"C": paths["C"]}), "Missing or unexpected manifest")
        rejects(lambda: _selected_manifests(root, ownership, categories, dict(paths, B=paths["C"])), "Duplicate manifest path")
        command["requires"] = []
        target = Path(root) / paths["C"]
        target.write_bytes(_manifest_bytes(command))
        rejects(lambda: _selected_manifests(root, ownership, categories, paths), "source-header dependency projection")
        command["requires"] = [{"kind": "module", "ref": "B", "origin": "source_header"}]
        command["entrypoints"]["commands"]["demo.run"]["backend_operation"]["operation_id"] = "absent"
        target.write_bytes(_manifest_bytes(command))
        rejects(lambda: _selected_manifests(root, ownership, categories, paths), "unresolved or undeclared Backend")
        backend["dependency_class"] = "user"
        (Path(root) / paths["B"]).write_bytes(_manifest_bytes(backend))
        rejects(lambda: _selected_manifests(root, ownership, categories, paths), "manifest identity or class")


def test_manifest_pins_fail_closed():
    from system.lib.build.module_manifest import ManifestSpec, CONTRACT, ADAPTER_DELTA, ALIAS_CONTRACT
    import shutil
    source_root = Path(__file__).resolve().parents[2]
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        shutil.copytree(source_root / "developer/contracts", root / "developer/contracts")
        ManifestSpec(root)
        for ref in (CONTRACT, ADAPTER_DELTA, ALIAS_CONTRACT):
            path = root / ref
            original = path.read_bytes()
            path.write_bytes(original + b" ")
            rejects(lambda: ManifestSpec(root), "contract blob mismatch")
            path.write_bytes(original)


def test_manifest_static_bindings_fail_closed():
    with tempfile.TemporaryDirectory() as root:
        ownership, categories, paths, command, backend = _manifest_selection(root)
        import copy
        target = Path(root) / paths["C"]
        def reject(change, reason):
            candidate = copy.deepcopy(command)
            change(candidate)
            target.write_bytes(_manifest_bytes(candidate))
            rejects(lambda: _selected_manifests(root, ownership, categories, paths), reason)
            target.write_bytes(_manifest_bytes(command))
        def entry(m):
            return m["entrypoints"]["commands"]["demo.run"]
        reject(lambda m: entry(m)["implementation"].update(export="missing"), "missing or ambiguous Python export")
        reject(lambda m: entry(m)["implementation"].update(artifact_ref=backend["entrypoints"]["operations"]["run"]["implementation"]["artifact_ref"]), "artifact not selected for declaring module")
        reject(lambda m: entry(m).update(interface_ref="../B/bindings.json#/interface"), "expected exact relative path")
        reject(lambda m: entry(m).update(interface_ref="bindings.json#/missing"), "unresolved module reference pointer")
        reject(lambda m: m.update(resources=[]), "reference file not declared")
        reject(lambda m: m["lifecycle"].update(cleanup_plan_ref="bindings.json#/interface"), "invalid local cleanup plan")
        reject(lambda m: m.update(provides=[]), "provides projection")
        def wrong_command(m):
            m["entrypoints"]["commands"]["other"] = m["entrypoints"]["commands"].pop("demo.run")
            m["provides"] = ["other"]
        meta_path = target.parent / "bindings.json"
        import json
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        # Isolate source identity failure: give the wrong name a matching
        # interface so it cannot pass solely by failing interface validation.
        meta["interface"]["operation_id"] = "other"
        meta_path.write_bytes(_manifest_bytes(meta))
        reject(wrong_command, "declared CS identity differs")
        meta["interface"]["operation_id"] = "demo.run"
        meta["interface"]["outputs"] = [{"name": "x", "type_ref": ""}]
        meta_path.write_bytes(_manifest_bytes(meta))
        rejects(lambda: _selected_manifests(root, ownership, categories, paths), "invalid typed port")
        meta["interface"]["outputs"] = []
        meta["interface"]["operation_id"] = "foreign"
        meta_path.write_bytes(_manifest_bytes(meta))
        rejects(lambda: _selected_manifests(root, ownership, categories, paths), "interface identity differs")
        meta["interface"]["operation_id"] = "demo.run"
        meta["release"] = {"module_id": "C", "resource_id": "worker", "managed_by": "runtime"}
        meta_path.write_bytes(_manifest_bytes(meta))
        command["lifecycle"]["runtime_resources"] = [{"id": "worker", "managed_by": "module", "release_ref": "bindings.json#/release"}]
        target.write_bytes(_manifest_bytes(command))
        rejects(lambda: _selected_manifests(root, ownership, categories, paths), "release reference differs")
        meta["release"]["managed_by"] = "module"
        meta_path.write_bytes(_manifest_bytes(meta))
        rejects(lambda: _selected_manifests(root, ownership, categories, paths), "module-managed release needs")


def test_manifest_real_minimal():
    import json
    from system.lib.build.local_profile import MANIFEST_PATHS
    source_root = Path(__file__).resolve().parents[2]
    snap, spec = Snapshot(source_root), _manifest_spec()
    for target in ("CP", "MP"):
        report = selection(snap, target, ROOTS, manifest_spec=spec)
        metadata = report["manifest_preflight"]
        check(metadata["module_ids"] == ["BASIC", "MEM"], "Unexpected selected manifest owners")
        check(metadata["external_communication"] == [], "Unexpected direct communication declaration")
        check(metadata["communication_implementation_evidence"] == "unverified", "False isolation claim")
        check(len(metadata["static_bindings"]["BASIC"]["bindings"]) == 15, "BASIC bindings incomplete")
        check(len(metadata["static_bindings"]["MEM"]["bindings"]) == 8, "MEM bindings incomplete")
        for owner in metadata["module_ids"]:
            evidence = metadata["static_bindings"][owner]
            check(evidence["status"] == "static_reference_evidence_only", "False runtime admission")
            for path, digest in evidence["reference_files"].items():
                check(digest == snap.inventory()["files"][path], "Reference file hash lost")
        check(report["selected"] == selection(snap, target, ROOTS)["selected"], "Manifest changed source selection")
    check(selection(snap, "CP", LOCAL_CP_ROOTS, manifest_spec=spec)["manifest_preflight"]["module_ids"] == ["BASIC", "HELP", "IMPORT.CODE", "MEM", "SQLITE"], "Local selected primitive manifests incomplete")
    rejects(lambda: selection(snap, "CP", LOCAL_CP_ROOTS + ("STATIC_HTML",), manifest_spec=spec), "Missing or unexpected manifest")
    # Test the actual selected local BOOT's registry, not a second registry
    # or dynamically loaded manifest implementation. The full local profile
    # is still legacy source-only; these are correspondence checks only.
    from AIGMos import build
    manifests = {owner: json.loads((source_root / path).read_text(encoding="utf-8"))
                 for owner, path in MANIFEST_PATHS.items()}
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        local_config(root)
        boot = build(root, test_enabled=False)
        try:
            boot.start()
            registry = boot._cs._registry  # test-only trusted inspection
            basic = manifests["BASIC"]
            commands = basic["entrypoints"]["commands"]
            actual = {name for name in registry.names()
                      if registry.source_path(name) and registry.source_path(name).lstrip("/") in
                      {binding["implementation"]["artifact_ref"] for binding in commands.values()}}
            check(actual == set(basic["provides"]) == set(commands), "BASIC registry projection changed")
            effects = {value["command"]: value["effect"] for value in basic["capabilities"]}
            for name, binding in commands.items():
                declared = binding["implementation"]
                handler = registry.resolve(name)[0]
                check(registry.source_path(name) == "/" + declared["artifact_ref"], "Registry source differs")
                check(Path(handler.__code__.co_filename).resolve() == (source_root / declared["artifact_ref"]).resolve(), "Actual handler source differs")
                check(handler.__qualname__.split(".")[0] == declared["export"], "Actual binding factory differs")
                check(registry.effect(name) == effects[name], "Declared effect differs")
            mem = manifests["MEM"]
            instance = boot._mounts.resolve("$MEM")
            _check_adapter_registry(source_root, boot, "$MEM", mem,
                                    metadata["static_bindings"]["MEM"]["adapter_profiles"])
            check(boot.execute("set $MEM:manifest:sample 42").cso() == "OK", "Existing MEM command write")
            check(boot.execute("get $MEM:manifest:sample").cso() == 42, "Existing MEM command read")
        finally:
            boot.close()
        try:
            instance.get_entry("manifest:sample")
        except RuntimeError:
            pass
        else:
            raise AssertionError("Existing BOOT cleanup left MEM instance open")


def _check_adapter_registry(source_root, boot, mount_name, manifest, selected):
    instance = boot._mounts.resolve(mount_name)
    adapters = boot._mounts._adapters  # trusted test fixture; no public access
    entry = manifest["entrypoints"]
    check(set(boot._mounts.interfaces(mount_name)) == set(manifest["provides"]) == set(entry["profiles"]), "Adapter profile projection differs")
    check(boot._mounts.adapter_type(mount_name) == entry["registry_name"], "Adapter name differs")
    factory = adapters._factories[entry["registry_name"]][0]
    check(Path(factory.__code__.co_filename).resolve() == (source_root / entry["factory"]["artifact_ref"]).resolve()
          and factory.__qualname__ == entry["factory"]["export"], "Actual adapter factory differs")
    catalog = adapters.profile_contracts()
    for profile in entry["profiles"]:
        check(set(catalog["profiles"][profile]) == set(selected["profiles"][profile]), "Selected profile definition differs")
    check(set(entry["methods"]) == set(selected["required_methods"]), "Selected method set differs")
    for method, binding in entry["methods"].items():
        actual = getattr(instance, method)
        check(actual.__qualname__ == binding["export"] and Path(actual.__code__.co_filename).resolve() == (source_root / binding["artifact_ref"]).resolve(), "Actual adapter method binding differs")


def test_manifest_adapter_v2_fail_closed():
    import copy
    import json
    from system.lib.adapter_registry import AdapterRegistry
    from system.lib.contracts.errors import ErrorSystem
    from system.lib.build.local_profile import adapter_profile_registry, MANIFEST_PATHS
    source_root = Path(__file__).resolve().parents[2]
    source = "system/library/adapters/mem.py"
    path = MANIFEST_PATHS["MEM"]
    current = json.loads((source_root / path).read_text(encoding="utf-8"))
    resource_path = (source_root / path).with_name("bindings.json")
    resource = json.loads(resource_path.read_text(encoding="utf-8"))
    spec = _manifest_spec()
    spec.parse(_manifest_bytes(current))
    v1 = _manifest("adapter", "MEM", "system")
    spec.parse(_manifest_bytes(v1))  # V1 structural semantics retained
    bad = copy.deepcopy(v1)
    bad["protocol"] = "AIGMOS_MODULE_V2"
    rejects(lambda: spec.parse(_manifest_bytes(bad)), "missing required property")
    bad = copy.deepcopy(current)
    bad["protocol"] = "AIGMOS_MODULE_V1"
    rejects(lambda: spec.parse(_manifest_bytes(bad)), "missing required property")
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        target = root / path
        target.parent.mkdir(parents=True)
        (root / source).write_bytes((source_root / source).read_bytes())
        target.with_name("bindings.json").write_bytes(_manifest_bytes(resource))
        ownership, categories = {source: "MEM"}, {"MEM": "system"}
        paths = {"MEM": path}
        def selected(manifest, registry=None):
            target.write_bytes(_manifest_bytes(manifest))
            return Snapshot(root).select(ownership, categories, ("MEM",), "CP", allowed_interfaces=(), platform_modules=(),
                                         manifest_spec=spec, manifest_paths=paths, adapter_registry=registry)
        registry = adapter_profile_registry()
        selected(current, registry)
        rejects(lambda: selected(current), "sealed adapter profile registry required")
        rejects(lambda: selected(current, AdapterRegistry(ErrorSystem())), "registry is not sealed")
        rejects(lambda: selected(v1, registry), "V1 adapter requires explicit")
        def reject(change, reason):
            candidate = copy.deepcopy(current)
            change(candidate)
            rejects(lambda: selected(candidate, registry), reason)
        def entry(m): return m["entrypoints"]
        reject(lambda m: entry(m).update(registry_name="mem\n"), "invalid adapter registry name")
        reject(lambda m: entry(m)["profiles"].append("unknown"), "unresolved selected adapter profile")
        reject(lambda m: entry(m)["methods"].pop("replace_tree"), "method set differs")
        reject(lambda m: entry(m)["methods"].update(extra=entry(m)["methods"]["close"]), "method set differs")
        reject(lambda m: m.update(provides=[]), "provides projection")
        reject(lambda m: entry(m)["methods"]["get_entry"].update(export="MemAdapter.set"), "method export identity differs")
        reject(lambda m: entry(m)["factory"].update(export="not_present"), "missing or ambiguous Python export")
        reject(lambda m: m["lifecycle"].update(runtime_resources=[]), "instance release must bind")
        # Two profiles can require the same method. The method is bound once.
        overlap = AdapterRegistry(ErrorSystem())
        overlap.register_interface("atomic_tree", ("replace_tree",))
        overlap.register_interface("overlap", ("get_entry",))
        overlap.seal()
        duplicate_method_profile = copy.deepcopy(current)
        duplicate_method_profile["entrypoints"]["profiles"].append("overlap")
        duplicate_method_profile["provides"].append("overlap")
        report = selected(duplicate_method_profile, overlap)
        check(len(report["manifest_preflight"]["static_bindings"]["MEM"]["bindings"]) == 8,
              "Shared profile method bound twice")
        # Duplicate registered identity is rejected even for distinct source owners.
        target.write_bytes(_manifest_bytes(current))
        peer = copy.deepcopy(current)
        peer["module_id"] = "MEM2"
        peer_path = "system/library/adapters/mem2/module.json"
        peer_source = "system/library/adapters/mem2.py"
        (root / peer_path).parent.mkdir()
        (root / peer_path).write_bytes(_manifest_bytes(peer))
        (root / peer_source).write_bytes((source_root / source).read_bytes())
        rejects(lambda: Snapshot(root).select({source: "MEM", peer_source: "MEM2"},
                    {"MEM": "system", "MEM2": "system"}, ("MEM", "MEM2"), "CP",
                    allowed_interfaces=(), platform_modules=(), manifest_spec=spec,
                    manifest_paths={"MEM": path, "MEM2": peer_path}, adapter_registry=registry),
                "duplicate selected adapter registry name")


def test_manifest_real_file():
    import json
    from system.lib.build.local_profile import MANIFEST_PATHS
    from system.library.adapters.mem import create_adapter as mem
    from system.library.adapters.file import create_adapter as file
    from tests.system.test_boot import fixture
    source_root = Path(__file__).resolve().parents[2]
    snap, spec = Snapshot(source_root), _manifest_spec()
    report = selection(snap, "CP", ROOTS + ("FILE",), manifest_spec=spec)["manifest_preflight"]
    check(report["module_ids"] == ["BASIC", "FILE", "MEM"], "FILE selection differs")
    check({s["surface"]["id"] for s in report["external_communication"]} == {"directory_handle", "document_read", "document_replace", "document_delete"}, "FILE communication surface inventory differs")
    check(all(s["module_id"] == "FILE" and s["surface"]["transport"] == "local_filesystem" for s in report["external_communication"]), "FILE local resource scope differs")
    rejects(lambda: selection(snap, "MP", ROOTS + ("FILE",), manifest_spec=spec), "Incompatible target")
    manifest = json.loads((source_root / MANIFEST_PATHS["FILE"]).read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "data").mkdir()
        boot = fixture(directory, "file", target="CP", explicit=True, factories={
            "mem": (mem, ("storage", "navigation")), "file": (file, ("storage", "navigation"))})
        try:
            boot.start()
            _check_adapter_registry(source_root, boot, "$MEM", manifest,
                                    report["static_bindings"]["FILE"]["adapter_profiles"])
            instance = boot._mounts.resolve("$MEM")
            check(boot.execute("set $SYSTEM.boot:ready true").cso() == "OK", "FILE write failed")
            check(boot.execute("get $SYSTEM.boot:ready").cso() is True, "FILE read failed")
        finally:
            boot.close()
        check(json.loads((root / "data/boot.json").read_text()) is True, "FILE cleanup erased persistent document")
        try:
            instance.get_entry("$SYSTEM.boot:ready")
        except RuntimeError:
            pass
        else:
            raise AssertionError("Existing BOOT cleanup left FILE open")


def test_manifest_real_expose():
    import json
    from AIGMos import build
    from system.lib.build.local_profile import MANIFEST_PATHS
    source_root = Path(__file__).resolve().parents[2]
    snap, spec = Snapshot(source_root), _manifest_spec()
    report = selection(snap, "CP", ROOTS + ("EXPOSE_CONTROL",), manifest_spec=spec)["manifest_preflight"]
    check(len(report["static_bindings"]["EXPOSE_CONTROL"]["bindings"]) == 3, "Expose command binding count")
    path = source_root / MANIFEST_PATHS["EXPOSE_CONTROL"]
    manifest = json.loads(path.read_text(encoding="utf-8"))
    correspondence = json.loads(path.with_name("bindings.json").read_text(encoding="utf-8"))["interfaces"]
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        local_config(root)
        boot = build(root, test_enabled=False)
        try:
            boot.start()
            registry = boot._cs._registry
            for name, binding in manifest["entrypoints"]["commands"].items():
                check(registry.source_path(name) == "/" + binding["implementation"]["artifact_ref"], "Expose register_source identity differs")
                actual = registry.resolve(name)[0]
                handler = correspondence[name]["runtime_handler_evidence"]
                check(Path(actual.__code__.co_filename).resolve() == (source_root / handler["artifact_ref"]).resolve() and actual.__qualname__.split(".")[0] == handler["factory"], "Expose shared binder provenance differs")
            check(not boot.execute("expose.status").is_failure(), "Expose status failed")
        finally:
            boot.close()


def test_manifest_alias_fail_closed():
    import copy
    import json
    from system.lib.build.module_manifest import _manifest_bindings
    from system.lib.build.local_profile import MANIFEST_PATHS
    source_root = Path(__file__).resolve().parents[2]
    path = MANIFEST_PATHS["HELP"]
    source = "system/library/commands/help.py"
    resource = str(Path(path).with_name("bindings.json"))
    manifest = json.loads((source_root / path).read_text())
    bindings = json.loads((source_root / resource).read_text())
    raw = (source_root / source).read_bytes()
    def verify(m=manifest, b=bindings, code=raw):
        return _manifest_bindings("HELP", m, path, {source: "HELP"},
                                  {source: code, resource: _manifest_bytes(b)})
    result = verify()
    records = {r["entry"]: r for r in result["bindings"]}
    check(records["commands//help"]["alias_of"] == "help"
          and records["commands//help"]["alias_registration"]["effect"] == "read", "Alias evidence missing")
    def invalid(change, reason):
        candidate = copy.deepcopy(bindings)
        change(candidate["interfaces"])
        rejects(lambda: verify(b=candidate), reason)
    invalid(lambda i: i["/help"].pop("alias_of"), "CS identity differs")
    invalid(lambda i: i["/help"].update(alias_of="absent"), "invalid explicit command alias target")
    invalid(lambda i: i["/help"].update(alias_of="/help"), "invalid explicit command alias target")
    invalid(lambda i: i["help"].update(alias_of="/help"), "alias interface or implementation differs")
    invalid(lambda i: i["/help"].update(inputs=[]), "alias interface or implementation differs")
    v1 = copy.deepcopy(manifest)
    v1["protocol"] = "AIGMOS_MODULE_V1"
    rejects(lambda: verify(m=v1), "invalid explicit command alias target")
    rejects(lambda: verify(code=raw.replace(b'registry.register("/help", handle, effect="read")',
                        b'registry.register("/not_help", handle, effect="read")')),
            "missing or ambiguous explicit alias registration")
    rejects(lambda: verify(code=raw.replace(b'registry.register("/help", handle, effect="read")',
                        b'registry.register("/help", handle, effect="write")')),
            "alias handler or effect differs")
    rejects(lambda: verify(code=raw.replace(b'registry.register("/help", handle, effect="read")',
                        b'registry.register("/help", another, effect="read")')),
            "alias handler or effect differs")


def test_manifest_real_sqlite():
    import json
    import sqlite3
    from AIGMos import build
    from system.lib.build.local_profile import MANIFEST_PATHS
    source_root = Path(__file__).resolve().parents[2]
    snap, spec = Snapshot(source_root), _manifest_spec()
    report = selection(snap, "CP", ROOTS + ("SQLITE",), manifest_spec=spec)["manifest_preflight"]
    check(len(report["static_bindings"]["SQLITE"]["bindings"]) == 8, "SQLITE binding count")
    check(len(report["external_communication"]) == 4 and all(s["module_id"] == "SQLITE" and s["surface"]["transport"] == "local_filesystem" for s in report["external_communication"]), "SQLITE boundary scope")
    rejects(lambda: selection(snap, "MP", ROOTS + ("SQLITE",), manifest_spec=spec), "Incompatible target")
    manifest = json.loads((source_root / MANIFEST_PATHS["SQLITE"]).read_text())
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        local_config(root)
        boot = build(root, test_enabled=False)
        try:
            boot.start()
            for mount in ("$SQLITE", "#SETUPS"):
                _check_adapter_registry(source_root, boot, mount, manifest,
                                        report["static_bindings"]["SQLITE"]["adapter_profiles"])
            first, second = boot._mounts.resolve("$SQLITE"), boot._mounts.resolve("#SETUPS")
            check(first is not second, "SQLite instances unexpectedly shared")
            check(Path(first._path) == root / "state.sqlite" and Path(second._path) == root / "setups.sqlite",
                  "Trusted host deployment path binding differs")
            check(boot.execute("set $system:manifesttest 42").cso() == "OK", "SQLITE write failed")
            check(boot.execute("get $system:manifesttest").cso() == 42, "SQLITE read failed")
        finally:
            boot.close()
        for instance in (first, second):
            try:
                instance.get_entry("manifesttest")
            except RuntimeError:
                pass
            else:
                raise AssertionError("SQLite connection left open")
        db = sqlite3.connect(root / "state.sqlite")
        try:
            check(db.execute("SELECT value FROM kv WHERE symbol=?", ("$system:manifesttest",)).fetchone() == ("42",), "SQLite persisted value differs")
        finally:
            db.close()
        boot = build(root, test_enabled=False)
        try:
            boot.start()
            check(boot.execute("get $system:manifesttest").cso() == 42, "SQLite restart lost value")
        finally:
            boot.close()


def test_manifest_real_help():
    import json
    from AIGMos import build
    from system.lib.build.local_profile import MANIFEST_PATHS
    source_root = Path(__file__).resolve().parents[2]
    snap, spec = Snapshot(source_root), _manifest_spec()
    evidence = selection(snap, "CP", ROOTS + ("HELP",), manifest_spec=spec)["manifest_preflight"]["static_bindings"]["HELP"]
    check(len(evidence["bindings"]) == 2, "HELP binding coverage")
    manifest = json.loads((source_root / MANIFEST_PATHS["HELP"]).read_text())
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory); local_config(root)
        boot = build(root, test_enabled=False)
        try:
            boot.start()
            registry = boot._cs._registry
            primary, alias = registry.resolve("help"), registry.resolve("/help")
            check(primary == alias and primary[0] is alias[0], "Alias handler differs")
            for name in manifest["provides"]:
                binding = manifest["entrypoints"]["commands"][name]["implementation"]
                handler = registry.resolve(name)[0]
                check(registry.effect(name) == "read" and handler.__qualname__.split(".")[0] == binding["export"]
                      and Path(handler.__code__.co_filename).resolve() == (source_root / binding["artifact_ref"]).resolve(), "HELP actual registry mismatch")
            check(registry.source_path("help") == "/system/library/commands/help.py" and registry.source_path("/help") is None, "Direct alias provenance differs")
            primary_result, alias_result = boot.execute("help get"), boot.execute("/help get")
            check(not primary_result.is_failure() and primary_result.cso() == alias_result.cso(), "Alias result differs")
        finally:
            boot.close()


def test_manifest_real_import():
    import json
    from AIGMos import build
    from system.lib.build.local_profile import MANIFEST_PATHS
    source_root = Path(__file__).resolve().parents[2]
    snap, spec = Snapshot(source_root), _manifest_spec()
    report = selection(snap, "CP", LOCAL_CP_ROOTS + ("FILE", "EXPOSE_CONTROL"), manifest_spec=spec)["manifest_preflight"]
    check(report["module_ids"] == ["BASIC", "EXPOSE_CONTROL", "FILE", "HELP", "IMPORT.CODE", "MEM", "SQLITE"], "Combined selected primitive coverage differs")
    check(len(report["external_communication"]) == 9, "Combined boundary inventory differs")
    manifest = json.loads((source_root / MANIFEST_PATHS["IMPORT.CODE"]).read_text())
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory); local_config(root)
        (root / "source.txt").write_text("manifest sample", encoding="utf-8")
        boot = build(root, test_enabled=False)
        try:
            boot.start()
            registry = boot._cs._registry
            handler = registry.resolve("import.code")[0]
            binding = manifest["entrypoints"]["commands"]["import.code"]["implementation"]
            check(registry.source_path("import.code") == "/" + binding["artifact_ref"]
                  and handler.__qualname__.split(".")[0] == binding["export"]
                  and Path(handler.__code__.co_filename).resolve() == (source_root / binding["artifact_ref"]).resolve()
                  and registry.effect("import.code") == "write", "IMPORT.CODE actual registry mismatch")
            check(boot.execute("import.code source.txt #SETUPS:manifest").cso() == "OK", "Import failed")
            check(boot.execute("get #SETUPS:manifest:source.txt").cso() == "manifest sample", "Import readback differs")
            check(boot.execute("import.code config/config.json #SETUPS:manifest").is_failure(), "Protected import permitted")
            check(boot.execute("get #SETUPS:manifest:source.txt").cso() == "manifest sample", "Rejected import mutated STATE")
        finally:
            boot.close()
        def unstructured(config):
            config["state"]["structured"] = False
            config["state"]["bindings"].pop("#SETUPS")
        local_config(root, unstructured)
        boot = build(root, test_enabled=False)
        try:
            boot.start()
            check(boot._cs._registry.resolve("import.code") is None, "Unselected structured command registered")
        finally:
            boot.close()



def test_manifest_real_test():
    import json
    from AIGMos import build
    from system.lib.build.local_profile import MANIFEST_PATHS
    source_root = Path(__file__).resolve().parents[2]
    snap, spec = Snapshot(source_root), _manifest_spec()
    report = selection(snap, "CP", LOCAL_CP_ROOTS + ("FILE", "EXPOSE_CONTROL", "TEST"), manifest_spec=spec)["manifest_preflight"]
    check(report["module_ids"] == ["BASIC", "EXPOSE_CONTROL", "FILE", "HELP", "IMPORT.CODE", "MEM", "SQLITE", "TEST"], "Combined manifest selection differs")
    manifest = json.loads((source_root / MANIFEST_PATHS["TEST"]).read_text())
    check(len(report["static_bindings"]["TEST"]["bindings"]) == 1, "TEST binding coverage")
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory); local_config(root)
        boot = build(root, test_enabled=True)
        try:
            boot.start()
            registry = boot._cs._registry
            handler, redact = registry.resolve("test")
            binding = manifest["entrypoints"]["commands"]["test"]["implementation"]
            check(registry.source_path("test") == "/" + binding["artifact_ref"]
                  and handler.__qualname__.split(".")[0] == binding["export"]
                  and Path(handler.__code__.co_filename).resolve() == (source_root / binding["artifact_ref"]).resolve()
                  and registry.effect("test") == "control" and redact("unknown") == "[REDACTED]", "TEST actual registry mismatch")
            from tests.system.test_sqlite import SQLITE_CASES
            result = boot.execute("test sqlite")
            total = len(SQLITE_CASES)
            check(not result.is_failure() and f"TOTAL {total} | OK {total} | ERROR 0" in result.cso(), "Selected SQLite fixtures failed")
        finally:
            boot.close()
        boot = build(root, test_enabled=False)
        try:
            boot.start()
            check(boot._cs._registry.resolve("test") is None, "Disabled native test command registered")
        finally:
            boot.close()



def test_local_expose():
    import os
    import socket
    import http.client
    import json
    from AIGMos import build, default_exposes, expose_options
    from system.lib.build.local_profile import WEBENGINE_CP_ROOTS
    from system.library.expose.webengine import public_assets
    if os.name != "posix":
        return
    from AIGMos import chat_expose_catalog
    # Owner setup accepts every valid legacy catalog without changing its
    # identity, effective bind, port or implicit/explicit boot selection.
    for original in ({}, {"static": {}},
                     {"static": {"port": 8081, "bind_ip": "0.0.0.0"}},
                     {"static": {"port": 8081}, "boot_order": []},
                     {"static": {"port": 8081}, "boot_order": [">static:8081"]},
                     {"instances": {">custom": {"type": "static"}}},
                     default_exposes()):
        old = expose_options(original, "192.0.2.10")
        migrated = chat_expose_catalog(original, "192.0.2.10")
        check(migrated["boot_order"] == original.get("boot_order", sorted(old)),
              "Owner migration changed the boot selection")
        migrated["instances"][">jeeves_chat"] = {
            "type": "webengine", "site": "#SITE:jeeves_chat", "interactive": True,
            "bind_ip": "127.0.0.1", "port": 8886}
        new = expose_options(migrated, "192.0.2.10")
        check({name: new[name] for name in old} == old,
              "Owner migration changed existing endpoints")
        check(">jeeves_chat" not in migrated["boot_order"],
              "New chat started implicitly")
        check(chat_expose_catalog(migrated, "192.0.2.10") == migrated,
              "Owner migration is not idempotent")
    rejects(lambda: chat_expose_catalog({"static": {"port": 0}}, "127.0.0.1"),
            "Invalid static endpoint")
    selected = expose_options(default_exposes(), "192.0.2.10")
    check(selected[">webengine"] == ("webengine", "192.0.2.10", 80),
          "WebEngine did not use configured network address")
    check(selected[">static"] == ("static", "192.0.2.10", 80), "Static default endpoint")
    rejects(lambda: expose_options(dict(default_exposes(), boot_order=[">static", ">webengine"]),
                                   "127.0.0.1"), "Conflicting Expose boot endpoints")
    catalog = default_exposes()
    catalog["instances"][">rest"] = {"type": "rest", "mode": "$", "port": 8765}
    catalog["dependencies"] = {">webengine": [">rest"]}
    catalog["boot_order"] = [">webengine"]
    check(expose_options(catalog, "127.0.0.1")[">rest"] == ("rest", "127.0.0.1", 8765),
          "Explicit prerequisite changed endpoint")
    check(chat_expose_catalog(catalog, "127.0.0.1")["dependencies"] == catalog["dependencies"],
          "Owner catalog update dropped dependencies")
    invalid = json.loads(json.dumps(catalog))
    invalid["dependencies"][">rest"] = [">webengine"]
    rejects(lambda: expose_options(invalid, "127.0.0.1"), "Cyclic Expose dependency")
    invalid = json.loads(json.dumps(catalog))
    invalid["instances"][">rest"]["port"] = 80
    rejects(lambda: expose_options(invalid, "127.0.0.1"), "Conflicting Expose boot endpoints")
    snap = real_snapshot()
    closure = selection(snap, "CP", LOCAL_CP_ROOTS + STATIC_CP_ROOTS + WEBENGINE_CP_ROOTS)
    check("system/library/expose/webengine.py" in closure["selected"], "WebEngine closure")
    from system.lib.web_public_assets import validate_public_assets
    rejects(lambda: validate_public_assets({
        "/rest/action": ("text/html; charset=utf-8", b"override")}),
        "Invalid public asset")
    source_root = Path(__file__).resolve().parents[2]
    selected_assets = public_assets(source_root, {
        "/one/": ("text/html; charset=utf-8", b"one"),
        "/two/": ("text/html; charset=utf-8", b"two")})
    check(selected_assets["/one/"][1] == b"one" and selected_assets["/two/"][1] == b"two",
          "Multiple pages not selected")
    rejects(lambda: public_assets(source_root, {
        "/lib/webengine/webengine.js": ("text/javascript; charset=utf-8", b"override")}),
        "Reserved WebEngine public route")
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        public = root / "library/statichtml"
        public.mkdir(parents=True)
        (public / "index.html").write_bytes(b"static")
        with socket.socket() as reserve:
            reserve.bind(("127.0.0.1", 0))
            port = reserve.getsockname()[1]
        local_config(root)
        catalog = default_exposes()
        for row in catalog["instances"].values():
            row.update(port=port, bind_ip="127.0.0.1")
        (root / "config/exposes.json").write_text(json.dumps(catalog), encoding="utf-8")
        info = {}
        boot = build(root, view_info=info, test_enabled=False)

        def request(path, method="GET", headers=None):
            client = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
            try:
                client.request(method, path, headers=headers or {})
                response = client.getresponse()
                return response.status, response.read()
            finally:
                client.close()

        def status():
            return {row["identity"]: row["status"]
                    for row in boot.execute("expose.status").require_success().value}

        try:
            boot.start()
            check(status() == {">static": "STOPPED", ">webengine": "STOPPED"}, "Implicit start")
            boot.execute("expose.start >webengine").require_success()
            check(status() == {">static": "STOPPED", ">webengine": "RUNNING"}, "WebEngine not running")
            check(b"AIGMos WebEngine" in request("/")[1], "WebEngine front missing")
            check(request("/lib/webengine/webengine.js")[0] == 200, "WebEngine JS not mounted")
            check(request("/lib/webengine/core/panel-layout.js")[0] == 200, "Shared layout not mounted")
            check(request("/style/themes/dark.css")[0] == 200, "Theme not mounted")
            for path in ("/config/config.json", "/../config/config.json", "/%2e%2e/config/config.json",
                         "/lib/webengine/Contracts/manifest.json", "/dwh"):
                check(request(path)[0] == 404, "Nonpublic request accepted: " + path)
            check(request("/", "POST")[0] == 405, "Public write accepted")
            check(request("/", headers={"Authorization": "Bearer example"})[0] == 400,
                  "Plaintext credential accepted")
            check(boot.execute("expose.start >static").is_failure(), "Port taken twice")
            check(status()[">webengine"] == "RUNNING", "First owner disturbed")
            boot.execute("expose.stop >webengine").require_success()
            boot.execute("expose.start >static").require_success()
            check(request("/") == (200, b"static"), "Port not released")
            with socket.socket() as probe:
                try:
                    probe.bind(("127.0.0.1", port))
                except OSError as error:
                    expected_errno = f"errno {error.errno}: {os.strerror(error.errno)}"
                else:
                    raise AssertionError("Occupied endpoint accepted second bind")
            rejected = boot.execute("expose.start >webengine")
            check(rejected.is_failure() and rejected.error.record["code"] == "WEBENGINE_BIND"
                  and "127.0.0.1:" + str(port) in rejected.error.record["message"]
                  and expected_errno in rejected.error.record["message"],
                  "WebEngine bind diagnostic lost endpoint or OS error")
            check(status()[">static"] == "RUNNING", "Failed WebEngine bind disturbed static owner")
            # Port edit is a trusted local owner operation; never a CS or
            # transport mutation in this already-selected BOOT.
            from system.view.cs_host import ConsoleSession
            import curses
            panel = ConsoleSession(boot.execute, boot.step, "fixture",
                                   edit_expose_port=info["edit_expose_port"])
            panel.expose_mode = True
            panel.refresh_expose()
            panel.expose_key("E")
            check(panel.expose_port_edit is None and "Stop" in panel.expose_message,
                  "Active static listener accepted port editing")
            panel.expose_key(curses.KEY_DOWN)
            panel.expose_key("E")
            check(panel.expose_port_edit == (">webengine", port), "Wrong selected port")
            panel.expose_key("0")
            panel.expose_key("\n")
            check(panel.expose_port_edit is not None and "1–65535" in panel.expose_message,
                  "Invalid zero port admitted")
            panel.expose_key("\x1b")
            check(json.loads((root / "config/exposes.json").read_text()) == catalog,
                  "Rejected or cancelled edit changed owner")
            with socket.socket() as reserve:
                reserve.bind(("127.0.0.1", 0))
                new_port = reserve.getsockname()[1]
            panel.expose_key("E")
            for char in str(new_port):
                panel.expose_key(char)
            panel.expose_key("\n")
            candidate = json.loads(json.dumps(catalog))
            candidate["instances"][">webengine"]["port"] = new_port
            check(json.loads((root / "config/exposes.json").read_text()) == candidate,
                  "Port edit did not persist exact owner selection")
            check(panel.expose_pending_ports == {">webengine": new_port}
                  and str(new_port) in "\n".join(panel.expose_lines()), "Pending port not projected")
            panel.expose_key("S")
            check(status()[">webengine"] == "STOPPED" and "Restart" in panel.expose_message,
                  "Port edit started old binding")
            old = next(row["endpoint"]["port"] for row in
                       boot.execute("expose.status").require_success().value if row["identity"] == ">webengine")
            check(old == port, "Live BOOT binding mutated")
            # External owner change is never silently overwritten.
            external = json.loads(json.dumps(candidate))
            external["instances"][">static"]["port"] = 8081
            (root / "config/exposes.json").write_text(json.dumps(external))
            rejects(lambda: info["edit_expose_port"](">webengine", 8082), "configuration changed")
            check(json.loads((root / "config/exposes.json").read_text()) == external,
                  "Stale edit overwrote external owner")
            (root / "config/exposes.json").write_text(json.dumps(candidate))
        finally:
            boot.close()
        boot = build(root, test_enabled=False)
        try:
            boot.start()
            selected = next(row["endpoint"]["port"] for row in
                            boot.execute("expose.status").require_success().value if row["identity"] == ">webengine")
            check(selected == new_port, "Restart did not select edited port")
            boot.execute("expose.start >webengine").require_success()
        finally:
            boot.close()


def test_onboarding_system_library():
    import os
    import json
    from AIGMos import onboard, SOURCE_ROOT
    from system.lib.onboarding import import_system_library
    if os.name != "posix":
        return

    class Renderer:
        def interact(self, kind, title, data):
            if title == "Import bundled System Library?":
                return 1
            if kind == "preview":
                bundle = json.loads("\n".join(data["preview"][1]))
                check(bundle["system_library_import"] is True, "Library import not in preview")
                return 1
            return 1

    def run(views, bind, finished, start):
        bind(Renderer())
        check(start() is True, "Setup not selected")
        panel = views.current.panel()
        panel.select("1")
        check(panel.select("c").value is True and finished(), "Library onboarding failed")

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        check(onboard(root, run), "Library onboarding not committed")
        source = SOURCE_ROOT / "system/library"
        target = root / "system/library"
        selection = json.loads((source / "manifest.json").read_text())
        check(all((target / name).read_bytes() == (source / name).read_bytes()
                  for name in selection["files"]), "Imported library differs")
        # Native CS is a selected format of the same LIB adapter, not a second store.
        from system.library.adapters.lib import LibraryAdapter
        native_root = root / "native-fixture"
        native_root.mkdir()
        (native_root / "json_only.json").write_text('["get $example"]')
        adapter = LibraryAdapter(str(native_root), "RW", suffix=".cs")
        try:
            commands = ["get $example", 'set $example "ää"']
            adapter.set("scope:MM.chat.main", commands)
            check((native_root / "scope/MM.chat.main.cs").read_bytes() ==
                  ("\n".join(commands) + "\n").encode("utf-8"), "Native CS bytes")
            check(adapter.get_entry("scope:MM.chat.main") == (True, commands), "Native CS array")
            check(adapter.list_symbols() == ["scope:MM.chat.main"], "Native CS symbol inventory")
            check(adapter.get_entry("json_only") == (False, None), "Native CS JSON fallback")
            try:
                adapter.set("scope:MM.chat.main", ["get $example\nget $other"])
            except ValueError:
                pass
            else:
                raise AssertionError("Multiple CS lines admitted as one array element")
            check(adapter.get_entry("scope:MM.chat.main") == (True, commands), "Invalid write altered file")
            readonly = LibraryAdapter(str(native_root), "R", suffix=".cs")
            try:
                try:
                    readonly.delete("scope:MM.chat.main")
                except PermissionError:
                    pass
                else:
                    raise AssertionError("Native read-only mode bypassed")
            finally:
                readonly.close()
            adapter.set("scope:MM.chat.main", commands[1:])
            check(adapter.get_entry("scope:MM.chat.main") == (True, commands[1:]), "Native array update")
            adapter.delete("scope:MM.chat.main")
            check(adapter.list_symbols() == [], "Native CS delete")
        finally:
            adapter.close()
        # Library import exposes definitions, not admitted TER routines.
        cfg = json.loads((root / "config/config.json").read_text())
        from system.lib.onboarding import library_bindings
        from AIGMos import build
        check(all(cfg["state"]["bindings"][name] == spec
                  for name, spec in library_bindings().items()), "Definition mounts missing")
        boot = build(root)
        try:
            boot.start()
            check("coderunner.architecture" in boot.execute("ls #R:system").require_success().value,
                  "Dotted routine omitted from library navigation")
            check(boot.execute("ls #R:system:coderunner").require_success().value == [],
                  "Library document treated as a directory")
            check(boot.execute("cat #R:system:coderunner.architecture").require_success().value ==
                  boot.execute("get #R:system:coderunner.architecture").require_success().value,
                  "Library routine inspection changed typed payload")
            routine = boot.execute("get #R:system:coderunner.architecture").require_success().value
            check(type(routine) is list and len(routine) == 3, "System routine definition missing")
            check(type(boot.execute("get #P:system:coder_routine").require_success().value) is str,
                  "System prompt definition missing")
            check(boot.execute('set #R:system:coderunner.architecture []').is_failure(), "System routine writable")
            check(boot.execute('set #P:system:coder_routine "changed"').is_failure(), "System prompt writable")
            check(boot.execute("get &MM.coder.architecture").is_failure(), "Import created active routine")
            boot.execute('set #R:MM.fixture.main ["set $native_fixture true"]').require_success()
            native_file = root / "library/routines/MM.fixture.main.cs"
            check(native_file.read_bytes() == b"set $native_fixture true\n", "Routine not persisted in LIB")
            check(boot.execute("get &MM.fixture.main").is_failure(), "Library write implicitly loaded active array")
            check(boot.execute("run #R:MM.fixture.main").is_failure(), "Library directly executable")
            boot.execute("cp #R:MM.fixture.main &MM.fixture.main").require_success()
            check("MM.fixture.main" in boot.execute("ls &").require_success().value,
                  "Native routine omitted from root")
            check("&MM.fixture.main" in boot.execute("ls &MM.fixture*").require_success().value,
                  "Native routine omitted from prefix inventory")
            boot.execute("run &MM.fixture.main").require_success()
            check(boot.execute("get $native_fixture").require_success().value is True, "Native routine execution")
            boot.execute("delete &MM.fixture.main").require_success()
            check(native_file.exists(), "Active array deletion removed library source")
            boot.execute("delete #R:MM.fixture.main").require_success()
            check(not native_file.exists(), "Library deletion left file")

            check(boot.execute("run.start coderunner:architecture").is_failure(), "Import admitted runner")
            check("system" in boot.execute("ls #R").require_success().value,
                  "Nested system mount omitted from logical navigation")
            boot.execute('set #R:fixture:entry ["get $example"]').require_success()
            check(boot.execute("ls #R:fixture").require_success().value == ["entry"],
                  "Library directory inventory")
            missing = boot.execute("cat #R:fixture")
            check(missing.is_failure() and missing.error.record["code"] == "STATE_MISSING",
                  "Library directory treated as a document")
            check(boot.execute('set #R:fixture []').is_failure(), "Directory replaced by document")
            check(boot.execute('set #R:fixture:entry:child []').is_failure(),
                  "Document replaced by directory")
            check("#R:fixture:entry" in boot.execute("ls #R*").require_success().value,
                  "Nested library definition omitted from prefix inventory")
            boot.execute("delete #R:fixture:entry").require_success()
            check(boot.execute("ls #R:fixture").require_success().value == [],
                  "Empty library directory inventory")
            boot.execute('set #R:draft ["get $example"]').require_success()
            boot.execute('set #P:draft "prompt text"').require_success()
            check(boot.execute("get #R:draft").require_success().value == ["get $example"], "User routine draft")
            check(boot.execute("get #P:draft").require_success().value == "prompt text", "User prompt draft")
        finally:
            boot.close()
        import_system_library(root, SOURCE_ROOT)  # matching retry
        changed = target / "routines/coderunner.architecture.cs"
        changed.write_text("changed")
        try:
            import_system_library(root, SOURCE_ROOT)
        except ValueError:
            pass
        else:
            raise AssertionError("Differing library replaced")
        check(changed.read_text() == "changed", "Existing library overwritten")


def test_metamodule_install():
    import os
    import json
    from AIGMos import build, SOURCE_ROOT, default_exposes
    from system.lib.onboarding import (configuration, import_system_library,
        provision_user_libraries, library_bindings)
    from system.view.engine import parse_layout, project_web_layout
    from system.lib.contracts.errors import Error
    if os.name != "posix":
        return
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        import_system_library(root, SOURCE_ROOT)
        provision_user_libraries(root)
        package = root / "library/metamodules/coder"
        source = SOURCE_ROOT / "library/metamodules/coder"
        import shutil
        shutil.copytree(source, package)
        shutil.copytree(SOURCE_ROOT / "library/metamodules/jeeves_chat", root / "library/metamodules/jeeves_chat")
        for folder in ("routines", "prompts", "roles"):
            for definition in (package / folder).iterdir():
                if definition.suffix == ".cs":
                    # Native package source candidates are not legacy System Library mirrors.
                    continue
                provisioned = root / "system/library" / folder / definition.name
                # Preserve the byte-exact mirror invariant, but identify the
                # actual divergent source when an operator checkout differs.
                check(definition.read_bytes() == provisioned.read_bytes(),
                      "Coder package and provisioned definition differ: "
                      + str(definition.relative_to(root)) + " != "
                      + str(provisioned.relative_to(root)))
        for editor, mode in (("routine", "array"), ("prompt", "text")):
            raw = (source / "views" / (editor + ".tmpl")).read_text()
            _, specs, _ = parse_layout(raw)
            check(specs[0][0] == "editor" and specs[0][2]["mode"] == mode,
                  "Module-owned editor template")
            check(project_web_layout(raw)["type"] == "layout", "Editor projection")
        cfg = configuration(32, 32)
        cfg["state"]["bindings"].update(library_bindings())
        (root / "config").mkdir()
        (root / "config/config.json").write_text(json.dumps(cfg))
        (root / "config/exposes.json").write_text(json.dumps(default_exposes()))
        boot = build(root)
        try:
            boot.start()
            check(boot.execute("get &MM.coder.routine.save").is_failure(), "Implicit routine install")
            check(boot.execute("install metamodule nonexistent").is_failure(), "Unknown module installed")
            rejected = boot.execute("install metamodule jeeves_chat")
            check(rejected.is_failure() and "Selected #SITE mount required" in rejected.error.record["message"],
                  "Missing SITE prerequisite not diagnosed")
            check(boot.execute("get $system.install:modules").is_failure(), "Missing SITE mutated installation records")
            bad = root / "library/metamodules/bad"
            bad.mkdir()
            plan = {"module":"bad","version":1,"routines":{"&MM.bad.save":"routines/save.cs"},
                    "prompts":[],"events":{},"runners":{}}
            (bad / "install.json").write_text(json.dumps(plan))
            (bad / "routines").mkdir()
            (bad / "routines/save.cs").write_text("missing.command\n")
            check(boot.execute("install metamodule bad").is_failure(), "Unknown command admitted")
            check(boot.execute("get &MM.bad.save").is_failure(), "Invalid install mutated STATE")
            boot.execute("install metamodule coder").require_success()
            boot.execute("install metamodule coder").require_success()  # exact, idempotent
            check(boot.execute("get &MM.coder.routine.save").require_success().value ==
                  (package / "routines/routine.save.cs").read_text().splitlines(),
                  "Installed array differs from source")
            check(boot.execute("get &MM.coder.draft").is_failure(), "Install executed save")
            for name in ("routine", "prompt"):
                boot.execute("run.start coder:" + name + ".save").require_success()
            boot.execute('set $coder:routine:draft ["get $example"]').require_success()
            boot.execute('set $coder:prompt:draft "Prompt draft"').require_success()
            for name in ("routine", "prompt"):
                boot.execute("event.emit coder:" + name + ".save").require_success()
            for _ in range(runner_round_steps(boot, 3)):
                result = boot.step()
                check(not isinstance(result, Error), "Installed editor routine failed")
            check(boot.execute("get &MM.coder.draft").require_success().value == ["get $example"],
                  "Routine save")
            check(boot.execute("get #P:coder.draft").require_success().value == "Prompt draft",
                  "Prompt save")
            check(boot.execute("run.validate &MM.coder.draft").require_success().value == 1,
                  "Draft validation")
        finally:
            boot.close()
        boot = build(root)
        try:
            boot.start()
            boot.execute("run.start coder:routine.save").require_success()
            check(boot.execute("get &MM.coder.routine.save").require_success().value[1] ==
                  "cp $coder:routine:draft &MM.coder.draft", "Installed routine restore")
            check(boot.execute("get #P:coder.draft").require_success().value == "Prompt draft",
                  "Draft restart")
        finally:
            boot.close()



def test_site_local():
    import os
    import json
    import socket
    import http.client
    from AIGMos import build, SOURCE_ROOT, default_exposes
    from system.lib.onboarding import configuration
    from system.lib.contracts.errors import Error
    from system.view.engine import ViewEngine, PanelRegistry
    from system.view.cs_host import ConsoleSession, compose_console
    from system.lib.build.local_profile import SITE_CP_ROOTS
    if os.name != "posix":
        return
    rejects(lambda: selection(real_snapshot(), "MP", ROOTS + SITE_CP_ROOTS), "Incompatible target")
    seed = (SOURCE_ROOT / "system/library/views/studio/index.tmpl").read_text(
        encoding="utf-8")
    page = '<layout id="routine" title="Routine"><row><monitor id=status target="$private:status"></row></layout>'
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        cfg = configuration(32, 32)
        cfg["state"]["bindings"]["#SITE"] = {"adapter": "sqlite", "config": {"path": "site.sqlite"}}
        (root / "config").mkdir()
        (root / "config/config.json").write_text(json.dumps(cfg))
        with socket.socket() as reserve:
            reserve.bind(("127.0.0.1", 0))
            port = reserve.getsockname()[1]
        catalog = default_exposes()
        catalog["instances"][">webengine"].update(
            site=True, bind_ip="127.0.0.1", port=port)
        (root / "config/exposes.json").write_text(json.dumps(catalog))

        def request(path, method="GET"):
            client = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
            try:
                client.request(method, path)
                response = client.getresponse()
                return response.status, response.read()
            finally:
                client.close()
        boot = build(root)
        try:
            boot.start()
            call = boot.execute
            check(call("site.tree").require_success().value == {"templates": [], "tree": None},
                  "Implicit site seed")
            call("set $studio:drafts:index.tmpl " + json.dumps(seed)).require_success()
            preview = call("site.preview index.tmpl draft").require_success().value
            check(preview["tree"]["id"] == "studio", "Page identity lost")
            check(call("get #SITE:index.tmpl").is_failure(), "Preview published draft")
            call("site.publish index.tmpl").require_success()
            session = ConsoleSession(call, boot.step, "Test")
            view = compose_console(ViewEngine, PanelRegistry,
                                   call("get #SITE:index.tmpl").require_success().value,
                                   session)
            try:
                check(view.title == "Studio" and view.panel().kind == "cs",
                      "Studio seed incompatible with ordinary View")
                session.text = "/site index.tmpl draft"
                session.submit()
                check(session.site_request == ("index.tmpl", True), "Draft View request")
                session.text = "/cs"
                session.submit()
                check(session.site_request == (), "Return to ordinary CS")
            finally:
                view.close()
            call("set $studio:drafts:routine.tmpl " + json.dumps(page)).require_success()
            call("site.publish routine.tmpl").require_success()
            view = call("site.preview routine.tmpl").require_success().value
            check(view["layout"]["children"][0]["cells"][0]["children"] ==
                  [{"type": "panel", "id": "status"}], "Private panel binding exported")
            check(view["tree"]["children"][0]["id"] == "routine", "Missing child")
            published = call("site.tree published").require_success().value
            check(set(published["layouts"]) == {"/", "/routine"}, "Missing published routes")
            call("expose.start >webengine").require_success()
            check(request("/")[0] == 200 and request("/routine")[0] == 200,
                  "Published SITE pages not served")
            status, body = request("/lib/webengine/site-data.js")
            check(status == 200 and b"routine" in body and b"$private:status" not in body,
                  "Private binding leaked or missing geometry")
            check(request("/routine.tmpl")[0] == 404, "Raw template served")
            check(request("/routine", "POST")[0] == 405, "Static SITE write accepted")
            call("expose.stop >webengine").require_success()
            duplicate = page.replace('id="routine"', 'id="studio"')
            check(call("set $studio:drafts:routine.tmpl " + json.dumps(duplicate)).is_failure(),
                  "Duplicate Page ID saved as draft")
            check(call("site.publish " + json.dumps({"path": "routine.tmpl", "raw": duplicate})).is_failure(),
                  "Duplicate Page ID published")
            check(call("get #SITE:routine.tmpl").require_success().value == page,
                  "Rejected draft changed source")
            check(call("site.publish ../other.tmpl").is_failure(), "Unsafe path admitted")
            malformed = "<layout><row></layout>"
            check(call("set $studio:drafts:routine.tmpl " + json.dumps(malformed)).is_failure(),
                  "Malformed layout saved as draft")
            check(call("site.publish " + json.dumps({"path": "routine.tmpl", "raw": malformed})).is_failure(),
                  "Malformed layout published")
            check(call("get $studio:drafts:routine.tmpl").require_success().value == page,
                  "Invalid draft changed prior valid draft")
            check(call("get #SITE:routine.tmpl").require_success().value == page,
                  "Malformed draft changed source")
        finally:
            boot.close()
        boot = build(root)
        try:
            boot.start()
            check(boot.execute("site.tree").require_success().value["templates"] ==
                  ["index.tmpl", "routine.tmpl"], "Site persistence")
            # Named SITE roots are independently projected, even with identical
            # Page IDs. No sibling layout or raw binding can escape into them.
            for target, label in (("chat", "Chat"), ("studio", "Studio")):
                raw = seed.replace('title="Studio"', 'title="' + label + '"')
                boot.execute("set #SITE:" + target + ":index.tmpl " +
                             json.dumps(raw)).require_success()
            chat = boot.execute("site.tree published #SITE:chat").require_success().value
            studio = boot.execute("site.tree published #SITE:studio").require_success().value
            check(set(chat["layouts"]) == {"/"} and chat["tree"]["label"] == "Chat",
                  "Named Chat SITE projection")
            check(set(studio["layouts"]) == {"/"} and studio["tree"]["label"] == "Studio",
                  "Named Studio SITE projection")
            check(boot.execute("site.tree published #SITE:chat:other").is_failure(),
                  "Unselected SITE nesting accepted")
        finally:
            boot.close()
        # Select a named site in the ordinary Expose catalog (same transport).
        catalog["instances"][">webengine"]["site"] = "#SITE:chat"
        (root / "config/exposes.json").write_text(json.dumps(catalog))
        boot = build(root)
        try:
            boot.start()
            boot.execute("expose.start >webengine").require_success()
            status, body = request("/lib/webengine/site-data.js")
            check(status == 200 and b"Chat" in body and b"Studio" not in body,
                  "Named SITE Expose leaked sibling")
            check(request("/routine")[0] == 404, "Named SITE exposed legacy route")
            boot.execute("expose.stop >webengine").require_success()
        finally:
            boot.close()
        cfg["state"]["bindings"]["#SITE"]["config"]["path"] = "setups.sqlite"
        (root / "config/config.json").write_text(json.dumps(cfg))
        boot = build(root)
        try:
            try:
                boot.start()
            except Error as error:
                check(error.record["code"] == "BOOT_DEPENDENCY", "Wrong alias rejection")
            else:
                raise AssertionError("Aliased site storage accepted")
        finally:
            boot.close()



def test_layout_editor():
    import os
    import json
    from AIGMos import build, SOURCE_ROOT, default_exposes
    from system.lib.onboarding import configuration
    from system.view.engine import ViewEngine, PanelRegistry, parse_layout
    from system.view.layout_edit import LayoutDraft
    from system.view.cs_host import ConsoleSession
    from system.view.studio_host import StudioSession, compose_studio
    from system.library.commands.site.support import symbol
    if os.name != "posix":
        return
    seed = (SOURCE_ROOT / "system/library/views/studio/index.tmpl").read_text(
        encoding="utf-8")
    editor = (SOURCE_ROOT / "system/library/views/layout_editor/view.tmpl").read_text(
        encoding="utf-8")
    # Pure recursive table editing round-trips the existing parser.
    model = LayoutDraft('<layout id=page title=Page><row><cell w=40><label id=left input="|:title">'
                        '</cell><cell><monitor id=right target="|"></cell></row></layout>')
    new_panel = model.insert((0, 0), "row", "monitor", {"target": "|"})
    check(new_panel == (0, 0, 1, 0, 0), "Nested table selection")
    check(model.details(new_panel)[0] == "monitor", "Inserted panel identity")
    model.attribute((0, 0), "w", "55", {})
    check(model.details((0, 0))[1]["w"] == "55", "Cell relative sizing")
    moved = model.move_panel(new_panel, (0, 1))
    check(model.details(moved)[1]["id"] == "monitor_1", "Cross-cell move lost ID")
    moved = model.reorder(moved, -1)
    check(model.details(moved)[1]["id"] == "monitor_1", "Reorder lost ID")
    before = model.raw
    rejects(lambda: model.attribute((0, 0), "w", "101", {}), "Invalid layout percentage")
    check(model.raw == before, "Rejected edit changed model")
    rejects(lambda: LayoutDraft('<layout><include src="part.tmpl"></layout>'), "Unresolved")
    check(len(model.geometry(80, 24, {})) == 3, "Shared geometry projection")
    model.remove(moved)
    check(len(parse_layout(model.raw)[1]) == 2, "Remove panel")

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        cfg = configuration(32, 32)
        cfg["state"]["bindings"]["#SITE"] = {"adapter": "sqlite", "config": {"path": "site.sqlite"}}
        (root / "config").mkdir()
        (root / "config/config.json").write_text(json.dumps(cfg))
        (root / "config/exposes.json").write_text(json.dumps(default_exposes()))
        boot = build(root)
        try:
            boot.start()
            call = boot.execute
            def edit(raw, action=None):
                request = {"raw": raw}
                if action is not None:
                    request["action"] = action
                return call("site.edit " + json.dumps(request))

            initial = edit(seed).require_success().value
            check(initial["selection"] == [] and len(initial["placements"]) == 3,
                  "Private editor projection")
            nested = edit(seed, {"op": "insert", "path": [1, 0],
                                 "mode": "row", "kind": "label"}).require_success().value
            check(len(nested["placements"]) == 4 and len(nested["selection"]) == 5,
                  "Shared nested table edit")
            check(edit(nested["raw"], {"op": "attribute", "path": nested["selection"],
                                      "key": "input", "value": "$private"}).is_failure(),
                  "Unselected panel binding admitted")
            check(edit(seed, {"op": "reorder", "path": [0], "delta": True}).is_failure(),
                  "Boolean direction admitted")
            check(call("get $studio:drafts:index.tmpl").is_failure(), "Pure edit saved draft")
            check(call("get #SITE:index.tmpl").is_failure(), "Pure edit published draft")
            opened = call("site.open index.tmpl").require_success().value
            check(not opened["saved"] and opened["templates"] == [] and
                  opened["draft"]["raw"] == seed and opened["editor"]["raw"] == editor,
                  "Private Studio bootstrap")
            def source_command(command, path, raw):
                return call(command + " " + json.dumps({"path": path, "raw": raw}))

            check(call("set $studio:drafts:index.tmpl " + json.dumps("<layout>")).is_failure(),
                  "Invalid draft save accepted")
            check(call("get $studio:drafts:index.tmpl").is_failure(), "Invalid draft mutated slot")
            console = ConsoleSession(call, boot.step, "Test")
            console.text = "/layout index.tmpl"
            console.submit()
            check(console.studio_request == ("index.tmpl", False), "Studio host request")
            studio = StudioSession(call, LayoutDraft, symbol, "index.tmpl", False)
            view = compose_studio(ViewEngine, PanelRegistry, editor, studio, console)
            try:
                check(len(view.frames()) == 5 and view.title == "Layout Editor", "Layout Editor seed composition")
                check(len(view.layout(100, 30)) == 5, "Studio pane geometry")
                studio.selection = (1, 0)
                studio.key("r")
                for c in "label":
                    studio.key(c)
                studio.key("\n")
                check(studio.dirty and len(parse_layout(studio.draft.raw)[1]) == 4,
                      "Studio keyboard nested row")
                studio.key("s")
                check(call("get #SITE:index.tmpl").is_failure(), "Draft save published")
                check(call("get $studio:drafts:index.tmpl").require_success().value == studio.draft.raw,
                      "Draft save did not use STATE")
                studio.key("p")
                check(call("get #SITE:index.tmpl").is_failure(), "Implicit publish")
                studio.key("p")
                check(call("get #SITE:index.tmpl").require_success().value == studio.draft.raw,
                      "Explicit publication failed")
                check(not studio.key("\x1b"), "Studio did not return to console")
                exact = studio.draft.raw
                call("set $studio:drafts:index.tmpl " + json.dumps(seed)).require_success()
                other = '<layout id="other"><row><monitor id="main" target="|"></row></layout>'
                check(call("site.open other.tmpl draft").is_failure(), "Cross-template draft read")
                check(call("site.publish other.tmpl").is_failure(), "Cross-template draft publish")
                call("set $studio:drafts:other.tmpl " + json.dumps(other)).require_success()
                check(call("site.open other.tmpl draft").require_success().value["draft"]["raw"] == other,
                      "Independent saved draft")
                check(call("site.open index.tmpl draft").require_success().value["draft"]["raw"] == seed,
                      "Saved draft projection")
                source_command("site.publish", "index.tmpl", exact).require_success()
                check(call("get #SITE:index.tmpl").require_success().value == exact and
                      call("get $studio:drafts:index.tmpl").require_success().value == seed,
                      "Exact publication used or changed another saved draft")
                check(source_command("site.publish", "index.tmpl", "<layout>").is_failure(),
                      "Invalid exact publication accepted")
                check(call("get #SITE:index.tmpl").require_success().value == exact,
                      "Invalid publication changed selected source")
            finally:
                view.close()
        finally:
            boot.close()


def test_definition_editor():
    import os
    import json
    from AIGMos import build, SOURCE_ROOT, default_exposes
    from system.lib.onboarding import (configuration, import_system_library,
        provision_user_libraries, library_bindings)
    from system.view.engine import ViewEngine, PanelRegistry
    from system.view.cs_host import ConsoleSession
    from system.view.definition_host import DefinitionSession, compose_definition
    if os.name != "posix":
        return
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        import_system_library(root, SOURCE_ROOT)
        provision_user_libraries(root)
        cfg = configuration(32, 32)
        cfg["state"]["bindings"].update(library_bindings())
        (root / "config").mkdir()
        (root / "config/config.json").write_text(json.dumps(cfg))
        (root / "config/exposes.json").write_text(json.dumps(default_exposes()))
        boot = build(root)
        try:
            boot.start()
            call = boot.execute
            console = ConsoleSession(call, boot.step, "Test")
            console.text = "/routine example"
            console.submit()
            check(console.definition_request == ("routine", "example"), "Definition request")
            routine = DefinitionSession(call, "routine", "example")
            routine.text = "missing.command"
            routine.key("\x13")
            check(call("get #R:example").is_failure(), "Invalid routine saved")
            routine.text = "get $example"
            routine.save()
            check(call("get #R:example").require_success().value == ["get $example"],
                  "Routine definition not saved")
            check(call("get &example").is_failure(), "Routine implicitly installed")
            routine.text = "missing.command"
            routine.key("\x13")
            check(call("get #R:example").require_success().value == ["get $example"],
                  "Invalid routine overwrote previous source")
            prompt = DefinitionSession(call, "prompt", "example")
            prompt.text = "Prompt text"
            prompt.save()
            check(call("get #P:example").require_success().value == "Prompt text",
                  "Prompt definition not saved")
            original = DefinitionSession(call, "routine", "system:coderunner.architecture")
            rejects(original.save, "read only")
            for session in (routine, prompt):
                template = (SOURCE_ROOT / "system/library/views" /
                            (session.mode + "_editor") / "view.tmpl").read_text()
                view = compose_definition(ViewEngine, PanelRegistry, template, session)
                try:
                    check(len(view.frames()) == 2, "Definition editor pane composition")
                finally:
                    view.close()
        finally:
            boot.close()


def test_metamodule_views():
    import os
    import json
    from AIGMos import build, SOURCE_ROOT, default_exposes
    from system.lib.onboarding import (configuration, import_system_library,
        provision_user_libraries, library_bindings)
    from system.library.commands.install import installed_views
    from system.lib.contracts.errors import Error
    from system.view.engine import resolve_template, parse_layout
    if os.name != "posix":
        return
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        import_system_library(root, SOURCE_ROOT)
        provision_user_libraries(root)
        for module in ("routine_editor", "prompt_editor", "layout_editor", "tool_editor",
                       "mcp_editor", "symbolic_memory", "alias_editor", "role_editor",
                       "chat_editor", "studio"):
            package = root / "library/metamodules" / module
            import shutil
            source = SOURCE_ROOT / "library/metamodules" / module
            shutil.copytree(source, package)
            for definition in (package / "views").iterdir():
                # Standalone REST SITE templates live in the package only;
                # the retained local View components have provisioned mirrors.
                if ((module == "routine_editor" and definition.name in ("index.tmpl", "library.tmpl"))
                        or (module == "prompt_editor" and definition.name == "index.tmpl")):
                    continue
                check(definition.read_bytes() == (root / "system/library/views" / module / definition.name).read_bytes(),
                      "MetaModule package and provisioned view differ")

        def package(module, children, raw):
            plan = {"module": module, "version": 2, "routines": {}, "prompts": [],
                    "events": {}, "runners": {}, "views": ["view.tmpl"], "components": children}
            path = root / "library/metamodules" / module
            path.mkdir()
            (path / "install.json").write_text(json.dumps(plan))
            view = path / "views"
            view.mkdir()
            (view / "view.tmpl").write_text(raw)

        combined = ('<layout title="Combined"><include src="routine_editor/view.tmpl">'
                    '<include src="prompt_editor/view.tmpl"></layout>')
        package("combined", ["routine_editor", "prompt_editor"], combined)
        package("undeclared", [], combined)
        package("bad_cycle", ["bad_cycle"], combined)
        package("cycle_a", ["routine_editor", "cycle_b"], combined)
        package("cycle_b", ["cycle_a"], combined)
        package("missing_child", ["routine_editor", "not_installed"], combined)
        package("diamond", ["combined", "routine_editor"], combined)
        package("missing_owned", [], (root / "library/metamodules/routine_editor/views/view.tmpl").read_text())
        owned = root / "library/metamodules/missing_owned/views/view.tmpl"
        mirror = root / "system/library/views/missing_owned"
        mirror.mkdir()
        (mirror / "view.tmpl").write_text(owned.read_text())
        owned.unlink()
        cfg = configuration(32, 32)
        cfg["state"]["bindings"].update(library_bindings())
        for symbol, filename in (("#REST", "rest.sqlite"), ("#MM", "mm.sqlite"), ("#SITE", "site.sqlite")):
            cfg["state"]["bindings"][symbol] = {"adapter": "sqlite", "config": {"path": filename}}
        cfg["exp"] = {"source": "lib", "path": "library/expressions"}
        (root / "library/expressions").mkdir(exist_ok=True)
        (root / "config").mkdir()
        (root / "config/config.json").write_text(json.dumps(cfg))
        (root / "config/exposes.json").write_text(json.dumps(default_exposes()))
        boot = build(root)
        try:
            boot.start()
            call = boot.execute
            check(call("install metamodule cycle_a").is_failure(), "Indirect component cycle admitted")
            check(call("install metamodule missing_child").is_failure(), "Missing dependency admitted")
            check(call("install routine_editor").is_failure(), "Untyped named installation admitted")
            check(call("install module routine_editor").is_failure(), "UserModule treated as MetaModule")
            check(call("get $system.install:modules").is_failure(), "Invalid component graph mutated records")
            check(call("install all site").is_failure(), "Implicit batch migration admitted")
            check(call("install all").is_failure(), "Batch admitted a component cycle")
            check(call("get $system.install:modules").is_failure(), "Invalid batch graph mutated records")
            check(call("install metamodule undeclared").is_failure(), "Undeclared include admitted")
            check(call("install metamodule bad_cycle").is_failure(), "Cycle admitted")
            check(call("install metamodule missing_owned").is_failure(), "Global view substituted for missing package source")
            for invalid in ("bad_cycle", "undeclared", "missing_owned", "cycle_a", "cycle_b", "missing_child"):
                shutil.rmtree(root / "library/metamodules" / invalid)
            result = call("install metamodule diamond").require_success().value
            check(result["modules"] == ["routine_editor", "prompt_editor", "combined", "diamond"],
                  "Named dependency DAG order or shared component deduplication")
            records = call("get $system.install:modules").require_success().value
            check(set(records) == set(result["modules"]), "Named install selected unrelated packages")
            check(call("install metamodule diamond").require_success().value == result,
                  "Named install not idempotent")
            studio = call("install metamodule studio").require_success().value
            check(studio["modules"][-1] == "studio" and "chat_editor" in studio["modules"],
                  "Named Studio install did not include its selected components")
            probe = root / "library/metamodules/batchprobe"
            (probe / "routines/nested").mkdir(parents=True)
            (probe / "routines/nested/main.cs").write_text("set $batchprobe:ran true\n")
            (probe / "views").mkdir()
            (probe / "views/view.tmpl").write_text(
                (root / "library/metamodules/routine_editor/views/view.tmpl").read_text())
            (probe / "install.json").write_text(json.dumps({
                "module": "batchprobe", "version": 2,
                "routines": {"&MM.batchprobe.main": "routines/nested/main.cs"},
                "prompts": [], "events": {"batchprobe:go": "batchprobe:main"},
                "runners": {"batchprobe:main": "&MM.batchprobe.main"},
                "views": ["view.tmpl"], "components": []}))
            result = call("install all").require_success().value
            check(call("get &MM.batchprobe.main").require_success().value ==
                  ["set $batchprobe:ran true"], "Batch routine not prepared")
            check(call("get $batchprobe:ran").is_failure(), "Batch executed a routine")
            order = result["modules"]
            check(result["installed"] and order.index("routine_editor") < order.index("combined")
                  and order.index("chat_editor") < order.index("studio"), "Batch component order")
            check(call("install all").require_success().value == result, "Batch reinstall differs")
            call("run.start batchprobe:main").require_success()
            call("event.emit batchprobe:go").require_success()
            call('set &MM.batchprobe.main --index 0 "set $batchprobe:new true"').require_success()
            check(call('set &MM.batchprobe.main --index 0 "missing.command"').is_failure(),
                  "Invalid indexed routine edit admitted")
            check(call("delete &MM.batchprobe.main --index 0").is_failure(),
                  "Installed runner admitted empty routine after index deletion")
            check(call("get &MM.batchprobe.main").require_success().value ==
                  ["set $batchprobe:new true"], "Rejected routine edit modified source")
            call("event.emit batchprobe:go").require_success()
            for _ in range(runner_round_steps(boot, 3)):
                check(not isinstance(boot.step(), Error), "Batch snapshot execution failed")
            check(call("get $batchprobe:ran").require_success().value is True
                  and call("get $batchprobe:new").require_success().value is True,
                  "TER did not retain old snapshot and admit edited snapshot")
            check(call("delete &MM.batchprobe.main").is_failure(), "Referenced routine deleted")
            call("install all").require_success()
            check(call("get &MM.batchprobe.main").require_success().value ==
                  ["set $batchprobe:new true"], "Reinstall overwrote edited routine")
            for module in ("routine_editor", "prompt_editor", "layout_editor", "tool_editor",
                           "mcp_editor", "symbolic_memory", "alias_editor", "role_editor",
                           "chat_editor"):
                call("install metamodule " + module).require_success()
            call("install metamodule combined").require_success()
            call("install metamodule combined").require_success()
            call("install metamodule studio").require_success()
            records = call("get $system.install:modules").require_success().value
            templates = installed_views(records, "combined")
            check(set(templates) == {"combined/view.tmpl", "routine_editor/view.tmpl",
                                    "routine_editor/index.tmpl", "routine_editor/library.tmpl",
                                    "prompt_editor/view.tmpl", "prompt_editor/index.tmpl"},
                  "Unselected view leaked")
            title, specs, _ = parse_layout(resolve_template(templates, "combined/view.tmpl"))
            check(title == "Combined" and len(specs) == 4, "Component view composition")
            check("undeclared" not in records and "bad_cycle" not in records, "Rejected plan persisted")
            opened = call("site.open index.tmpl").require_success().value
            check(opened["editor"]["raw"] ==
                  resolve_template(installed_views(records, "layout_editor"), "layout_editor/view.tmpl"),
                  "Installed layout host not selected")
            check(not opened["saved"] and "routine_editor/index.tmpl" in opened["templates"]
                  and "prompt_editor/index.tmpl" in opened["templates"]
                  and "index.tmpl" not in opened["templates"]
                  and call("get #SITE:index.tmpl").is_failure(),
                  "Installed SITE roots blocked or implicitly published root draft")
            check(call("site.open missing.tmpl").is_failure(),
                  "Missing non-root source admitted")
            selected = call("site.open routine_editor/index.tmpl").require_success().value
            check(selected["saved"] and selected["draft"]["raw"] ==
                  templates["routine_editor/index.tmpl"], "Installed SITE source not selected")
            check(call("get &combined:save").is_failure(), "View-only install admitted a routine")
            from system.view.engine import ViewEngine, PanelRegistry
            from system.view.layout_edit import LayoutDraft
            from system.view.studio_host import StudioSession, compose_workspace
            from system.view.definition_host import DefinitionSession
            from system.library.commands.site.support import symbol
            import curses
            workbench = resolve_template(installed_views(records, "studio"), "studio/workbench.tmpl")
            layout = StudioSession(call, LayoutDraft, symbol, "index.tmpl", False)
            routine = DefinitionSession(call, "routine", "example")
            prompt = DefinitionSession(call, "prompt", "example")
            view, controller = compose_workspace(ViewEngine, PanelRegistry, workbench, layout,
                                                 {"routine": routine, "prompt": prompt})
            try:
                check(len(view.frames()) == 9, "Actual independent editor pane composition")
                check(len(view.layout(160, 50)) == 9, "Shared workspace geometry")
                check(layout.workspace_active and not routine.workspace_active, "Initial focus")
                controller.key(curses.KEY_F6)
                check(routine.workspace_active and not layout.workspace_active, "Routine focus")
                routine.text = "get $example"
                controller.key(curses.KEY_F2)
                check(call("get #R:example").require_success().value == ["get $example"],
                      "Composed routine editor save")
                controller.key(curses.KEY_F6)
                check(prompt.workspace_active, "Prompt focus")
                prompt.text = "Composed prompt"
                controller.key(curses.KEY_F2)
                check(call("get #P:example").require_success().value == "Composed prompt",
                      "Composed prompt editor save")
                check(call("get #SITE:index.tmpl").is_failure(), "Workbench implicitly published layout")
            finally:
                view.close()
            tool = DefinitionSession(call, "tool", "analysis:compare")
            ref = "#T:analysis:compare"
            row = {
                "kind": "AIGMOS_TOOL", "protocol": "AIGMOS_TOOL_V1",
                "version": 1, "id": "analysis:compare", "status": "active",
                "summary": "Compare fixture",
                "handler": {"kind": "command_module", "ref": "state.eq",
                            "arguments": [{"literal": "$fixture"}, {"json": "expected"}]},
                "input_schema": {"type": "object", "properties": {"expected": {"type": "string"}},
                                 "required": ["expected"], "additionalProperties": False},
                "output_schema": {"type": "boolean"},
                "scope_contract": {"resources": ["$fixture"]},
                "effect_contract": {"effect_class": "read_only",
                                    "confirmation_policy": "none_when_role_granted", "dry_run_supported": True},
                "permission_contract": {"permissions": ["read"]},
                "runtime_limits": {"timeout_ms": 5000, "calls_per_minute": 4,
                                   "concurrency": 1, "max_payload_size": 1024,
                                   "max_output_size": 128, "retry": "none"},
                "audit_contract": {"required": True, "persistent": False}}
            tool.text = json.dumps(row)
            tool.save()
            check(call("get " + ref).require_success().value == row, "Tool definition save")
            bad = dict(row, handler=dict(row["handler"], ref="set"))
            check(call("tool.save " + json.dumps({"symbol": ref, "definition": row})).is_failure(),
                  "Retired Tool save command admitted")
            check(call("set " + ref + " " + json.dumps(bad)).is_failure(),
                  "Generic set bypassed Tool owner")
            call("set $fixture:bad_tool " + json.dumps(bad)).require_success()
            check(call("cp $fixture:bad_tool " + ref).is_failure(),
                  "Generic cp bypassed Tool owner")
            check(call("get " + ref).require_success().value == row, "Rejected tool overwrote source")
            mcp = DefinitionSession(call, "mcp", "filesystem:FS")
            endpoint = {"endpoint": "http://127.0.0.1:9999/mcp", "tools": ["read_file"]}
            mcp.text = json.dumps(endpoint)
            mcp.save()
            check(call("get #MCP:filesystem:FS").require_success().value == endpoint, "MCP definition save")
            check(call("mcp.save " + json.dumps({"symbol": "#MCP:filesystem:FS",
                       "definition": endpoint})).is_failure(),
                  "Retired MCP save command admitted")
            check(call("set #MCP:filesystem:FS " + json.dumps(
                dict(endpoint, endpoint="http://example.org:9999/mcp"))).is_failure(),
                  "Generic set bypassed MCP owner")
            from unittest.mock import patch
            from system.library.commands.mcp import discover as discovery
            methods = []
            def fake_rpc(session, method, params, notification=False):
                check(session.port == 9999, "Unselected MCP port")
                methods.append(method)
                if method == "initialize":
                    return {"protocolVersion": "2025-06-18"}
                if method == "tools/list":
                    return {"tools": [{"name": "read_file", "inputSchema": {"type": "object"}}]}
                return None
            with patch.object(discovery.Session, "rpc", fake_rpc):
                found = call("mcp.discover #MCP:filesystem:FS").require_success().value
            check(methods == ["initialize", "notifications/initialized", "tools/list"] and
                  found["missing"] == [] and found["tools"][0]["name"] == "read_file",
                  "MCP discovery called unexpected operation")
            memory = DefinitionSession(call, "memory", "demo:architecture")
            memory.text = '{"summary":"fixture"}'
            memory.save()
            check(call("get $project:demo:memory:architecture").require_success().value ==
                  {"summary": "fixture"}, "Project memory save")
            check(call("get $project:other:memory:architecture").is_failure(), "Project memory leaked")
            full = resolve_template(installed_views(records, "studio"), "studio/expanded.tmpl")
            view, controller = compose_workspace(ViewEngine, PanelRegistry, full, layout,
                {"routine": routine, "prompt": prompt, "tool": tool, "mcp": mcp, "memory": memory})
            try:
                check(len(view.frames()) == 15, "Extended independent editor pane composition")
                check(len(view.layout(160, 60)) == 15, "Extended shared geometry")
            finally:
                view.close()
            # Explicit selected local authoring projection uses existing
            # REST/CS in the cooperative scheduler, not a second runtime.
            from system.lib.contracts.errors import ErrorSystem
            from AIGMos import expose_options, make_definition_projection
            rejects(lambda: expose_options({"instances":{">webengine":{
                "type":"webengine","bind_ip":"0.0.0.0","port":8885,"authoring":True}},
                "boot_order":[]}), "Authoring requires explicit loopback WebEngine")
            projection = make_definition_projection(root, SOURCE_ROOT, 8885, ErrorSystem(),
                                              call, call)
            assets = projection.assets()
            check(b"AIGMos Studio" in assets["/"][1], "Local authoring shell")
            check(set(projection.docs) == {"layout_editor", "routine_editor", "prompt_editor",
                  "tool_editor", "mcp_editor", "symbolic_memory", "alias_editor",
                  "role_editor"}, "Missing or unexpected authoring selections")
            check("/lib/webengine/definition-editor.js" in assets, "Shared definition editor missing")
            mapping = projection.binding._mapping
            def item(editor, name):
                return "/rest/document/" + editor + "/item-" + name.encode("ascii").hex()
            discovery_route = item("mcp_editor", "filesystem:FS") + "/discover"
            routine_route = item("routine_editor", "#R:studio.example")
            prompt_route = item("prompt_editor", "studio.example")
            memory_route = item("symbolic_memory", "architecture")
            status, _ = mapping.handle("GET", discovery_route)
            check(status != 200, "Studio GET admitted discovery")
            methods.clear()
            with patch.object(discovery.Session, "rpc", fake_rpc):
                status, body = mapping.handle("POST", discovery_route, b"{}", "application/json")
            check(status == 200 and json.loads(body)["tools"][0]["name"] == "read_file"
                  and methods == ["initialize","notifications/initialized","tools/list"],
                  "Studio did not share MCP discovery boundary")
            status, body = mapping.handle("GET", routine_route)
            check(status == 200 and json.loads(body) == {"lines": [], "calls": {}}, "New routine draft projection")
            status, _ = mapping.handle("POST", routine_route,
                json.dumps("get $example\n").encode(), "application/json")
            check(status == 204 and call("get #R:studio.example").require_success().value ==
                  ["get $example"], "Routine line save")
            call("cp #R:studio.example &studio.example").require_success()
            scoped_route = item("routine_editor", "&MM.studio.fixture")
            status, _ = mapping.handle("POST", scoped_route,
                json.dumps("run &studio.example").encode(), "application/json")
            check(status == 204, "Entity routine save")
            status, body = mapping.handle("GET", "/rest/document/routine_editor/list")
            listing = json.loads(body)
            check(status == 200 and {"name":"studio","prefix":"&MM.studio."} in listing["entities"]
                  and {"name":"&MM.studio.fixture","read_only":False} in listing["items"],
                  "Entity routine inventory")
            status, body = mapping.handle("GET", scoped_route)
            check(status == 200 and json.loads(body) == {"lines":["run &studio.example"], "calls":{
                  "run &studio.example":{"target":"&studio.example","document":{"lines":["get $example"],"calls":{}}}}},
                  "Native literal subroutine projection")
            status, _ = mapping.handle("POST", prompt_route,
                json.dumps("Draft prompt").encode(), "application/json")
            check(status == 204 and call("get #P:studio.example").require_success().value ==
                  "Draft prompt", "Prompt projection save")
            status, _ = mapping.handle("POST", memory_route,
                b'{"value":7}', "application/json")
            check(status == 204 and call("get $studio:memory:architecture").require_success().value ==
                  {"value":7}, "Module-owned memory")
            status, _ = mapping.handle("POST", "/rest/document/unknown",
                b'{"anything":1}', "application/json")
            check(status != 204, "Unselected route admitted")
            status, _ = mapping.handle("POST", routine_route,
                json.dumps("unselected.command").encode(), "application/json")
            check(status != 204 and call("get #R:studio.example").require_success().value ==
                  ["get $example"], "Invalid routine replaced saved value")
            (root / "library/metamodules/combined/views/view.tmpl").write_text("<layout>")
            check(call("install metamodule combined").is_failure(), "Modified original replaced snapshot")
            check(call("get $system.install:modules").require_success().value == records,
                  "Rejected source changed installed snapshots")
        finally:
            boot.close()
        boot = build(root)
        try:
            boot.start()
            after = boot.execute("get $system.install:modules").require_success().value
            check(after == records, "Installed snapshots lost on restart")
            check(boot.execute("get $project:demo:memory:architecture").require_success().value ==
                  {"summary": "fixture"}, "Symbolic memory did not persist")
            check(resolve_template(installed_views(after, "combined"), "combined/view.tmpl")
                  == resolve_template(templates, "combined/view.tmpl"), "Source replay on restart")
        finally:
            boot.close()


def test_metamodule_chat_composition():
    """Selected MetaModule integration: Q, CS, definitions and SITE boundaries.

    The installed chat package is a fixture, not an Expose requirement.
    """
    import os
    import json
    import shutil
    import socket
    import threading
    import time
    import http.client
    from AIGMos import build, SOURCE_ROOT, default_exposes, expose_options, edit_local_provider, setup_local_editors, setup_local_chat, select_local_q_model
    from system.lib.onboarding import (configuration, import_system_library, provision_user_libraries,
                                       library_bindings, base_library_bindings)
    from system.lib.build.local_profile import Q_CP_ROOTS
    if os.name != "posix":
        return
    selected = selection(real_snapshot(), "CP", ROOTS + Q_CP_ROOTS)
    check("system/cm/q/worker.py" in selected["selected"], "Selected Q closure")
    check("system/cm/accesscore/engine.py" not in selected["selected"], "Local Q selected AC")
    from system.library.expose.site_projection import SiteProjection
    from system.lib.contracts.errors import ErrorSystem
    operations = []
    def unavailable(line):
        operations.append(line)
        raise AssertionError("Public authoring reached CS")
    projection = SiteProjection(8886, ErrorSystem(), unavailable, unavailable,
        lambda: (None, {"/":[("chat","chat",{"alias":"default"}),
                             ("tool_editor","tool",{"alias":"default"}),
                             ("button","actions",{"label":"Tools","popup":"/#tool"}),
                             ("chat_export","export",{"alias":"default"})]}),
        lambda site, projectors, **options: projectors,
        {"default":{"label":"Jeeves","tool_scope":"#T:jeeves_chat","mcp_scope":"#MCP:jeeves_chat"}},
        {}, {"public":{"bind_ip":"0.0.0.0","scheme":"https","host":"example.test"}},
        definitions_enabled=True)
    projection.binding.prepare_share("public")
    projected = projection.project()["/"]
    check(projected["chat"]["definition_editors"] == [] and "tool" not in projected
          and "actions" not in projected and "export" not in projected,
          "Public SITE projected authoring")
    public_mapping = projection.binding._mapping
    check(public_mapping.handle("GET", "/rest/panel/0/tools")[0] != 200 and
          public_mapping.handle("POST", "/rest/panel/0/mcp_discover", b'"fs"', "application/json")[0] != 200
          and not operations, "Public authoring invoked CS")
    check(public_mapping.handle("GET", "/rest/diagnostics/errors")[0] != 200,
          "Public SITE disclosed BOOT diagnostics")
    from system.hc.cs.outcome import success
    deleted = []
    runtime_rows = {"first":{"label":"First","root":"#BOT.first"},
                    "obsolete":{"label":"Obsolete","root":"#BOT.obsolete"}}
    def delete_selected(line):
        deleted.append(line)
        runtime_rows.pop(line.removeprefix("delete #BOT."))
        return success()
    deletion = SiteProjection(8886, ErrorSystem(), delete_selected, unavailable,
        lambda: (None, {"/":[("chat_navigation","chats",{"alias":"default"})]}),
        lambda site, projectors, **options: projectors,
        lambda: runtime_rows, {}, site_identity="first")
    nav = deletion.project()["/"]["chats"]
    nav_path = "/rest/panel/" + nav["route"] + "/"
    mapping = deletion.binding._mapping
    check(mapping.handle("POST", nav_path + "delete", b'{"name":"first"}', "application/json")[0] != 204,
          "Default SITE deletion admitted")
    check(mapping.handle("POST", nav_path + "delete", b'{"name":"obsolete"}', "application/json")[0] == 204
          and deleted == ["delete #BOT.obsolete"], "Chat deletion bypassed canonical CS")
    check(mapping.handle("POST", nav_path + "delete", b'{"name":"obsolete"}', "application/json")[0] != 204,
          "Deleted selection still admitted")
    reads = []
    def selected_history(line):
        reads.append(line)
        return success({"1":{"prompt":"other","response":"reply","done":1}})
    independent = SiteProjection(8886, ErrorSystem(), unavailable, selected_history,
        lambda: (None, {"/":[("button","one",{"label":"Prompts","popup":"/#p"}),
                             ("button","two",{"label":"Tools","popup":"/#t"}),
                             ("chat_export","export",{"alias":"other"}),
                             ("prompt_editor","p",{"alias":"default"}),
                             ("tool_editor","t",{"alias":"other"})]}),
        lambda site, projectors, **options: projectors,
        {"default":{"label":"First","history":"$Q:first:history","prompt_scope":"#P:first"},
         "other":{"label":"Second","history":"$Q:second:history","tool_scope":"#T:second"}},
        {}, definitions_enabled=True)
    selected = independent.project()["/"]
    check(selected["one"]["popup"] == {"page":"/","panel":"p"}
          and selected["two"]["popup"] == {"page":"/","panel":"t"},
          "Explicit popup destination")
    mapping = independent.binding._mapping
    from system.lib.contracts.errors import Error
    try:
        independent.errors.fail("FIXTURE_DIAGNOSTIC", "Fixture diagnostic", "TEST")
    except Error:
        pass
    before = independent.errors.snapshot()
    code, payload = mapping.handle("GET", "/rest/diagnostics/errors")
    report = json.loads(payload)
    check(code == 200 and report["records"] == before and report["omitted"] == 0,
          "Local diagnostics did not project original error buffer")
    check(independent.errors.snapshot() == before and not reads,
          "Reading diagnostics changed error buffer or invoked CS")
    check(mapping.handle("POST", "/rest/diagnostics/errors", b"{}", "application/json")[0] != 204,
          "Diagnostic projection acquired write authority")
    one = "/rest/panel/" + selected["one"]["route"] + "/history"
    two = "/rest/panel/" + selected["two"]["route"] + "/history"
    export = "/rest/panel/" + selected["export"]["route"] + "/history"
    check(mapping.handle("GET", one)[0] != 200 and mapping.handle("GET", two)[0] != 200 and not reads,
          "Popup trigger read history")
    check(mapping.handle("GET", export)[0] == 200 and reads == ["get $Q:second:history"],
          "Selected export read a sibling history")
    # Same SITE projection for RW and RO; scope and optimistic snapshot are
    # checked by the backend before invoking ordinary CS publication.
    state_values = {"#BOT:SM:note": "old", "#R:system:fixture": "read only",
                    "$fixture": 9, "$system.install:modules": {}, "&fixture": [1, 2, 3]}
    symbol_writes = []
    def symbol_read(line):
        head, ref = line.split(" ", 1)
        if head == "ls":
            return success([key for key in state_values if key.startswith(ref[:-1])])
        if ref == "$system.install:modules":
            return success({})
        if head in ("get", "cat"):
            return success(state_values[ref])
        raise AssertionError("Unexpected symbol read")
    def symbol_write(line):
        symbol_writes.append(line)
        return success()
    symbols = SiteProjection(8886, ErrorSystem(), symbol_write, symbol_read,
        lambda: (None, {"/":[("symboleditor","rw",{"symbol":"#BOT:SM"}),
                             ("symbolviewer","ro",{"symbol":"#BOT:SM"}),
                             ("symboleditor","array",{"symbol":"&fixture"}),
                             ("symboleditor","tree",{"symbol":"#"}),
                             ("symboleditor","flat",{"symbol":"$"}),
                             ("symboleditor","arrays",{"symbol":"&"})]}),
        lambda site, projectors, **options: projectors, {}, {})
    panel = symbols.project()["/"]
    symbol_mapping = symbols.binding._mapping
    def symbol_post(panel_id, operation, payload):
        return symbol_mapping.handle("POST", "/rest/panel/" + panel[panel_id]["route"] + "/" + operation,
                                     json.dumps(payload).encode(), "application/json")[0]
    change = {"name":"#BOT:SM:note","value":"new","present":True,"expected":"old"}
    check(symbol_post("rw", "save", change) == 204 and
          symbol_writes == ['set #BOT:SM:note "new"'], "Selected symbol mutation")
    check(symbol_post("ro", "save", change) != 204 and
          symbol_post("rw", "save", dict(change, expected="stale")) != 204 and
          symbol_post("rw", "save", dict(change, name="#BOT.SMother:note")) != 204 and
          len(symbol_writes) == 1, "RO, stale or sibling symbol write reached CS")
    check(symbol_post("array", "save", {"name":"&fixture","value":[1,3],"expected":[1,2,3],"present":True}) == 204 and
          json.loads(symbol_writes[-1].split(" ", 2)[2]) == [1,3], "Ordered array publication")
    check(symbols._symbol_read(None, None, panel["tree"]["route"]).value ==
          [{"name":"#BOT:SM:note","read_only":False},{"name":"#R:system:fixture","read_only":True}],
          "Root tree did not distinguish dedicated owner")
    check(symbol_post("tree", "save", dict(change, name="#R:system:fixture", expected="read only")) != 204
          and symbol_post("tree", "save", dict(change, name="$fixture", expected=9)) != 204,
          "Root tree escaped its namespace or dedicated owner")
    check(symbol_post("flat", "save", {"name":"$fixture","value":10,"expected":9,"present":True}) == 204
          and symbol_writes[-1] == "set $fixture 10", "Flat namespace did not reuse native CS")
    check(symbol_post("arrays", "save", {"name":"&fixture","value":[3,1],"expected":[1,2,3],"present":True}) == 204
          and json.loads(symbol_writes[-1].split(" ", 2)[2]) == [3,1], "Array namespace did not reuse native CS")
    digest = "a" * 64
    alternate = "b" * 64
    other_digest = "c" * 64
    queued_a_started = threading.Event()
    clear_started = threading.Event()
    world_release = threading.Event()
    expected_system = None
    class Provider:
        tool_streaming = True
        def __init__(self, alias):
            self.alias = alias
        def installed(self):
            if self.alias == "second":
                return {("fixture:second", other_digest): {"parameter_size": "20B", "quantization": "Q4", "size_bytes": 1234, "digest": other_digest}}
            return [("fixture", digest), ("fixture:second", alternate)]
        def check_pin(self, profile):
            return profile["provider"] == self.alias and (profile["model"], profile["digest"]) in self.installed()
        def invoke(self, request, deadline):
            raise AssertionError("Unexpected structured inference")
        def chat(self, request, deadline):
            payload = request["messages"][-1]["content"]
            prompt_text = payload.rsplit("\n>Q< ", 1)[-1]
            assert "private-debug" not in payload
            if prompt_text in ("qc parity", "qc empty"):
                assert request["role"]["system"] == ""
                assert len(request["messages"]) == 1
            elif prompt_text == "inert capability text":
                assert request["role"]["role_id"] == "coder_tools"
                assert "#T:coder:shared_list" in request["role"]["system"]
            elif prompt_text in ("coder-test", "discard"):
                if prompt_text == "discard":
                    clear_started.set()
                assert request["role"]["role_id"] == "coder"
                assert "#T:coder:shared_list" not in request["role"]["system"]
            else:
                assert request["role"]["role_id"] == ("toolstage" if prompt_text == "composed stage" else "jeeves")
            profile = request["profile"]
            assert self.check_pin(profile)
            if prompt_text in ("next", "provider-next", "runner", "queued-a"):
                assert profile["model"] == "fixture:second" and profile["num_ctx"] == 8192
                assert profile["max_tokens"] == 2048
            if prompt_text in ("provider-next", "runner", "queued-a"):
                assert profile["provider"] == "second" and profile["digest"] == other_digest
            if prompt_text == "queued-a":
                queued_a_started.set()
            if prompt_text == "queued-b":
                assert profile["model"] == "fixture" and profile["num_ctx"] == 4096
            if prompt_text == "world":
                assert request["role"]["system"].endswith("MODE = fixture")
                assert world_release.wait(8), "Pending-prompt inspection timed out"
            if prompt_text == "after-restart":
                assert expected_system and expected_system in request["role"]["system"]
            if prompt_text == "setup-stage":
                assert "MCP results received" in request["role"]["system"]
                assert "You are Jeeves" in request["role"]["system"]
                assert "#BOT.SMother:note" in request["role"]["system"]
                assert "#BOT.setup_fixture:chat" in request["role"]["system"]
                assert "private sibling" not in request["role"]["system"]
            return {"request_id": request["request_id"], "model": profile["model"],
                    "digest": profile["digest"], "text": "Hello " + prompt_text,
                    "usage": {"prompt_eval_count": 40, "eval_count": 5, "eval_duration": 1000000000}}

        def tool_turn(self, request, deadline, append=None):
            result = self._tool_turn(request, deadline)
            if request["profile"]["stream"]:
                assert callable(append)
                if result["text"] is not None:
                    append("response", result["text"])
            return result

        def _tool_turn(self, request, deadline):
            profile = request["profile"]
            assert self.check_pin(profile)
            result = {"request_id": request["request_id"], "model": profile["model"],
                      "digest": profile["digest"], "completion_tokens": 5,
                      "usage": {"prompt_eval_count": 40, "eval_count": 5}}
            if request["messages"][0]["content"] == "mcp stage" or (request["messages"][0]["content"] in ("composed stage", "setup-stage") and len(request["tools"]) == 2):
                assert len(request["tools"]) == 2
                count = sum(row["role"] == "tool" for row in request["messages"])
                if count:
                    assert json.loads(request["messages"][-1]["content"]) == {"content": [{"type": "text", "text": "port " + str((9997, 9999)[count - 1])}]}
                if count == 2:
                    return dict(result, text="MCP results received", call=None)
                return dict(result, text=None, call={"id": "mcp_" + str(count), "name": "t" + str(count), "arguments": {}})
            if request["messages"][-1]["role"] == "user":
                assert len(request["tools"]) == 1
                return dict(result, text=None, call={"id": "fixture_1", "name": "t0", "arguments": {}})
            assert request["messages"][-1] == {"role": "tool", "id": "fixture_1", "content": '["note"]'}
            return dict(result, text="Listed shared memory", call=None)

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        import_system_library(root, SOURCE_ROOT)
        provision_user_libraries(root)
        package = root / "library/metamodules/jeeves_chat"
        shutil.copytree(SOURCE_ROOT / "library/metamodules/jeeves_chat", package)
        # The package owns the actual SITE pages; no test-only panel ordering.
        cfg = configuration(32, 32)
        cfg["state"]["bindings"].update(base_library_bindings())
        cfg["state"]["bindings"]["#SITE"] = {"adapter": "sqlite", "config": {"path": "site.sqlite"}}
        cfg["state"]["bindings"]["#BOT"] = {"adapter": "sqlite", "config": {"path": "bot.sqlite"}}
        from system.lib.onboarding import role_library_bindings
        cfg["state"]["bindings"].update(role_library_bindings())
        (root / "config").mkdir()
        (root / "config/config.json").write_text(json.dumps(cfg))
        with socket.socket() as reserve:
            reserve.bind(("127.0.0.1", 0))
            port = reserve.getsockname()[1]
        catalog = default_exposes()
        catalog["instances"][">jeeves_chat"] = {"type": "webengine", "bind_ip": "127.0.0.1",
            "port": port, "site": "#SITE:jeeves_chat", "interactive": True}
        invalid = json.loads(json.dumps(catalog))
        invalid["instances"][">jeeves_chat"]["bind_ip"] = "0.0.0.0"
        rejects(lambda: expose_options(invalid), "Interactive SITE requires loopback")
        (root / "config/exposes.json").write_text(json.dumps(catalog))
        setup_local_editors(root)
        migrated_editors = json.loads((root / "config/config.json").read_text())
        check(all(migrated_editors["state"]["bindings"][name] == spec
                  for name, spec in library_bindings().items()), "Extended editor mount migration")
        setup_local_editors(root)
        check(json.loads((root / "config/config.json").read_text()) == migrated_editors, "Editor setup not idempotent")
        # A fresh chat setup explicitly selects the same declared editor
        # library closure; no separate --setup-editors required.
        from unittest.mock import patch
        (root / "config/config.json").write_text(json.dumps(cfg))
        with patch("AIGMos.local_provider_adapters", return_value={"ollama": Provider("ollama")}):
            setup_local_chat(root, "jeeves_chat", "fixture", port=port, context=4096, max_tokens=1024)
        chat_setup = json.loads((root / "config/config.json").read_text())
        check(all(chat_setup["state"]["bindings"][name] == spec
                  for name, spec in library_bindings().items()), "Chat setup omitted declared tool/MCP mounts")
        (root / "config/q.json").write_text(json.dumps({"default": {"provider": "ollama",
            "model": "fixture", "digest": digest, "num_ctx": 4096, "max_tokens": 1024,
            "timeout_seconds": 10, "stream": False, "think": False, "view_thinking": False}}))
        legacy_q = json.loads((root / "config/q.json").read_text())
        edit_local_provider(root, "second", 11435)
        migrated_q = json.loads((root / "config/q.json").read_text())
        check(migrated_q["profiles"] == legacy_q and migrated_q["providers"] ==
              {"ollama":{"type":"ollama","port":11434}, "second":{"type":"ollama","port":11435}},
              "Provider migration changed model defaults")
        rejects(lambda: edit_local_provider(root, "second", 0), "Invalid local provider alias or port")
        check(json.loads((root / "config/q.json").read_text()) == migrated_q, "Rejected provider edit mutated owner")
        providers = {alias: Provider(alias) for alias in ("ollama", "second")}
        select_local_q_model(root, "coder", "fixture:second", context=8192, max_tokens=2048,
                             provider=providers["second"], provider_alias="second")
        select_local_q_model(root, "e4b", "fixture", provider=providers["ollama"])
        alias_doc = json.loads((root / "config/q.json").read_text())
        check(alias_doc["profiles"]["default"] == legacy_q["default"]
              and alias_doc["profiles"]["coder"]["provider"] == "second"
              and alias_doc["profiles"]["coder"]["digest"] == other_digest,
              "Model alias creation changed fallback or lost provider pin")
        boot = build(root, q_provider=providers)
        errors = []
        finished = threading.Event()
        def request(path, value=None):
            client = http.client.HTTPConnection("127.0.0.1", port, timeout=3)
            try:
                client.request("GET" if value is None else "POST", path,
                    body=None if value is None else json.dumps(value),
                    headers={} if value is None else {"Content-Type": "application/json"})
                result = client.getresponse()
                return result.status, result.read()
            finally:
                client.close()
        def browser():
            try:
                status, data = request("/lib/webengine/site-data.js")
                check(status == 200 and b"Jeeves" in data and b"$Q:" not in data,
                      "SITE projector leaked symbolic bindings")
                snapshot = json.loads(json.loads(data.decode("ascii").removeprefix(
                    "export default JSON.parse(").removesuffix(");\n")))
                panels = [row for page in snapshot["projectors"].values() for row in page.values()]
                check("/settings" in snapshot["layouts"] and "/memory" in snapshot["layouts"],
                      "Declared Settings and Shared Memory pages not published")
                check(snapshot["projectors"]["/settings"]["settings"]["kind"] == "chat_settings",
                      "Settings page lost its selected projector")
                memory = "/rest/panel/" + snapshot["projectors"]["/memory"]["shared_memory"]["route"] + "/"
                check(json.loads(request(memory + "list")[1]) == ["#BOT:SM:note"],
                      "Viewer leaked sibling prefix or lost selected symbol")
                item = "item-" + "#BOT:SM:note".encode("ascii").hex()
                check(json.loads(request(memory + item)[1]) == "shared", "Selected viewer read")
                sibling = "item-" + "#BOT.SMother:note".encode("ascii").hex()
                check(request(memory + sibling)[0] != 200, "Viewer read sibling prefix")
                check(request(memory + item, "bad")[0] != 204, "Viewer write admitted")
                def route(kind):
                    selected = [row["route"] for row in panels if row["kind"] == kind
                                and (kind != "symbolviewer" or row.get("chat") is True)]
                    check(len(selected) == 1, "Expected exactly one selected " + kind)
                    return "/rest/panel/" + selected[0] + "/"
                viewer, cs, settings, provider, tools, mcp_route, prompts, routines = (
                    route(kind) for kind in ("symbolviewer", "cs", "chat_settings",
                        "provider_alias", "tool_editor", "mcp_editor", "prompt_editor", "routine_editor"))
                export_route = route("chat_export")
                triggers = [row for row in panels if row["kind"] == "button"]
                check(len(triggers) == 7 and
                      {snapshot["projectors"][row["popup"]["page"]][row["popup"]["panel"]]["kind"]
                       for row in triggers} == {"prompt_editor", "tool_editor", "mcp_editor",
                           "routine_editor", "chat_settings", "provider_alias", "chat_export"},
                      "SITE popup destinations")
                for trigger in triggers:
                    address = "/rest/panel/" + trigger["route"] + "/"
                    check(request(address + "send", "bad")[0] != 204
                          and request(address + "tool_commands")[0] != 200
                          and request(address + "history")[0] != 200,
                          "Popup trigger acquired execution or history authority")
                check(request(export_route + "history", {})[0] != 204, "Export acquired write authority")
                check(request(settings + "prompts")[0] != 200, "Run settings acquired prompt editor")
                check(request(settings + "list")[0] != 200, "Run settings acquired definition inventory")
                status, payload = request(routines + "save", {"name":"&MM.jeeves_chat.fixture.task", "value":"get $fixture"})
                check(status == 204, "Native routine save: HTTP " + str(status) + " " + repr(payload))
                status, payload = request(routines + "list")
                check(status == 200, "Native routine inventory: HTTP " + str(status) + " " + repr(payload))
                check(request(routines + "routines")[0] != 200, "Retired routine inventory route admitted")
                rows = [item for item in json.loads(payload) if item["name"] == "&MM.jeeves_chat.fixture.task"]
                check(len(rows) == 1, "Saved native routine missing or duplicated")
                status, payload = request(routines + "item-" + rows[0]["name"].encode("ascii").hex())
                check(status == 200 and json.loads(payload) == {"lines":["get $fixture"],"calls":{}}, "Native routine read")
                installed = [
                    item for item in json.loads(request(routines + "list")[1])
                    if item["name"] == "&MM.jeeves_chat.chat"]
                check(len(installed) == 1 and not installed[0]["read_only"],
                      "Installed runner source not editable")
                original_routine = json.loads(request(routines + "item-" + installed[0]["name"].encode("ascii").hex())[1])["lines"]
                edited = ["get $fixture", *original_routine]
                check(request(routines + "save", {"name":installed[0]["name"], "value":"\n".join(edited)})[0] == 204,
                      "Installed routine save failed")
                check(json.loads(request(routines + "item-" + installed[0]["name"].encode("ascii").hex())[1])["lines"] == edited,
                      "Installed routine edit not published")
                check(request(routines + "save", {"name":installed[0]["name"], "value":"\n".join(original_routine)})[0] == 204,
                      "Restore installed fixture routine")
                check(request(routines + "save", {"name":"&MM.other.foreign", "value":"get $fixture"})[0] != 204,
                      "Foreign entity routine write admitted")
                check(request(routines + "delete", {"name":installed[0]["name"]})[0] != 204,
                      "Installed runner source deleted")
                check(request(routines + "item-" + installed[0]["name"].encode("ascii").hex())[0] == 200,
                      "Rejected delete lost installed routine")
                check(request(routines + "delete", {"name":"&MM.jeeves_chat.fixture.task"})[0] == 204,
                      "Owned native routine delete")
                check(not any(item["name"] == "&MM.jeeves_chat.fixture.task" for item in
                              json.loads(request(routines + "list")[1])), "Deleted routine still listed")

                check(request("/rest/panel/999/send", "bad")[0] == 404, "Unknown panel admitted")
                check(request(cs + "execute", "run set $fixture 42")[0] == 200, "CS command not dispatched")
                check(request(viewer + "execute", "run get $fixture")[0] != 200, "Viewer acquired CS write")
                status, payload = request(tools + "tool_commands")
                check(status == 200 and {"get", "ls", "cat"}.issubset(json.loads(payload))
                      and not {"set", "delete", "qc", "run"}.intersection(json.loads(payload)),
                      "Tool handler command inventory did not honor effects")
                check(request(mcp_route + "tool_commands")[0] != 200, "MCP acquired tool handler inventory")
                status, payload = request(tools + "item-" + "example".encode("ascii").hex())
                check(status == 200 and json.loads(payload)["id"] == "jeeves_chat:example",
                      "Owned tool starter")
                tool = json.loads(payload)
                check(tool["status"] == "inactive" and tool["handler"]["ref"] == "ls"
                      and tool["scope_contract"]["resources"] == ["#BOT:SM"],
                      "Local native tool draft does not match allowed runtime resource")
                check(request(tools + "save", {"name":"example","value":tool})[0] == 204,
                      "Jeeves tool save")
                check(request(tools + "list")[0] == 200 and
                      json.loads(request(tools + "list")[1]) == ["example"], "Tool inventory")
                bad = dict(tool, handler=dict(tool["handler"], ref="set"))
                check(request(tools + "save", {"name":"example","value":bad})[0] != 204,
                      "Write handler admitted")
                check(request(tools + "save", {"name":"system:unsafe","value":tool})[0] != 204,
                      "Cross-scope tool save")
                check(json.loads(request(tools + "item-" + "example".encode("ascii").hex())[1]) == tool, "Rejected tool mutated definition")
                nested = dict(tool, id="jeeves_chat:group:nested")
                check(request(tools + "save", {"name":"group:nested","value":nested})[0] == 204,
                      "Nested tool save")
                check(json.loads(request(tools + "list")[1]) == ["example", "group:nested"],
                      "Canonical nested tool inventory")
                check(json.loads(request(tools + "item-" + "group:nested".encode("ascii").hex())[1]) == nested,
                      "Nested tool read")
                check(request(tools + "delete", {"name":"group:nested"})[0] == 204,
                      "Nested tool delete")
                check(request(tools + "send", "bad")[0] != 204, "Tool projector acquired chat route")
                check(request(tools + "delete", {"name":"example"})[0] == 204, "Owned tool delete")
                check(request(tools + "list")[1] == b"[]", "Tool not deleted")
                mcp = {"endpoint":"http://127.0.0.1:9999/mcp","tools":["read_file","missing"]}
                check(request(mcp_route + "save", {"name":"fs","value":mcp})[0] == 204, "Owned MCP save")
                check(request(mcp_route + "save", {"name":"fs","value":dict(mcp, endpoint="http://example.test:9999/mcp")})[0] != 204,
                      "External MCP endpoint admitted")
                check(request(mcp_route + "mcp_discover")[0] != 200, "GET triggered MCP discovery")
                code, payload = request(mcp_route + "mcp_discover", "fs")
                found = json.loads(payload)
                check(code == 200 and found["missing"] == ["missing"] and found["tools"][0]["name"] == "read_file",
                      "MCP discovery projection")
                check(json.loads(request(mcp_route + "item-" + "fs".encode("ascii").hex())[1]) == mcp, "Discovery modified selection")
                check(request(mcp_route + "save", {"name":"example","value":tool})[0] != 204,
                      "MCP projector acquired tool mutation")
                check(request(tools + "tool_save", {"name":"example","definition":tool})[0] != 204,
                      "Retired mutation route admitted")
                check(request(mcp_route + "mcp_selected")[0] != 200, "Removed grant inventory still reachable")
                check(request(mcp_route + "mcp_bind", "fs")[0] != 204, "Removed bind route still reachable")
                check(request(mcp_route + "save", {"name":"fs","value":dict(mcp, tools=["read_file"])})[0] == 204,
                      "MCP definition selection save")
                check(request(mcp_route + "delete", {"name":"fs"})[0] == 204, "Owned MCP delete")
                check(request(prompts + "save", {"name":"#P:bot:systemp:fixture","value":"MODE = fixture"})[0] == 204,
                      "Owned prompt save")
                check(request(prompts + "save", {"name":"fixture","value":"bad"})[0] != 204,
                      "Bare prompt alias accepted")
                status, payload = request(prompts + "list")
                data = json.loads(payload)
                check(status == 200 and data["write_root"] == "#P:bot:systemp"
                      and data["capability_scopes"] == ["#MCP:jeeves_chat", "#T:jeeves_chat"]
                      and "#P:bot:systemp:fixture" in data["names"],
                      "Saved prompt identity changed between save and inventory")
                check(request(prompts + "save", {"name":"#P:system:bot:systemp:development","value":"bad"})[0] != 204,
                      "System prompt mutable")
                check(request(prompts + "save", {"name":"#P:bot:systemp:group:nested","value":"NESTED"})[0] == 204,
                      "Nested prompt save")
                status, payload = request(prompts + "list")
                check(status == 200 and "#P:bot:systemp:group:nested" in json.loads(payload)["names"], "Nested prompt inventory")
                check(json.loads(request(prompts + "item-" + "#P:bot:systemp:group:nested".encode("ascii").hex())[1]) == "NESTED",
                      "Nested prompt read")
                check(request(prompts + "prompt_bind", "#P:bot:systemp:group:nested")[0] == 204, "Nested prompt binding")
                check(request(prompts + "delete", {"name":"#P:bot:systemp:group:nested"})[0] != 204, "Active prompt deleted")
                check(request(prompts + "prompt_collection", "$custom_prompts")[0] == 204, "Custom flat prompt collection")
                check(request(prompts + "save", {"name":"$custom_prompts:custom","value":"CUSTOM"})[0] == 204,
                      "Custom prompt save")
                status, payload = request(prompts + "list")
                check(status == 200 and json.loads(payload)["write_root"] == "$custom_prompts",
                      "Selected custom write root not projected")
                check(request(prompts + "save", {"name":"$unselected:custom","value":"bad"})[0] != 204,
                      "Unselected prompt scope accepted")
                check(request(prompts + "save", {"name":"$custom_prompts:nested:name","value":"bad"})[0] != 204,
                      "Flat prompt collection accepted nested name")
                check(request(prompts + "prompt_bind", "$custom_prompts:custom")[0] == 204, "Custom prompt binding")
                check(request(prompts + "prompt_collection", "")[0] != 204, "Active custom collection silently discarded")
                check(request(prompts + "prompt_bind", "")[0] == 204, "Custom prompt unbind")
                check(request(prompts + "delete", {"name":"$custom_prompts:custom"})[0] == 204, "Custom prompt delete")
                check(request(prompts + "prompt_collection", "#P:custom_prompts")[0] == 204,
                      "Custom hierarchy collection")
                check(request(prompts + "save", {"name":"#P:custom_prompts:group:prompt","value":"CUSTOM"})[0] == 204,
                      "Custom hierarchical prompt save")
                check(request(prompts + "prompt_collection", "#BOT")[0] == 204, "Protected collection selection")
                check(request(prompts + "save", {"name":"#BOT.jeeves_chat:system","value":"bad"})[0] != 204,
                      "Prompt editor crossed BOT owner")
                check(request(prompts + "prompt_collection", "")[0] == 204, "Restore default prompt list")
                check(request(prompts + "prompt_bind", "#P:bot:systemp:fixture")[0] == 204, "Prompt binding")
                check(request(prompts + "delete", {"name":"#P:bot:systemp:group:nested"})[0] == 204, "Nested prompt delete")
                status, payload = request(prompts + "list")
                check(status == 200 and json.loads(payload)["active"] == "#P:bot:systemp:fixture", "Prompt inventory")
                # Keep the selected fixture for the actual provider assertion.
                status, payload = request(cs + "prompts")
                check(status == 200 and json.loads(payload)["active"] == "#P:bot:systemp:fixture", "Compact prompt selector")
                check(request(cs + "prompt_bind", "#P:bot:systemp:fixture")[0] == 204, "Compact prompt binding")
                check(request(cs + "save", {"name":"unexpected","value":"bad"})[0] != 204,
                      "Compact composer acquired structural editor")
                check(request(cs + "execute", {"command":"set $fixture:human true"})[0] == 200,
                      "Explicit human Run not admitted")
                status, payload = request(cs + "execute", {"command":"get $fixture:human"})
                check(status == 200 and json.loads(payload) is True, "Human Run did not use ordinary CS")
                status, payload = request(settings + "roles")
                roles = json.loads(payload)
                check(status == 200 and roles["active"] == "#ROLE:system:jeeves"
                      and any(row["name"] == "#ROLE:system:jeeves" and row["tool_grants"] == []
                              for row in roles["roles"]), "Chat role/grant projection missing")
                check(request(settings + "role_select", "#ROLE:missing")[0] != 204, "Unselected role admitted")
                check(request(tools + "role_select", "#ROLE:system:jeeves")[0] != 204, "Tool editor acquired role selection")
                check(request(settings + "role_select", "#ROLE:system:coder")[0] == 204, "Selected role not published")
                check(json.loads(request(settings + "roles")[1])["active"] == "#ROLE:system:coder",
                      "Chat role not projected from actual owner")
                check(request(settings + "role_select", "#ROLE:system:jeeves")[0] == 204, "Restore selected role")
                status, payload = request(settings + "routine_selection")
                check(status == 200 and "&MM.jeeves_chat.chat" in json.loads(payload)["routines"],
                      "Chat routine selector missing installed parent")
                check(request(settings + "routine_selection", "&MM.jeeves_chat.chat")[0] == 204,
                      "Explicit parent routine selection rejected")
                check(request(settings + "routine_selection", "&system:bot:mcpstage")[0] != 204,
                      "QC-only routine admitted as parent")
                check(request(cs + "send", "world")[0] == 204, "Literal Q turn not admitted")
                try:
                    pending_status, pending_data = request(viewer + "live")
                    pending_frame = json.loads(pending_data)
                    check(pending_status == 200 and pending_frame["pending_prompt"] == "world"
                          and "history" not in pending_frame,
                          "Admitted prompt not projected before completion")
                finally:
                    world_release.set()
                deadline = time.monotonic() + 8
                while time.monotonic() < deadline:
                    status, payload = request(settings + "status")
                    if status == 200 and json.loads(payload) == "complete":
                        break
                    time.sleep(.02)
                else:
                    raise AssertionError("Local Q turn not completed")
                status, payload = request(settings + "context")
                check(status == 200 and json.loads(payload)["measurement"]["used"] == 45
                      and json.loads(payload)["measurement"]["remaining"] == 4051
                      and json.loads(payload)["measurement"]["tokens_per_second"] == 5
                      and json.loads(payload)["stale"] is False, "Provider context meter")
                status, payload = request(viewer + "symbol")
                check(status == 200 and json.loads(payload)["1"]["response"] == "Hello world",
                      "Q history projection")
                live_status, live_data = request(viewer + "live")
                check(live_status == 200 and json.loads(live_data)["streams"] == []
                      and json.loads(live_data)["pending_prompt"] is None
                      and "history" not in json.loads(live_data),
                      "Terminal chat exposed a retained live stream")
                check(request(export_route + "live")[0] != 200, "Actions acquired live stream access")
                export_status, export_data = request(export_route + "history")
                check(export_status == 200 and json.loads(export_data) == json.loads(payload),
                      "Chat export did not use the selected completed history")
                check(request(prompts + "prompt_bind", "")[0] == 204, "Prompt unbind")
                check(request(prompts + "delete", {"name":"#P:bot:systemp:fixture"})[0] == 204, "Owned prompt delete")
                status, payload = request(settings + "model")
                check(status == 200 and json.loads(payload)["provider"] == "ollama"
                      and json.loads(payload)["model"] == "fixture", "Provider/model selection")
                check(json.loads(payload)["catalog"] == [{"name":"fixture"}, {"name":"fixture:second"}],
                      "Legacy inventory catalog")
                check(request(settings + "model_select", {"model":"missing","num_ctx":8192,"max_tokens":2048})[0] != 204,
                      "Uninstalled model selected")
                check(request(settings + "model_select", {"model":"fixture:second","num_ctx":100,"max_tokens":2048})[0] != 204,
                      "Invalid budget selected")
                check(request(settings + "model_select", {"model":"fixture:second","num_ctx":8192,"max_tokens":2048,
                     "stream":False,"think":True,"view_thinking":True})[0] != 204, "Inconsistent thinking stream admitted")
                check(request(settings + "model_select", {"model":"fixture:second","num_ctx":8192,"max_tokens":2048,
                     "stream":True,"think":True,"view_thinking":True})[0] != 204, "Unselected provider stream admitted")
                check(request(settings + "model_select", {"model":"fixture:second","num_ctx":8192,"max_tokens":2048,
                     "stream":False,"think":False,"view_thinking":False})[0] == 204,
                      "Live model selection")
                status, payload = request(settings + "context")
                check(status == 200 and json.loads(payload)["measurement"] is None
                      and json.loads(payload)["model"] == "fixture:second", "Old context survived switch")
                check(request(cs + "execute", "next")[0] == 200, "Switched Q turn not admitted")
                deadline = time.monotonic() + 8
                while time.monotonic() < deadline:
                    status, payload = request(settings + "status")
                    if status == 200 and json.loads(payload) == "complete":
                        break
                    time.sleep(.02)
                else:
                    raise AssertionError("Switched Q turn not completed")
                status, payload = request(settings + "context")
                measurement = json.loads(payload)["measurement"]
                check(status == 200 and measurement["digest"] == alternate
                      and measurement["remaining"] == 8147, "Switched model context")
                status, payload = request(viewer + "symbol")
                check(status == 200 and json.loads(payload)["1"]["response"] == "Hello world"
                      and json.loads(payload)["2"]["response"] == "Hello next", "History reset on model switch")
                status, payload = request(settings + "providers")
                check(status == 200 and [row["alias"] for row in json.loads(payload)] == ["ollama", "second"],
                      "Provider aliases missing")
                check(request(provider + "providers")[0] == 200, "Independent provider panel unavailable")
                status, payload = request(provider + "queue_aliases")
                check(status == 200 and json.loads(payload) == [
                    {"alias":"coder","provider":"second","model":"fixture:second","num_ctx":8192,"max_tokens":2048},
                    {"alias":"default","provider":"ollama","model":"fixture","num_ctx":4096,"max_tokens":1024},
                    {"alias":"e4b","provider":"ollama","model":"fixture","num_ctx":4096,"max_tokens":1024}],
                      "Model alias inventory")
                check(json.loads(request(provider + "alias-models-second")[1]) == ["fixture:second"],
                      "Model alias selected provider inventory")
                check(request(provider + "alias-models-unselected")[0] != 200,
                      "Alias editor unselected provider")
                check(request(provider + "queue_aliases", {"alias":"bad"})[0] != 204,
                      "Browser mutated offline profile owner")
                check(request(provider + "send", "bad")[0] != 204, "Provider panel admitted chat command")
                status, payload = request(settings + "models-second")
                check(status == 200 and json.loads(payload) == ["fixture:second"], "Wrong provider inventory")
                check(request(settings + "models-unselected")[0] != 200, "Unknown provider inventory")
                status, payload = request(settings + "catalog-second")
                check(status == 200 and json.loads(payload) == [{"name":"fixture:second", "parameter_size":"20B",
                      "quantization":"Q4", "size_bytes":1234}], "Provider catalog metadata or pin leak")
                check(request(settings + "catalog-unselected")[0] != 200 and
                      request(provider + "catalog-second")[0] != 200, "Unselected catalog access")
                check(request(settings + "model_select", {"provider":"unselected","model":"fixture:second",
                     "num_ctx":8192,"max_tokens":2048})[0] != 204, "Unknown provider selected")
                check(request(settings + "model_select", {"provider":"second","model":"fixture:second",
                     "num_ctx":8192,"max_tokens":2048})[0] == 204, "Live provider selection")
                check(request(cs + "execute", "provider-next")[0] == 200, "Provider turn not admitted")
                deadline = time.monotonic() + 8
                while time.monotonic() < deadline:
                    status, payload = request(settings + "status")
                    if status == 200 and json.loads(payload) == "complete":
                        break
                    time.sleep(.02)
                else:
                    raise AssertionError("Provider turn not completed")
                status, payload = request(settings + "context")
                measurement = json.loads(payload)["measurement"]
                check(status == 200 and measurement["provider"] == "second"
                      and measurement["digest"] == other_digest, "Provider/model pin correlation")
                status, payload = request(viewer + "symbol")
                check(status == 200 and json.loads(payload)["3"]["response"] == "Hello provider-next",
                      "Provider switch reset history")
                setup_route = mcp_route.rstrip("/") + ".setup_fixture/"
                check(request(setup_route + "mcp_stage")[0] != 200, "Removed stage inventory still reachable")
                check(request(setup_route + "mcp_stage", {"alias":"e4b","connections":["first","second"]})[0] != 204,
                      "Removed stage generator still reachable")
            except BaseException as error:
                errors.append(error)
            finally:
                finished.set()
        try:
            boot.start()
            call = boot.execute
            # Reproduce the previously shipped view-only install, then migrate
            # through the ordinary explicit install command.
            # A single explicit SITE migration also admits an initially absent
            # native routine without replacing user-owned definitions.
            combined = package.parent / "combined_site_upgrade"
            (combined / "views").mkdir(parents=True)
            (combined / "routines").mkdir()
            combined_plan = {"module": "combined_site_upgrade", "version": 2,
                             "routines": {}, "prompts": [], "events": {}, "runners": {},
                             "views": ["index.tmpl"], "components": [], "site": "combined_site_upgrade"}
            combined_manifest = combined / "install.json"
            combined_manifest.write_text(json.dumps(combined_plan))
            combined_view = combined / "views/index.tmpl"
            combined_raw = '<layout id="combined" title="Old"><row><monitor id="main" target="$fixture"></row></layout>'
            combined_view.write_text(combined_raw)
            call("install metamodule combined_site_upgrade").require_success()
            combined_plan["routines"] = {"&MM.combined_site_upgrade.run": "routines/run.cs"}
            combined_manifest.write_text(json.dumps(combined_plan))
            (combined / "routines/run.cs").write_text("get $fixture\n")
            combined_view.write_text(combined_raw.replace('title="Old"', 'title="New"'))
            rejected = call("install metamodule combined_site_upgrade")
            check(rejected.is_failure() and "use install metamodule combined_site_upgrade site" in rejected.error.record["message"],
                  "Implicit combined SITE migration")
            check(call("install metamodule combined_site_upgrade site").require_success().value["routines"] == 1,
                  "Combined SITE/routine upgrade")
            check(call("get &MM.combined_site_upgrade.run").require_success().value == ["get $fixture"],
                  "Combined routine not published")
            check(call("get #SITE:combined_site_upgrade:index.tmpl").require_success().value == combined_view.read_text(),
                  "Combined SITE not published")
            manifest = package / "install.json"
            current = manifest.read_text()
            legacy = json.loads(current)
            for key in ("routines", "events", "runners"):
                legacy[key] = {}
            manifest.write_text(json.dumps(legacy))
            check(call("install metamodule jeeves_chat").require_success().value["routines"] == 0,
                  "View-only fixture failed")
            manifest.write_text(current)
            check(call("install metamodule jeeves_chat").require_success().value["routines"] == 1,
                  "View-only upgrade omitted native routine")
            check(call("install metamodule jeeves_chat").require_success().value["routines"] == 1,
                  "Native routine reinstall was not idempotent")
            # Reinstall does not replace an explicitly edited routine.
            edited_routine = ["get $fixture"]
            call("set &MM.jeeves_chat.chat " + json.dumps(edited_routine)).require_success()
            call("install metamodule jeeves_chat").require_success()
            check(call("get &MM.jeeves_chat.chat").require_success().value == edited_routine,
                  "Install overwrote local routine")
            call("set &MM.jeeves_chat.chat " + json.dumps(
                (package / "routines/chat.cs").read_text().splitlines())).require_success()
            call("install metamodule jeeves_chat").require_success()
            check(call("get &MM.jeeves_chat.chat").require_success().value ==
                  (package / "routines/chat.cs").read_text().splitlines(),
                  "Installed native routine differs from package")
            check(call("get #SITE:jeeves_chat:index.tmpl").require_success().value ==
                  (package / "views/index.tmpl").read_text(), "Owned SITE not published")
            # Reinstall does not overwrite local edits, even with explicit SITE upgrade.
            raw = (package / "views/index.tmpl").read_text()
            (package / "views/index.tmpl").write_text(raw.replace('title="Jeeves"', 'title="Fixture chat"'))
            rejected = call("install metamodule jeeves_chat")
            check(rejected.is_failure() and "use install metamodule jeeves_chat site" in rejected.error.record["message"],
                  "Implicit SITE view migration")
            call("set #SITE:jeeves_chat:index.tmpl " + json.dumps(raw.replace('title="Jeeves"', 'title="Local edit"'))).require_success()
            rejected = call("install metamodule jeeves_chat site")
            check(rejected.is_failure() and "Published SITE has local edits" in rejected.error.record["message"],
                  "Local SITE edit overwritten")
            call("set #SITE:jeeves_chat:index.tmpl " + json.dumps(raw)).require_success()
            check(call("install metamodule jeeves_chat site").require_success().value["installed"], "Explicit SITE migration")
            check("Fixture chat" in call("get #SITE:jeeves_chat:index.tmpl").require_success().value,
                  "SITE migration not published")
            (package / "views/index.tmpl").write_text(raw)
            call("install metamodule jeeves_chat site").require_success()
            call('set #BOT:SM:note "shared"').require_success()
            call('set #BOT.SMother:note "private sibling"').require_success()
            call("set #BOT.setup_fixture " + json.dumps({"root":"#BOT.setup_fixture",
                "alias":"default","input":"$setup_fixture:input","role":"#ROLE:system:jeeves",
                "mcp_scope":"#MCP:setup_fixture"})).require_success()
            for name, mcp_port in (("first", 9997), ("second", 9999)):
                call("set #MCP:setup_fixture:" + name + " " + json.dumps({
                    "endpoint":"http://127.0.0.1:" + str(mcp_port) + "/mcp",
                    "tools":["list_files"]})).require_success()
            call('set &MM.setup_fixture.chat ' + json.dumps([
                "qc.e4b #BOT.setup_fixture:mcp_result #MCP:setup_fixture $setup_fixture:input",
                "q #BOT.setup_fixture $setup_fixture:input"])).require_success()
            declaration = call("get #BOT.setup_fixture").require_success().value
            call("set #BOT.setup_fixture " + json.dumps(dict(declaration, routine="&MM.setup_fixture.chat"))).require_success()
            call("set #P:bot:systemp:setup_fixture " + json.dumps(
                 "#P:system:bot:systemp:jeeves\nMCP stage result: #BOT.setup_fixture:mcp_result\n"
                 "Sibling: #BOT.SMother:note\nProtected history: #BOT.setup_fixture:chat")).require_success()
            call('set #BOT.setup_fixture:system "#P:bot:systemp:setup_fixture"').require_success()
            call("expose.start >jeeves_chat").require_success()
            from unittest.mock import patch
            from system.library.commands.mcp import discover as discovery
            methods = []
            def fake_rpc(session, method, params, notification=False):
                check(session.port == 9999, "Unselected discovery endpoint")
                methods.append(method)
                if method == "initialize":
                    return {"protocolVersion":"2025-06-18"}
                if method == "tools/list":
                    return {"tools":[{"name":"read_file","inputSchema":{"type":"object"}}]}
                return None
            with patch.object(discovery.Session, "rpc", fake_rpc):
                worker = threading.Thread(target=browser, daemon=True)
                worker.start()
                deadline = time.monotonic() + 40
                while not finished.is_set() and time.monotonic() < deadline:
                    boot.step()
                    time.sleep(.002)
            check(finished.is_set(), "Local chat browser timed out")
            if errors:
                raise errors[0]
            check(methods == ["initialize","notifications/initialized","tools/list"], "Unselected discovery operation")
            stage_calls = []
            def setup_rpc(session, method, params, notification=False):
                if method == "initialize":
                    return {"protocolVersion":"2025-06-18"}
                if method == "notifications/initialized":
                    return None
                if method == "tools/list":
                    return {"tools":[{"name":"list_files","inputSchema":{"type":"object","properties":{},
                               "required":[],"additionalProperties":False}}]}
                assert method == "tools/call" and params == {"name":"list_files","arguments":{}}
                stage_calls.append(session.port)
                return {"content":[{"type":"text","text":"port " + str(session.port)}]}
            with patch.object(discovery.Session, "rpc", setup_rpc):
                setup_job = call('q.send {"chat":"setup_fixture","prompt":"setup-stage"}').require_success()
                deadline = time.monotonic() + 8
                while setup_job.poll() is None and time.monotonic() < deadline:
                    boot.step()
                    time.sleep(.002)
                check(setup_job.poll() is not None, "Configured MCP stage did not finish")
                setup_job.poll().require_success()
            check(stage_calls == [9997,9999], "Configured MCP stage did not call selected endpoints")
            check(call("get #BOT.setup_fixture_mcp").is_failure(), "QC created an auxiliary chat")
            check(call("get #BOT.setup_fixture:mcp_result").require_success().value == "MCP results received",
                  "Configured stage did not return data to parent")
            check(call("get #BOT.setup_fixture:chat").require_success().value["1"]["response"] == "Hello setup-stage",
                  "Configured parent Q did not complete")
            call("set #BOT.direct_mcp " + json.dumps({"root":"#BOT.direct_mcp",
                 "alias":"default","input":"$direct_mcp:input","role":"#ROLE:system:jeeves"})).require_success()
            call('set #P:bot:systemp:direct_mcp "#MCP:setup_fixture"').require_success()
            call('set #BOT.direct_mcp:system "#P:bot:systemp:direct_mcp"').require_success()
            stage_calls.clear()
            with patch.object(discovery.Session, "rpc", setup_rpc):
                direct = call('q.send {"chat":"direct_mcp","prompt":"mcp stage"}').require_success()
                deadline = time.monotonic() + 8
                while direct.poll() is None and time.monotonic() < deadline:
                    boot.step()
                    time.sleep(.002)
                check(direct.poll() is not None, "Direct Q MCP did not finish")
                check(direct.poll().require_success().value["message"] == "MCP results received",
                      "Q systemprompt did not select live MCP scope")
            check(stage_calls == [9997,9999], "Q did not call actual selected MCP endpoints")
            call('set #P:bot:systemp:direct_mcp "No capability selection."').require_success()
            direct = call('q.send {"chat":"direct_mcp","prompt":"inference after removed scope"}').require_success()
            deadline = time.monotonic() + 8
            while direct.poll() is None and time.monotonic() < deadline:
                boot.step()
                time.sleep(.002)
            check(direct.poll() is not None and direct.poll().require_success().value["message"] ==
                  "Hello inference after removed scope", "Q did not honor next-turn systemprompt edit")
            check(call("get #BOT.jeeves_chat:chat").require_success().value["1"]["response"] ==
                  "Hello world", "Chat not written to normal STATE")
        finally:
            boot.close()
        boot = build(root, q_provider=providers)
        try:
            boot.start()
            check(boot.execute("get #BOT.jeeves_chat:chat").require_success().value["1"]["response"] ==
                  "Hello world", "Chat not persistent across normal BOOT")
            check(boot.execute("get &MM.jeeves_chat.chat").require_success().value ==
                  ["q #BOT.jeeves_chat $jeeves_chat:input"], "Native routine not restored")
            boot.execute('set $jeeves_chat:input "runner"').require_success()
            boot.execute("run.start jeeves_chat:chat").require_success()
            boot.execute("event.emit jeeves_chat:chat").require_success()
            deadline = time.monotonic() + 8
            while time.monotonic() < deadline:
                boot.step()
                history = boot.execute("get #BOT.jeeves_chat:chat").require_success().value
                if "4" in history:
                    break
                time.sleep(.002)
            check(history.get("4", {}).get("response") == "Hello runner",
                  "Event/runner routine failed to complete Q turn")
            first = boot.execute("q #BOT.jeeves_chat queued-a").require_success()
            # Wait for the first request to reach the provider, so its
            # immutable start-time binding is already captured. No extra
            # scheduler step after observing the event before rebinding.
            deadline = time.monotonic() + 8
            while not queued_a_started.is_set() and time.monotonic() < deadline:
                boot.step()
                if first.poll() is not None:
                    first.poll().require_success()
                    break
                queued_a_started.wait(.002)
            check(queued_a_started.is_set() and first.poll() is None,
                  "First queued Q turn did not reach active execution")
            second = boot.execute("q #BOT.jeeves_chat queued-b").require_success()
            pin = boot.execute("get $jeeves_chat:model").require_success().value
            invalid = dict(pin, digest="f" * 64)
            boot.execute("set $invalid_model_fixture " + json.dumps(invalid)).require_success()
            check(boot.execute("set $jeeves_chat:model " + json.dumps(invalid)).is_failure(),
                  "Raw set bypassed selected BOT model pin")
            check(boot.execute("cp $invalid_model_fixture $jeeves_chat:model").is_failure(),
                  "Raw cp bypassed selected BOT model pin")
            check(boot.execute("delete $jeeves_chat:model").is_failure(),
                  "Model deletion silently reset selected pin")
            check(boot.execute("get $jeeves_chat:model").require_success().value == pin,
                  "Rejected model writes changed pin")
            boot.execute("set $Q:alias:default:model null").require_success()
            check(boot.execute("cp $invalid_model_fixture $Q:alias:default:model").is_failure(),
                  "Raw cp bypassed alias model owner")
            check(boot.execute("delete $Q:alias:default:model").is_failure(),
                  "Alias model deletion bypassed explicit reset")
            check(boot.execute("get $Q:alias:default:model").require_success().value is None,
                  "Rejected alias write changed selection")
            boot.execute('set $jeeves_chat:model null').require_success()
            deadline = time.monotonic() + 8
            while time.monotonic() < deadline and (first.poll() is None or second.poll() is None):
                boot.step()
                time.sleep(.002)
            check(first.poll() is not None and second.poll() is not None, "Queued model turns timed out")
            old = boot.execute("get #BOT.jeeves_chat:chat").require_success().value
            declaration = boot.execute("get #BOT.jeeves_chat").require_success().value
            check(first.poll().require_success().value["context"]["provider"] == "second"
                  and first.poll().value["context"]["digest"] == other_digest
                  and second.poll().require_success().value["context"]["provider"] == "ollama"
                  and second.poll().value["context"]["model"] == "fixture",
                  "Active model snapshot or waiting-job start-time binding changed")
        finally:
            boot.close()

        # Reopen the canonical store without migration or data rewriting.
        boot = build(root, q_provider=providers)
        try:
            boot.start()
            call = boot.execute
            check(call("get #BOT.jeeves_chat").require_success().value["root"] == "#BOT.jeeves_chat",
                  "BOT definition not restored")
            check(call("get #CHAT:jeeves_chat").is_failure(), "Legacy catalog still mounted")
            check(call("get #BOT.jeeves_chat:chat").require_success().value == old,
                  "BOT history changed during restart")
            check(call("get $Q:jeeves_chat:ch").is_failure(),
                  "Legacy history unexpectedly present")
            call("set #BOT:SM:note " + json.dumps("shared")).require_success()
            check(call("get #BOT:SM:note").require_success().value == "shared",
                  "Shared namespace not stored")
            declaration = call("get #BOT.jeeves_chat").require_success().value
            refs = ["#P:system:coder_routine", "#P:system:development"]
            expected_system = "Selected fixture system"
            call('set #P:bot:systemp:fixture "#P:bot:systemp:linked"').require_success()
            call('set #P:bot:systemp:linked "Selected fixture system"').require_success()
            call('set #BOT.jeeves_chat:system "#P:bot:systemp:fixture"').require_success()
            check(call('set #BOT.jeeves_chat:system "arbitrary text"').is_failure(), "Free-form selector accepted")
            check(call('delete #BOT.jeeves_chat:system').is_failure(), "Selector deletion bypass")
            check(call('get #BOT.jeeves_chat:system').require_success().value == "#P:bot:systemp:fixture", "Selector changed")
            invalid = dict(declaration, system_prompts=refs + refs[:1])
            check(call("set #BOT.jeeves_chat " + json.dumps(invalid)).is_failure(),
                  "Duplicate system prompt selection accepted")
            call("set #BOT.jeeves_chat " + json.dumps(dict(declaration, system_prompts=refs))).require_success()
            check(call("q $Q:jeeves_chat obsolete").is_failure(), "Legacy Q selector admitted")
            admitted = call("q #BOT.jeeves_chat after-restart").require_success()
            deadline = time.monotonic() + 8
            while admitted.poll() is None and time.monotonic() < deadline:
                boot.step()
                time.sleep(.002)
            check(admitted.poll() is not None, "Legacy Q selector did not complete")
            admitted.poll().require_success()
            updated = call("get #BOT.jeeves_chat:chat").require_success().value
            check(len(updated) == len(old) + 1 and all(updated[key] == value for key, value in old.items()),
                  "Restored history append failed")
            check(call("get $Q:jeeves_chat:ch").is_failure(),
                  "Legacy history unexpectedly created")
            call('set $qc_fixture "qc parity"').require_success()
            pending = call("qc #BOT.jeeves_chat:result $qc_fixture").require_success()
            deadline = time.monotonic() + 8
            while pending.poll() is None and time.monotonic() < deadline:
                boot.step()
                time.sleep(.002)
            check(pending.poll() is not None, "QC system prompt did not complete")
            pending.poll().require_success()
            check(call("get #BOT.jeeves_chat:result").require_success().value == "Hello qc parity",
                  "QC output not published")
            call('set #BOT.jeeves_chat:system ""').require_success()
            call("delete #P:bot:systemp:fixture").require_success()
            call("delete #P:bot:systemp:linked").require_success()
            call('set $qc_fixture "qc empty"').require_success()
            pending = call("qc #BOT.jeeves_chat:result $qc_fixture").require_success()
            deadline = time.monotonic() + 8
            while pending.poll() is None and time.monotonic() < deadline:
                boot.step()
                time.sleep(.002)
            check(pending.poll() is not None, "Explicit empty selector did not complete")
            pending.poll().require_success()
            check(call("get #BOT.jeeves_chat:chat").require_success().value == updated,
                  "QC modified chat history")

            coder = json.loads((SOURCE_ROOT / "library/metamodules/coder/bot.example.json").read_text())
            call("set #BOT.coder " + json.dumps(coder)).require_success()
            check(call("get #BOT.coder:chat").require_success().value == {}, "Coder history not independent")
            second_bot = call('q.send {"chat":"coder","prompt":"coder-test"}').require_success()
            deadline = time.monotonic() + 8
            while second_bot.poll() is None and time.monotonic() < deadline:
                boot.step()
                time.sleep(.002)
            check(second_bot.poll() is not None, "Independent Coder did not complete")
            second_bot.poll().require_success()
            check(call("get #BOT.coder:chat").require_success().value["1"]["response"] ==
                  "Hello coder-test", "Coder selected prompt/role/history")
            check(call("get #BOT.jeeves_chat:chat").require_success().value == updated,
                  "Coder changed Jeeves history")
            # The same BOT owner admits IAM-qualified declarations, without
            # sharing the unqualified instance's history or model selection.
            qualified = dict(coder, root="#BOT.tenant.coder", input="$tenant.coder:input")
            for field in ("model_selection", "prompt_scope", "tool_scope", "mcp_scope"):
                qualified.pop(field, None)
            call("set #BOT.tenant.coder " + json.dumps(qualified)).require_success()
            check(call("get #BOT.tenant.coder:chat").require_success().value == {},
                  "Qualified BOT inherited unqualified history")
            check(call("get $tenant.coder:model").require_success().value is None,
                  "Qualified BOT model selector not initialized")
            invalid_scope = dict(qualified, tool_scope="#T:tenant.coder")
            check(call("set #BOT.tenant.coder " + json.dumps(invalid_scope)).is_failure(),
                  "Dotted LIB scope inferred from STATE identity")
            invalid_input = dict(qualified, input="$coder:input")
            check(call("set #BOT.tenant.coder " + json.dumps(invalid_input)).is_failure(),
                  "Qualified BOT admitted another instance's input")
            qualified_turn = call('q.send {"chat":"#BOT.tenant.coder","prompt":"coder-test"}').require_success()
            deadline = time.monotonic() + 8
            while qualified_turn.poll() is None and time.monotonic() < deadline:
                boot.step()
                time.sleep(.002)
            check(qualified_turn.poll() is not None, "Qualified BOT did not complete")
            qualified_turn.poll().require_success()
            check(call("get #BOT.tenant.coder:chat").require_success().value["1"]["response"] ==
                  "Hello coder-test", "Qualified BOT did not use own history")
            check(len(call("get #BOT.coder:chat").require_success().value) == 1,
                  "Qualified BOT modified unqualified history")
            call("delete #BOT.tenant.coder").require_success()
            check(call("get #BOT.tenant.coder").is_failure(), "Qualified BOT deletion failed")
            check(call("get #BOT.tenant.coder:chat").require_success().value["1"]["response"] ==
                  "Hello coder-test", "Qualified BOT deletion removed history")
            # Clear one canonical owner, including a queued sharing instance.
            shared = dict(coder, root="#BOT.shared_coder", input="$shared_coder:input",
                          history="#BOT.coder:chat")
            for field in ("model_selection", "prompt_scope", "tool_scope", "mcp_scope"):
                shared.pop(field, None)
            call("set #BOT.shared_coder " + json.dumps(shared)).require_success()
            check(call("delete #BOT.coder").is_failure(), "Shared history owner deletion admitted")
            check(call("get #BOT.coder").require_success().value["root"] == "#BOT.coder",
                  "Rejected deletion changed declaration")
            check(call("delete #BOT.jeeves_chat").is_failure(), "Configured SITE BOT deletion admitted")
            queued = call('q.send {"chat":"coder","prompt":"discard"}').require_success()
            deadline = time.monotonic() + 8
            while not clear_started.is_set() and time.monotonic() < deadline:
                boot.step()
                clear_started.wait(.002)
            check(clear_started.is_set() and queued.poll() is None, "Clear fixture never reached active provider")
            check(call("delete #BOT.shared_coder").is_failure(), "BOT deletion admitted during active Q")
            sibling = call('q.send {"chat":"shared_coder","prompt":"discard too"}').require_success()
            cleared = call('q.send {"chat":"shared_coder","prompt":"/clear"}').require_success()
            check(cleared.value == {"cleared": "#BOT.coder:chat"}, "Clear did not resolve owner")
            check(sibling.poll() is not None and sibling.poll().is_failure(), "Shared queued job survived clear")
            deadline = time.monotonic() + 8
            while queued.poll() is None and time.monotonic() < deadline:
                boot.step()
                time.sleep(.002)
            check(queued.poll() is not None and queued.poll().is_failure(), "Active pre-clear reply survived drain")
            check(call("get #BOT.coder:chat").require_success().value == {}, "History not cleared")
            check(call("get #BOT.jeeves_chat:chat").require_success().value == updated, "Clear changed sibling")
            call('q.send {"chat":"coder","prompt":"/clear"}').require_success()
            check(call("get #BOT.coder:chat").require_success().value == {}, "Empty clear failed")
            call("delete #BOT.shared_coder").require_success()
            check(call("get #BOT.shared_coder").is_failure(), "Deleted BOT still admitted")
            check(call("get #BOT.coder:chat").require_success().value == {}, "Deletion changed shared history")
            call("set #BOT.shared_coder " + json.dumps(shared)).require_success()
            from tests.system.test_tools import definition
            tool_ref = "#T:coder:shared_list"
            tool = definition(tool_ref, handler={"kind": "command_module", "ref": "ls",
                                                 "arguments": [{"literal": "#BOT:SM"}]},
                              input_schema={"type": "object", "properties": {}, "required": [],
                                            "additionalProperties": False},
                              output_schema={"type": "array", "items": {"type": "string"}},
                              scope_contract={"resources": ["#BOT:SM"]})
            call("set " + tool_ref + " " + json.dumps(tool)).require_success()
            role = call("get #ROLE:system:coder").require_success().value
            role = dict(role, role_id="coder_tools", tool_grants=[tool_ref])
            call("set #ROLE:coder_tools " + json.dumps(role)).require_success()
            call("set #BOT.coder " + json.dumps(dict(coder, role="#ROLE:coder_tools"))).require_success()
            call('set #P:bot:systemp:coder_tools "Read #BOT:SM:inert"').require_success()
            call('set #BOT:SM:inert "#T:coder:shared_list"').require_success()
            call('set #BOT.coder:system "#P:bot:systemp:coder_tools"').require_success()
            def finish(job):
                deadline = time.monotonic() + 8
                while job.poll() is None and time.monotonic() < deadline:
                    boot.step()
                    time.sleep(.002)
                check(job.poll() is not None, "Selected BOT job did not complete")
                return job.poll().require_success()
            inert = finish(call('q.send {"chat":"coder","prompt":"inert capability text"}').require_success())
            check(inert.value["message"] == "Hello inert capability text", "Interpolated data granted tools")
            call("delete #BOT:SM:inert").require_success()
            check(call("set #BOT.coder " + json.dumps(dict(coder, role="#ROLE:coder_tools", tools=["#T:other:shared_list"]))).is_failure(), "Sibling tool accepted")
            # Inactive drafts are inert under a selected namespace. They
            # must not turn a valid active/granted native tool into a failure.
            call("set #T:coder:draft " + json.dumps(dict(tool, id="coder:draft", status="inactive"))).require_success()
            call('set #P:bot:systemp:coder_tools "Use #T:coder"').require_success()
            job = call('q.send {"chat":"coder","prompt":"list shared memory"}').require_success()
            deadline = time.monotonic() + 8
            while job.poll() is None and time.monotonic() < deadline:
                boot.step()
                time.sleep(.002)
            check(job.poll() is not None, "Local BOT tool job did not complete")
            result = job.poll().require_success().value
            check(result["message"] == "Listed shared memory" and result["context"]["used"] == 45,
                  "Local BOT tool result or context telemetry missing")
            check(call("get #BOT.jeeves_chat:chat").require_success().value == updated,
                  "Local BOT tool job changed sibling history")
            # Separate stateless stages via actual system routines and TER.
            # Import must expose both stages and prompts from the declared file selection.
            for stage in ("toolstage", "mcpstage"):
                routine = call("get #R:system:bot:" + stage).require_success().value
                call("cp #R:system:bot:" + stage + " &system:bot:" + stage).require_success()
                check(routine == ["qc.e4b #BOT." + stage + ":result #" + ("T" if stage == "toolstage" else "MCP") + ":" + stage + " $" + stage + ":input"],
                      "Imported stage routine mismatch: " + stage)
                prompt = call("get #P:system:bot:systemp:" + stage).require_success().value
                check(type(prompt) is str and bool(prompt.strip()),
                      "Imported stage prompt missing: " + stage)
            stage_ref = "#T:toolstage:shared_list"
            call("set " + stage_ref + " " + json.dumps(dict(tool, id=stage_ref[3:]))).require_success()
            projected = call("ls #T:toolstage*").require_success().value
            check(stage_ref in projected and stage_ref + ".scope_contract.resources" in projected,
                  "Fixture must expose native JSON member projections")
            stage_role = dict(role, role_id="toolstage", tool_grants=[stage_ref])
            call("set #ROLE:toolstage " + json.dumps(stage_role)).require_success()
            call('set $toolstage:input "native stage"').require_success()
            denied = call("run &system:bot:toolstage").require_success()
            deadline = time.monotonic() + 8
            while denied.poll() is None and time.monotonic() < deadline:
                boot.step()
                time.sleep(.002)
            check(denied.poll() is not None and denied.poll().is_failure(),
                  "Unbound standalone QC acquired native role grants")
            check(call("get #BOT.toolstage").is_failure(), "QC created a BOT")
            connections = ["#MCP:mcpstage:fs", "#MCP:mcpstage:other"]
            for ref, port in zip(connections, (9997, 9999)):
                call("set " + ref + " " + json.dumps({
                    "endpoint": "http://127.0.0.1:" + str(port) + "/mcp",
                    "tools": ["list_files"]})).require_success()
            call('set $mcpstage:input "mcp stage"').require_success()
            call("set #MCP:mcpstage_other:fs " + json.dumps({
                "endpoint":"http://127.0.0.1:9998/mcp","tools":["list_files"]})).require_success()
            from unittest.mock import patch
            from system.library.commands.mcp.discover import Session
            calls = []
            def rpc(session, method, params, notification=False):
                calls.append((session.port, method))
                if method == "initialize":
                    return {"protocolVersion": "2025-06-18"}
                if method == "notifications/initialized":
                    assert notification
                    return None
                if method == "tools/list":
                    return {"tools": [{"name": "list_files", "description": "Fixture",
                        "inputSchema": {"type": "object", "properties": {}, "required": [],
                                        "additionalProperties": False}}]}
                assert method == "tools/call" and params == {"name": "list_files", "arguments": {}}
                return {"content": [{"type": "text", "text": "port " + str(session.port)}]}
            with patch.object(Session, "rpc", rpc):
                finish(call("run &system:bot:mcpstage").require_success())
            check([port for port, method in calls if method == "tools/call"] == [9997, 9999],
                  "MCP routine did not invoke both selected endpoints")
            check(call("get #BOT.mcpstage:result").require_success().value == "MCP results received",
                  "MCP routine did not return its loop result")
            call('set $mcp_choice "MCP"').require_success()
            call("set #BOT:SM:dispatch " + json.dumps({"MCP":
                 "qc.e4b $mcp_output #MCP:mcpstage $mcpstage:input"})).require_success()
            with patch.object(Session, "rpc", rpc):
                dispatched = call("dispatch $mcp_choice #BOT:SM:dispatch").require_success()
                finish(dispatched)
                check(dispatched.routine_trace == ["qc.e4b $mcp_output #MCP:mcpstage $mcpstage:input"],
                      "Dispatch lost deferred raw command")
            check(call("get $mcp_output").require_success().value == "MCP results received", "Arbitrary QC target")
            call("delete #BOT:SM:dispatch").require_success()
            missing = call("qc.e4b $mcp_output #MCP:mcpstage:missing $mcpstage:input").require_success()
            deadline = time.monotonic() + 8
            while missing.poll() is None and time.monotonic() < deadline:
                boot.step()
                time.sleep(.002)
            check(missing.poll() is not None and missing.poll().is_failure(), "Missing selected MCP admitted")
            check(call("get $mcp_output").require_success().value == "MCP results received", "Failed QC overwrote output")
            check(call("get #BOT.mcpstage").is_failure() and call("get #BOT.mcpstage:chat").is_failure(),
                  "MCP stage created chat")
            check(call("get #BOT.mcpstage:result").require_success().value == "MCP results received",
                  "Stateless QC output missing")
            parent_commands = ["run &system:bot:toolstage", "run &system:bot:mcpstage",
                               "q #BOT.parent_fixture $parent_fixture:input"]
            call("set &fixture.parent " + json.dumps(parent_commands)).require_success()
            call("set #BOT.parent_fixture " + json.dumps({"root":"#BOT.parent_fixture",
                "alias":"default","input":"$parent_fixture:input","role":"#ROLE:toolstage",
                "tool_scope":"#T:parent_fixture","routine":"&fixture.parent"})).require_success()
            calls.clear()
            with patch.object(Session, "rpc", rpc):
                parent = call('q.send {"chat":"parent_fixture","prompt":"composed stage"}').require_success()
                check(call('q.send {"chat":"parent_fixture","prompt":"overlap"}').is_failure(), "Overlapping parent admitted")
                finish(parent)
            check(parent.routine_trace == [parent_commands[0],
                  "qc.e4b #BOT.toolstage:result #T:toolstage $toolstage:input", parent_commands[1],
                  "qc.e4b #BOT.mcpstage:result #MCP:mcpstage $mcpstage:input", parent_commands[2]],
                  "Parent trace lost actual nested CS dispatch")
            completed = call("get #BOT.parent_fixture:chat").require_success().value["1"]
            check(completed["response"] == "Hello composed stage" and type(completed["timestamp"]) is int,
                  "Parent Q did not complete original turn")
            debug = completed["debug"]["streams"]
            check([row["response"] for row in debug if row["kind"] == "qc"] ==
                  ["Listed shared memory", "MCP results received"],
                  "Actual QC stream missing from parent chat debug metadata")
            native_debug = next(row for row in debug if row["kind"] == "qc" and "toolstage" in row["command"])
            native_requests = [event for event in native_debug["tools"] if event["event"] == "request"]
            check(native_requests and [tool["symbol"] for tool in native_requests[0]["tools"]] == [stage_ref],
                  "Native scope admitted a projected JSON member as a tool")
            mcp_debug = next(row for row in debug if row["kind"] == "qc" and "mcpstage" in row["command"])
            calls_ok = [event["symbol"] for event in mcp_debug["tools"]
                        if event["event"] == "call" and event["status"] == "ok"]
            check(len(calls_ok) == 2 and all(ref.startswith("#MCP:mcpstage:") for ref in calls_ok),
                  "MCP execution evidence missing from admitted parent")
            check(any(event["event"] == "request" and len(event["tools"]) == 2 for event in mcp_debug["tools"]),
                  "MCP model request inventory missing")
            check(call("get $toolstage:input").require_success().value == "native stage" and
                  call("get $mcpstage:input").require_success().value == "mcp stage",
                  "Composed turn overwrote stage input symbols")
            check([port for port, method in calls if method == "tools/call"] == [9997, 9999],
                  "Parent failed to invoke selected MCP stage")
            call("delete #BOT.parent_fixture").require_success()
            check(call("get #BOT.parent_fixture").is_failure(), "Deleted parent still admitted")
            check(call("get #BOT.parent_fixture:chat").require_success().value["1"] == completed,
                  "BOT deletion discarded chat history")
            check(call("q.send " + json.dumps({"chat":"parent_fixture","prompt":"deleted"})).is_failure(),
                  "Deleted BOT accepted a new turn")
            check(call("get &fixture.parent").require_success().value == parent_commands,
                  "BOT deletion removed unrelated routine")
        finally:
            boot.close()
        boot = build(root, q_provider=providers)
        try:
            boot.start()
            check(boot.execute("get #BOT.jeeves_chat:chat").require_success().value == updated,
                  "BOT restart overwrote committed turns")
        finally:
            boot.close()


def test_bot_command_scope():
    from AIGMos import BotCommandScope
    from system.cm.q.local import LocalQContext
    from system.hc.cs.dispatcher import Dispatcher
    from system.hc.cs.command_registry import CommandRegistry
    from system.lib.contracts.errors import ErrorSystem
    from system.lib.contracts.logging import LogSystem
    from system.library.commands.basic import register

    class StateFixture:
        def __init__(self):
            self.rows = {"#BOT.alpha": {"root": "#BOT.alpha"},
                         "#BOT.beta": {"root": "#BOT.beta"},
                         "#BOT.tenant.alpha": {"root": "#BOT.tenant.alpha"},
                         "#BOT.alpha:chat": {"history": "operator-owned"}}

        def resource_identity(self, address, profile):
            assert profile == "storage"
            if address == "#BOT.alpha:redirect":
                return "#OTHER", "alpha:redirect"
            if address.startswith("#BOT."):
                return "#BOT", address[4:]
            if address == "#BOT:SM" or address.startswith("#BOT:SM:"):
                return "#BOT", address[5:]
            return "$SQLITE", address

        def get_entry(self, address):
            return address in self.rows, self.rows.get(address)

        def set(self, address, value):
            self.rows[address] = value

        def delete(self, address):
            self.rows.pop(address, None)

        def list_references(self, prefix):
            return sorted(address for address in self.rows if address.startswith(prefix))

    state, errors = StateFixture(), ErrorSystem()
    scope = BotCommandScope(state, errors)
    registry = CommandRegistry()
    owner_writes = []

    def owner(ref, value, context):
        from system.hc.cs.outcome import success
        owner_writes.append(ref)
        state.set(ref, value)
        return success()

    register(registry, errors, scope, None, None, writers={"#BOT": owner},
             scoped_publish=scope.publish)
    registry.seal()
    cs = Dispatcher(registry, errors, LogSystem())
    prompt_ref = "#P:bot:systemp:fixture"
    check(cs.execute("set " + prompt_ref + ' "text"').is_failure()
          and prompt_ref not in state.rows, "Unprovisioned prompt mount accepted a write")
    context = LocalQContext(cs.execute, cs.execute_restricted, ("q",), (), (), ())
    alpha = context.capture_deferred("q")
    alpha.bind_chat(context, "model:ollama:fixture", bot_execute=scope.capture("alpha", cs.execute))
    beta = context.capture_deferred("q")
    beta.bind_chat(context, "model:ollama:fixture", bot_execute=scope.capture("beta", cs.execute))
    qualified = context.capture_deferred("q")
    qualified.bind_chat(context, "model:ollama:fixture",
                        bot_execute=scope.capture("tenant.alpha", cs.execute))
    qualified.execute_bot('set #BOT.tenant.alpha:note "qualified"').require_success()
    check(qualified.execute_bot('set #BOT.alpha:note "wrong"').is_failure(),
          "Qualified BOT accessed unqualified peer")
    check(alpha.execute_bot('set #BOT.tenant.alpha:note "wrong"').is_failure(),
          "Unqualified BOT accessed qualified peer")
    check(state.rows["#BOT.tenant.alpha:note"] == "qualified", "Qualified BOT payload lost")
    qualified.close()

    alpha.execute_bot('set # {"shared":true}').require_success()
    alpha.execute_bot('set #:note "shared note"').require_success()
    check(beta.execute_bot("get #").require_success().value == {"shared": True}, "Shared BOT alias")
    beta.execute_bot("cp #:note #BOT.beta:note").require_success()
    check(state.rows["#BOT.beta:note"] == "shared note", "BOT copy destination")
    alpha.execute_bot("cp #BOT.beta:note #BOT.alpha:note").require_success()
    for line in ('set #BOT.beta:note 1', 'set #BOT.alpha2:note 1',
                 'set #BOT.alpha {}', 'set #BOT.alpha:chat {}',
                 'set #BOT.alpha:redirect 1', 'set $outside 1',
                 'set #BOT.alpha:system "#P:bot:systemp:test"', 'delete #BOT.alpha:system',
                 'cp #:note #BOT.beta:note', 'cp #:note $outside',
                 'delete #BOT.beta:note', 'delete #BOT.alpha'):
        check(alpha.execute_bot(line).is_failure(), "BOT boundary accepted " + line)
    for line in ("run nested", "event.emit nested", "import.code x #BOT.alpha",
                 "add #BOT.alpha:note value", "tool.invoke x"):
        rejects(lambda line=line: alpha.execute_bot(line), "Unselected BOT command")
    check(not owner_writes, "BOT invoked owner writer")
    check(state.rows["#BOT.beta:note"] == "shared note", "Rejected BOT changed other state")
    check(state.rows["#BOT.alpha:chat"] == {"history": "operator-owned"}, "BOT rewrote history")
    alpha.execute_bot("delete #BOT.alpha:note").require_success()
    check("#BOT.alpha:note" not in state.rows, "Own BOT delete")
    check(cs.execute_restricted("set #BOT.alpha:note 1").is_failure(), "Restricted ceiling widened")
    cs.execute('set #BOT.beta:note "human"').require_success()
    check(owner_writes == ["#BOT.beta:note"], "Human owner writer changed")
    check(cs.execute("get #").is_failure(), "BOT alias leaked into human ingress")
    # The existing Studio definition editor addresses the same SQLite symbol,
    # including the root value, without reinterpreting human CS "#".
    from system.library.expose.definition_projection import DefinitionProjection
    projection = DefinitionProjection(".", ".", 8885, errors, cs.execute, cs.execute_restricted,
                                      selected_layouts=lambda _: (), public_assets=lambda *_: {},
                                      chat_target="#BOT")
    projection.docs["symbolic_memory"] = {"mode": "memory", "target": "#BOT:SM"}
    listing = projection.read("?REST:document:symbolic_memory:list").require_success().value
    check({row["name"] for row in listing} == {"#", "note"}, "Shared memory editor listing")
    root_item = "symbolic_memory:item-23"
    check(projection.read("?REST:document:" + root_item).require_success().value ==
          {"shared": True}, "Shared memory editor root")
    projection.write("#REST:document:" + root_item, {"studio": True}).require_success()
    check(beta.execute_bot("get #").require_success().value == {"studio": True}, "Studio BOT memory sharing")
    nested = "symbolic_memory:item-" + "project:note".encode("ascii").hex()
    projection.write("#REST:document:" + nested, "nested").require_success()
    check(alpha.execute_bot("get #:project:note").require_success().value == "nested",
          "Studio BOT nested memory sharing")
    alpha.close()
    rejects(lambda: alpha.execute_bot("get #"), "Unselected BOT operation")
    state.delete("#BOT.beta")
    rejects(lambda: beta.execute_bot("get #"), "BOT admission changed")
    beta.close()


BUILD_CASES = (
    ("BUILD.dialects", test_dialects),
    ("BOT.command_scope", test_bot_command_scope),
    ("BUILD.declaration_errors", test_declaration_errors),
    ("BUILD.closure_cycles", test_closure_and_cycles),
    ("BUILD.import_target", test_import_and_target),
    ("BUILD.inventory", test_inventory),
    ("BUILD.real_closure", test_real_closure),
    ("BUILD.emit_isolation", test_emit_and_isolation),
    ("BUILD.emit_rejects", test_emit_rejects),
    ("BOOT.local_runtime_restart", test_local_runtime_restart),
    ("BOOT.local_runtime_fail_closed", test_local_runtime_fail_closed),
    ("CS.local_runtime_failure", test_local_runtime_cs_failure),
    ("BOOT.local_diagnostic_config", test_local_diagnostic_config),
    ("IMPORT.local_code", test_local_import_code),
    ("IMPORT.local_rejects", test_local_import_rejects),
    ("IMPORT.protected_config", test_local_import_protected_config),
    ("BUILD.import_selected_source_policy", test_import_selected_source_policy),
    ("BUILD.panel_closure", test_panel_closure),
    ("BUILD.view_closure", test_view_closure),
    ("BUILD.onboarding_closure", test_onboarding_closure),
    ("BUILD.onboarding_provision", test_onboarding_provision),
    ("BUILD.onboarding_system_library", test_onboarding_system_library),
    ("METAMODULE.install", test_metamodule_install),
    ("METAMODULE.views", test_metamodule_views),
    ("METAMODULE.chat_composition", test_metamodule_chat_composition),
    ("SITE.local", test_site_local),
    ("LAYOUT.editor", test_layout_editor),
    ("EDITOR.definitions", test_definition_editor),
    ("BUILD.onboarding_cancel_existing", test_onboarding_cancel_existing),
    ("BUILD.onboarding_publication", test_onboarding_publication),
    ("BUILD.onboarding_full_config_validation", test_onboarding_full_config_validation),
    ("BUILD.onboarding_start_menu", test_onboarding_start_menu),
    ("CS.local_view_help", test_local_cs_view_help),
    ("TEST.native_command", test_local_native_test_command),
    ("PANEL.expose_menu_ports", test_expose_menu_ports),
    ("EXPOSE.share_session", test_expose_share_session),
    ("EXPOSE.static_html", test_static_html),
    ("EXPOSE.local_expose", test_local_expose),
    ("EXPOSE.local_rest_boot_script", test_local_rest_and_boot_script),
    ("METAMODULE.rest_bindings", test_metamodule_rest_bindings),
    ("METAMODULE.expose_projection", test_metamodule_expose_projection),
    ("BUILD.protected_configuration_layout", test_protected_configuration_layout),
    ("BUILD.onboarding_missing_root", test_onboarding_missing_root),
    ("BUILD.manifest_schema_fixtures", test_manifest_schema_fixtures),
    ("BUILD.manifest_matrix", test_manifest_matrix_existing_validator),
    ("BUILD.manifest_strict_metadata", test_manifest_strict_metadata),
    ("BUILD.manifest_communication_ids", test_manifest_communication_ids),
    ("BUILD.manifest_selected_inventory", test_manifest_selected_inventory),
    ("BUILD.manifest_fail_closed", test_manifest_selection_fail_closed),
    ("BUILD.manifest_pins", test_manifest_pins_fail_closed),
    ("BUILD.manifest_static_bindings", test_manifest_static_bindings_fail_closed),
    ("BUILD.manifest_real_minimal", test_manifest_real_minimal),
    ("BUILD.manifest_adapter_v2", test_manifest_adapter_v2_fail_closed),
    ("BUILD.manifest_real_file", test_manifest_real_file),
    ("BUILD.manifest_real_expose", test_manifest_real_expose),
    ("BUILD.manifest_alias_fail_closed", test_manifest_alias_fail_closed),
    ("BUILD.manifest_real_sqlite", test_manifest_real_sqlite),
    ("BUILD.manifest_real_help", test_manifest_real_help),
    ("BUILD.manifest_real_import", test_manifest_real_import),
    ("BUILD.manifest_real_test", test_manifest_real_test),
)
