# deps: ["TEST", "BOOT", "BASIC", "MEM", "SQLITE", "IMPORT.CODE", "SETUP", "MENUPANEL", "DIALOG", "VIEW_ENGINE", "VIEW_MENU_HOST", "HELP", "CS_VIEW", "STATIC_HTML", "WEBENGINE", "EXPOSE_CONTROL"]
# libs: ["ERROR", "DEPENDENCY_VALIDATOR", "SOURCE_SNAPSHOT", "LOCAL_PROFILE", "PANEL_LIB", "ONBOARD_CONFIG"]
# target: CP
"""AIGMos 1.9 selected local CP checkout entrypoint (POSIX console).

BOOT owns the runtime; this host only selects capabilities, forwards local
CS input and advances the cooperative scheduler. Native fixtures are selected
for the CP development checkout, not HardCore. Public HTTP transports only;
no remote CS, AC emulation or extra runtime engine.
"""
import argparse
import json
import ipaddress
import shlex
from importlib import import_module
import os
from pathlib import Path
import select
import sys
import time

from system.boot import Boot, _root_valid, _boot_script
from system.lib.contracts.errors import Error
from system.lib.build.snapshot import Snapshot
from system.lib.build.dependency_validator import ValidationError
from system.lib.build.local_profile import selection, LOCAL_CP_ROOTS, ONBOARD_CP_ROOTS, CS_VIEW_ROOTS, TEST_CP_ROOTS, STATIC_CP_ROOTS, WEBENGINE_CP_ROOTS, LOCAL_ADAPTER_INTERFACES
from system.library.expose.static_html import instance_options as static_options, StaticHTMLBinding
from system.library.expose.webengine import WebEngineBinding, DEFAULT_PORT as WEBENGINE_PORT
from system.library.commands.expose_control import register as register_expose
from system.library.commands.basic import register
from system.library.adapters.mem import create_adapter as mem
from system.library.adapters.sqlite import RootBoundSQLiteFactory


SOURCE_ROOT = Path(__file__).resolve().parent
MAX_LINE_BYTES = 65536
POLL_SECONDS = 0.01


def default_exposes():
    """Both installed public Expose types are available, neither autostarts."""
    return {"instances": {">static": {"type": "static"},
                          ">webengine": {"type": "webengine"}},
            "boot_order": []}


def expose_options(expose, network_ip=None):
    """Host-owned transport selection, preserving the legacy static format."""
    if type(expose) is not dict:
        raise ValueError("Invalid local Expose configuration")
    if "instances" not in expose:
        return {name: ("static", *endpoint)
                for name, endpoint in static_options(expose).items()}
    instances = expose["instances"]
    if type(instances) is not dict or set(expose) - {"instances", "boot_order"}:
        raise ValueError("Invalid Expose catalog")
    normalized, kinds = {}, {}
    mixed = any(type(row) is dict and row.get("type") == "webengine"
                for row in instances.values())
    for name, row in instances.items():
        if type(row) is not dict or row.get("type") not in ("static", "webengine"):
            raise ValueError("Unselected Expose instance")
        kinds[name] = row["type"]
        copy = dict(row, type="static")
        if mixed:
            copy.setdefault("bind_ip", network_ip if network_ip is not None else "127.0.0.1")
        if kinds[name] == "webengine":
            copy.setdefault("port", WEBENGINE_PORT)
        normalized[name] = copy
    # Existing static-only catalogs retain their legacy behavior. A selected
    # WebEngine requires an explicit order, including [] for manual startup.
    if "webengine" in kinds.values() and "boot_order" not in expose:
        raise ValueError("WebEngine requires explicit boot_order")
    checked = dict(expose, instances=normalized)
    endpoints = static_options(checked)
    order = expose.get("boot_order", sorted(endpoints))
    # Do not silently reassign ports or stop the service that owns one.
    # A configured autostart collision is invalid; live bind is authoritative.
    if network_ip is not None and "webengine" in kinds.values():
        for i, name in enumerate(order):
            bind, port = endpoints[name]
            for previous in order[:i]:
                other, other_port = endpoints[previous]
                if port == other_port and (bind == other or "0.0.0.0" in (bind, other)):
                    raise ValueError("Conflicting Expose boot endpoints")
    return {name: (kinds[name], *endpoint) for name, endpoint in endpoints.items()}


def _local_config(config, components):
    """Reject optional configuration not owned by this explicit selection."""
    if set(components) != {"exposes"} or set(config) - {"instance_name", "ip", "group",
                                    "state", "event", "runner", "input", "ac",
                                    "errors", "logging"}:
        return False
    # Retain legacy config compatibility: identity fields are optional for
    # existing installations, explicit in every newly provisioned one.
    for field in ("instance_name", "ip", "group"):
        if field in config:
            value = config[field]
            if (type(value) is not str or not value or value != value.strip()
                    or len(value) > 128
                    or any(ord(char) < 32 or ord(char) == 127 for char in value)):
                return False
            if field == "ip":
                try:
                    ipaddress.ip_address(value)
                except ValueError:
                    return False
    state = config["state"]
    bindings = state["bindings"]
    if (set(state) - {"backend", "structured", "bindings", "custom"}
            or state.get("backend", "sqlite") != "sqlite"
            or state.get("structured", False) != ("#SETUPS" in bindings)
            or state.get("custom", [])
            or set(bindings) - {"$SQLITE", "$MEM", "#SETUPS"}
            or "$SQLITE" not in bindings
            or set(config["event"]) != {"capacity"}
            or set(config["runner"]) - {"capacity", "modes"}
            or config.get("input", {}) not in ({}, {"root": "$I"})
            or config.get("ac", {}) not in ({}, {"enabled": False})):
        return False
    try:
        expose_options(components["exposes"], config.get("ip", "127.0.0.1"))
    except ValueError:
        return False
    for name, binding in bindings.items():
        if type(binding) is not dict or set(binding) != {"adapter", "config"}:
            return False
        options = binding["config"]
        if type(options) is not dict:
            return False
        if name == "$MEM":
            if binding["adapter"] != "mem" or options:
                return False
        else:
            if binding["adapter"] != "sqlite" or set(options) != {"path"}:
                return False
            path = options["path"]
            if (type(path) is not str or not path or "\x00" in path
                    or path == ":memory:" or path.startswith("file:")):
                return False
    return True


def _local_dependencies(root, config, components):
    if not _root_valid(config) or not _local_config(config, components):
        return False
    bindings = config["state"]["bindings"]
    protected = (root / "config").resolve()
    for mount in ("$SQLITE", "#SETUPS"):
        if mount not in bindings:
            continue
        path = (root / bindings[mount]["config"]["path"]).resolve()
        if (path == protected or protected in path.parents
                or path in ((root / "config.json").resolve(), (root / "boot.cs").resolve())):
            return False
    if "#SETUPS" in bindings:
        basic = (root / bindings["$SQLITE"]["config"]["path"]).resolve()
        setups = (root / bindings["#SETUPS"]["config"]["path"]).resolve()
        if basic == setups or (basic.exists() and setups.exists()
                               and os.path.samefile(basic, setups)):
            return False
    return True


def _native_test_report(execute):
    """Project the existing native test command through pre-BOOT CS."""
    result = execute("test all")
    if result.is_failure():
        lines = result.error.record["message"].splitlines()
    else:
        lines = result.value.splitlines()
    totals = [line for line in lines if line.startswith("TOTAL ")]
    detail = [line for line in lines if not line.startswith("TOTAL ")]
    report = totals[:16] + detail[:4000]
    if len(detail) > 4000:
        report.append("Additional output omitted.")
    return not result.is_failure() and bool(totals), report

def needs_onboarding(root):
    """Only absence of the canonical system document triggers onboarding."""
    return not os.path.lexists(Path(root) / "config/config.json")


def onboard(root, run_view=None, run_tests=None, port_reader=None):
    """Explicit local onboarding on a volatile composition of actual BOOT.

    No persistent runtime, network, AC emulation or scheduler execution.
    Close the temporary composition before normal BOOT is constructed.
    """
    from system.lib.onboarding import configuration, publish, DRAFT_DEFAULTS, startup_menu, existing_exposes, import_system_library
    from system.lib.panel.dialog import DialogSession
    from system.library.commands.dialog import bind as bind_dialog
    from system.library.commands.setup.configure import bind as bind_configure
    from system.library.commands.setup.commit import bind as bind_commit
    from system.library.commands.setup.test import bind as bind_test
    from system.library.commands.setup.expose.open import bind as bind_expose_open
    from system.library.commands.setup.expose.order import bind as bind_expose_order
    from system.library.commands.setup.expose.ports import bind as bind_expose_ports
    from system.lib.expose_ports import port_lines
    from system.library.panels.menupanel import MenuPanel
    from system.view.engine import ViewEngine, PanelRegistry, ViewSession
    from system.view.menu_host import menu_factory, run_menu

    root = Path(root).resolve()
    if not root.is_dir() or not needs_onboarding(root):
        raise ValueError("Onboarding requires an unprovisioned directory")
    # Other owner documents and obsolete root files do not decide whether
    # this installation is provisioned. Existing Expose settings are retained.
    saved_exposes = existing_exposes(root)
    selected = expose_options(saved_exposes if saved_exposes is not None else default_exposes())
    available = sorted(selected)
    initial_order = [] if saved_exposes is None else saved_exposes.get("boot_order", available)
    defaults = dict(DRAFT_DEFAULTS, expose_order=list(initial_order))
    selection(Snapshot(SOURCE_ROOT), "CP", ONBOARD_CP_ROOTS + TEST_CP_ROOTS)
    import_code = import_module("system.library.commands.import.code")
    temporary_config = {
        "state": {"backend": "mem", "structured": True, "bindings": {
            "$MEM": {"adapter": "mem", "config": {}},
            "#SETUPS": {"adapter": "mem", "config": {}}}},
        "event": {"capacity": 1}, "runner": {"capacity": 1},
        "ac": {"enabled": False},
    }
    active = None
    committed = False
    views = ViewSession()

    def execute(line):
        return boot.execute(line)

    def prepare(draft):
        candidate = configuration(draft["event"], draft["runner"],
                                  **{field: draft[field] for field in
                                     ("instance_name", "ip", "group",
                                      "state_path", "setups_path")})
        if saved_exposes is not None:
            if draft["expose_order"] != initial_order:
                raise ValueError("Existing Expose configuration is retained during onboarding")
            exposes = saved_exposes
        else:
            exposes = dict(default_exposes(), boot_order=list(draft["expose_order"]))
        if not _local_dependencies(root, candidate, {"exposes": exposes}):
            raise ValueError("Invalid selected configuration")
        for mount in ("$SQLITE", "#SETUPS"):
            path = root / candidate["state"]["bindings"][mount]["config"]["path"]
            resolved = path.resolve()
            if (not resolved.parent.is_dir()
                    or path.is_symlink()
                    or (resolved.exists() and not resolved.is_file())):
                raise ValueError("Invalid SQLite storage path")
        return {"config.json": candidate, "exposes.json": exposes}

    def commit(candidate):
        nonlocal committed
        if candidate["system_library_import"] is True:
            import_system_library(root, SOURCE_ROOT)
        publish(root, candidate["config.json"], candidate["exposes.json"],
                lambda config, exposes: _local_dependencies(root, config, {"exposes": exposes}))
        committed = True

    def open_expose_menu():
        # Switch to an existing View instance. Rendering is owned by the
        # shared host loop, never by a CS command or nested dialog loop.
        views.open("|EXPOSE")

    def commands(registry, state, ter, expose, config, components,
                 errors, restricted, authorize):
        names = register(registry, errors, state, None, None)
        from tests.system.native_catalog import register_native
        register_native(registry, errors)
        registry.register_source("/system/library/commands/import/code.py",
                                 import_code.bind(errors, state, SOURCE_ROOT,
                                                  protected_roots=(root,)), effect="write")
        registry.register_source("/system/library/commands/dialog.py",
                                 bind_dialog(errors, lambda: active), effect="control")
        registry.register_source("/system/library/commands/setup/configure.py",
                                 bind_configure(errors, execute), effect="write")
        registry.register_source("/system/library/commands/setup/commit.py",
                                 bind_commit(errors, execute, prepare, commit), effect="write")
        registry.register_source("/system/library/commands/setup/test.py",
                                 bind_test(errors, execute, (lambda: _native_test_report(execute))
                                           if run_tests is None else run_tests), effect="control")
        registry.register_source("/system/library/commands/setup/expose/open.py",
                                 bind_expose_open(errors, open_expose_menu), effect="control")
        # Existing owner settings are read-only during initial provisioning.
        # No actual listeners are opened by the volatile setup runtime.
        def retained_order(raw, context):
            from system.hc.cs.outcome import success
            if raw.strip():
                errors.fail("CS_ARGUMENT", "Expose order takes no arguments", "SETUP")
            return success(list(initial_order))

        registry.register_source("/system/library/commands/setup/expose/order.py",
                                 retained_order if saved_exposes is not None else
                                 bind_expose_order(errors, execute, available), effect="write")
        registry.register_source("/system/library/commands/setup/expose/ports.py",
                                 bind_expose_ports(errors, execute, port_lines if port_reader is None
                                                   else port_reader), effect="control")
        return names

    def read(address):
        return execute("get " + address).require_success().value

    def bind_dialogs(renderer):
        nonlocal active
        active = None if renderer is None else DialogSession(
            "onboarding", renderer, read, execute)

    boot = Boot("CP", str(root), ("$MEM", "#SETUPS"), ("#SETUPS",), "$MEM",
                {"mem": (mem, ("storage", "navigation", "atomic_tree"))},
                None, lambda state, components: ({}, {}, {}),
                lambda config, components: config == temporary_config and not components,
                reader=lambda path: json.dumps(temporary_config),
                script_reader=lambda path: None, contextual_command_setup=commands,
                adapter_interfaces=LOCAL_ADAPTER_INTERFACES)
    try:
        boot.start()
        execute("import.code library/setups #SETUPS").require_success()
        for field, value in defaults.items():
            execute("set $onboarding:" + field + " " +
                    json.dumps(value, ensure_ascii=True)).require_success()
        registry = PanelRegistry()
        registry.register("menupanel", menu_factory(MenuPanel, execute))
        registry.seal()
        engine = ViewEngine(registry)
        for handle, name in (("|ONBOARDING", "onboarding"), ("|EXPOSE", "expose")):
            template = (SOURCE_ROOT / "system/library/views" / name / "view.tmpl").read_text(
                encoding="utf-8")
            views.register(handle, engine.compose(template))
        views.open("|ONBOARDING")
        runner = run_menu if run_view is None else run_view
        runner(views, bind_dialogs, lambda: committed, lambda: startup_menu(execute))
        return committed
    finally:
        try:
            bind_dialogs(None)
            views.close()
        finally:
            boot.close()


def build(root, interactive=False, view_info=None, test_enabled=True):
    """Bind the existing runtime to an explicitly validated local selection."""
    root = Path(root).resolve()
    # Ordinary source closure gate before opening any selected adapter.
    # This is not a signature check or full installation/artifact validator.
    roots = (CS_VIEW_ROOTS if interactive else LOCAL_CP_ROOTS) + STATIC_CP_ROOTS + WEBENGINE_CP_ROOTS
    if test_enabled:
        roots += TEST_CP_ROOTS
    report = selection(Snapshot(SOURCE_ROOT), "CP", roots)
    if not report["selected"] or report["validation"]["target"] != "CP":
        raise ValueError("Invalid local source selection")

    # "import" is a Python keyword. The exact build-selected module path
    # is a trusted literal, never derived from CS input or configuration.
    # This checkout launcher is outside the current static source scope.
    import_code = import_module("system.library.commands.import.code")

    bundled = str(SOURCE_ROOT / "library/setups")
    setup_enabled = False
    initial_script = []

    def dependencies(config, components):
        return _local_dependencies(root, config, components)

    def restore(state, components):
        if setup_enabled:
            present, value = state.get_entry("$system.setup:initialized")
            if present and value is not True:
                raise ValueError("Invalid setup initialization marker")
            if not present:
                # Preserve installations with an existing imported tree.
                if not state.list_entries("#SETUPS"):
                    initial_script.append("import.code " + shlex.quote(bundled) + " #SETUPS")
                initial_script.append("set $system.setup:initialized true")
        return {}, {}, {}

    def scripts(path):
        original = _boot_script(path)
        return "\n".join(initial_script + ([original] if original is not None else [])) or None

    def commands(registry, state, ter, expose, config, components,
                 errors, execute, authorize):
        nonlocal setup_enabled
        from system.library.commands.help import register as register_help
        names = register(registry, errors, state, ter, expose)
        register_expose(registry, errors, expose)
        register_help(registry, errors)
        if test_enabled:
            from tests.system.native_catalog import register_native
            register_native(registry, errors)
        if view_info is not None:
            view_info["name"] = config.get("instance_name", "AIGMos")
        setup_enabled = "#SETUPS" in config["state"]["bindings"]
        if setup_enabled:
            registry.register_source("/system/library/commands/import/code.py",
                                     import_code.bind(errors, state, root,
                                         {bundled: (SOURCE_ROOT, "library/setups")}),
                                     effect="write")
        return names

    def validate_exposes(value):
        expose_options(value)
        return True

    def expose_setup(config, components, errors, execute, restricted):
        selected = expose_options(components["exposes"], config.get("ip", "127.0.0.1"))
        return {name: (StaticHTMLBinding(str(root), bind, port, errors)
                       if kind == "static" else
                       WebEngineBinding(SOURCE_ROOT, bind, port, errors))
                for name, (kind, bind, port) in selected.items()}

    # No selected durable TER definition source yet. An empty definition
    # set is explicit for this profile, not a recovery implementation.
    return Boot("CP", str(root), ("$SQLITE", "$MEM", "#SETUPS"), (), "$SQLITE",
                {"mem": (mem, ("storage", "navigation", "atomic_tree")),
                 "sqlite": (RootBoundSQLiteFactory(root).open, ("storage", "navigation", "atomic_tree"))},
                None, restore, dependencies, contextual_command_setup=commands,
                script_reader=scripts, expose_setup=expose_setup,
                owners={"exposes": validate_exposes},
                expose_clock=lambda: time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()),
                adapter_interfaces=LOCAL_ADAPTER_INTERFACES)


def _diagnostic(error):
    print("ERROR " + error.record["code"] + ": " + error.record["message"],
          file=sys.stderr, flush=True)


def console(boot, fd, interactive=False):
    """One runtime thread; nonblocking POSIX line ingress and bounded buffer."""
    buffer = b""
    eof = False
    failed = False
    print("AIGMos 1.9 | CP local | Ctrl-D to exit", flush=True)
    if interactive:
        print("CS> ", end="", flush=True)
    while True:
        result = boot.step()
        if isinstance(result, Error):
            _diagnostic(result)
            failed = True

        if b"\n" in buffer:
            raw, buffer = buffer.split(b"\n", 1)
        elif eof:
            if not buffer:
                break
            raw, buffer = buffer, b""
        else:
            if len(buffer) > MAX_LINE_BYTES:
                print("ERROR: CS input exceeds local line limit", file=sys.stderr)
                return 1
            ready, _, _ = select.select([fd], [], [], POLL_SECONDS)
            if ready:
                chunk = os.read(fd, 4096)
                if chunk:
                    buffer += chunk
                else:
                    eof = True
            continue

        if len(raw) > MAX_LINE_BYTES:
            print("ERROR: CS input exceeds local line limit", file=sys.stderr)
            return 1
        try:
            line = raw.decode("utf-8").rstrip("\r")
        except UnicodeError:
            print("ERROR: Invalid UTF-8 CS input", file=sys.stderr)
            failed = True
        else:
            if line.strip():
                outcome = boot.execute(line)
                print(outcome.cso(), flush=True)
                if outcome.is_failure():
                    _diagnostic(outcome.error)
                    failed = True
        if interactive:
            print("CS> ", end="", flush=True)
    return int(failed)


def selected_coder_root(source):
    """Owner-selected private Coder root; the file contains only its path."""
    marker = Path(source) / ".aigmos-instance"
    if not os.path.lexists(marker):
        return None
    if marker.is_symlink() or not marker.is_file():
        raise ValueError("Invalid local installation selection")
    path = Path(marker.read_text(encoding="utf-8").strip())
    if not path.is_absolute():
        raise ValueError("Invalid local installation path")
    path = path.resolve()
    if (path == Path(source).resolve() or
            not (path / "config/config.json").is_file() or
            not (path / "config/coder.json").is_file()):
        raise ValueError("Selected Coder installation is incomplete")
    return path


def remember_coder_root(source, root):
    """Publish a local launch selection, never replace owner configuration."""
    marker = Path(source) / ".aigmos-instance"
    root = Path(root).resolve()
    if selected_coder_root(source) == root:
        return
    if (root == Path(source).resolve() or
            not (root / "config/config.json").is_file() or
            not (root / "config/coder.json").is_file()):
        raise ValueError("Cannot select an unprovisioned Coder root")
    # Publish only a complete file; never follow or replace a marker.
    from tempfile import NamedTemporaryFile
    temporary = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=marker.parent,
                                prefix=".aigmos-instance.", delete=False) as stream:
            temporary = stream.name
            stream.write(str(root) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, marker)
    finally:
        if temporary is not None:
            os.unlink(temporary)


def select_launch(args, interactive, source=SOURCE_ROOT, ask=input):
    """Resolve the default invocation without granting or changing authority."""
    source = Path(source).resolve()
    if args.root is not None:
        root = Path(args.root).expanduser().resolve()
        profile = args.profile or ("coder" if (root / "config/coder.json").is_file() else "local")
        return root, profile, False
    if args.profile != "local":
        remembered = selected_coder_root(source)
        if remembered is not None:
            return remembered, "coder", False
    profile = args.profile
    if profile is None and needs_onboarding(source) and interactive:
        while True:
            choice = ask("Installation [1: AIGMos / 2: AIGMos Coder] (1): ").strip()
            if choice in ("", "1", "2"):
                profile = "coder" if choice == "2" else "local"
                break
    if profile != "coder":
        return source, "local", False
    if not interactive or args.initialize:
        raise ValueError("Choose a private Coder root in a local terminal")
    default = Path.home() / ".local/share/aigmos/coder"
    value = ask("Coder installation directory [" + str(default) + "]: ").strip()
    root = Path(value).expanduser().resolve() if value else default.resolve()
    if root == source or source in root.parents:
        raise ValueError("Choose a private Coder directory outside the source checkout")
    return root, "coder", True


def main(argv=None):
    parser = argparse.ArgumentParser(description="AIGMos 1.9 local CP runtime")
    parser.add_argument("--root",
                        help="Installation root containing config/config.json, config/exposes.json and optional boot.cs")
    parser.add_argument("--profile", choices=("local", "coder"),
                        help="Trusted local build selection; coder is the isolated development vertical")
    parser.add_argument("--initialize", action="store_true", help="Provision a fresh Coder development root")
    parser.add_argument("--routine", choices=("all","architecture","review","plan","implementation","routine","role","tool"),
                        default="all", help="Selected Coder workflow set")
    parser.add_argument("--model")
    parser.add_argument("--digest")
    parser.add_argument("--cert")
    parser.add_argument("--key")
    parser.add_argument("--bind", default="127.0.0.1")
    parser.add_argument("--host")
    parser.add_argument("--port", type=int, default=80)
    parser.add_argument("--ollama-port", type=int, default=11434)
    parser.add_argument("--num-ctx", type=int, default=24576)
    parser.add_argument("--max-tokens", type=int, default=4096)
    parser.add_argument("--timeout", type=int, default=900)
    args = parser.parse_args(argv)
    if args.initialize and (args.profile != "coder" or args.root is None):
        parser.error("--initialize is only for an explicitly selected new Coder root")
    if os.name != "posix":
        print("ERROR: This local CP console currently requires POSIX stdin",
              file=sys.stderr)
        return 1
    boot = None
    status = 1
    try:
        interactive = sys.stdin.isatty() and sys.stdout.isatty()
        root, profile, remember = select_launch(args, interactive)
        view_info = {}
        credential = None
        if profile == "coder":
            if not interactive or root == SOURCE_ROOT:
                parser.error("Coder requires a separate private installation and local terminal")
            from development.coderunner.expose import prepare_console, configure_console
            if remember and not root.exists():
                configure_console(args)
            elif remember and not (root / "config/coder.json").is_file():
                raise ValueError("Existing directory is not a Coder installation")
            boot, credential, browser_url, runners = prepare_console(root, args)
            view_info["name"] = "AIGMos Coder (development)"
            boot.start()
            for runner in runners:
                boot.execute("run.start " + runner, credential).require_success()
            if remember:
                remember_coder_root(SOURCE_ROOT, root)
            print("Browser URL after Expose start: " + browser_url)
            print("Copy the volatile HTTPS bearer token:")
            print(credential, flush=True)
            input("Press Enter after copying; then /expose -> >webengine -> S. ")
        else:
            if needs_onboarding(root):
                if not interactive:
                    print("ERROR CONFIG_READ: config/config.json missing; onboarding requires an interactive terminal.",
                          file=sys.stderr)
                    return 1
                if not onboard(root):
                    print("Onboarding cancelled; no configuration created.", file=sys.stderr)
                    return 1
            boot = build(root, interactive, view_info)
            boot.start()
        if interactive:
            from system.view.engine import ViewEngine, PanelRegistry
            from system.view.cs_host import ConsoleSession, compose_console, run_console
            session = ConsoleSession((boot.execute if credential is None else
                                      lambda line: boot.execute(line, credential)), boot.step,
                                     view_info["name"] + " | AIGMos 1.9 | CS")
            template = (SOURCE_ROOT / "system/library/views/cs/view.tmpl").read_text(
                encoding="utf-8")
            status = run_console(compose_console(ViewEngine, PanelRegistry, template, session),
                                 session)
        else:
            status = console(boot, sys.stdin.fileno())
    except KeyboardInterrupt:
        status = 130
    except Error as error:
        _diagnostic(error)
    except ValidationError as error:
        # Source validation diagnostics describe the selected source graph,
        # not private runtime configuration. Preserve the precise failure.
        print("ERROR: Source validation failed: " + str(error), file=sys.stderr)
    except (OSError, ValueError, EOFError):
        print("ERROR: Local runtime composition or console failed. Check installation, network, model and TLS configuration.", file=sys.stderr)
    finally:
        if boot is not None:
            try:
                boot.close()
            except Error as error:
                _diagnostic(error)
                status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
