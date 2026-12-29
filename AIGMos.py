# deps: ["TEST", "BOOT", "BASIC", "MEM", "SQLITE", "IMPORT.CODE", "SETUP", "MENUPANEL", "DIALOG", "VIEW_ENGINE", "VIEW_MENU_HOST", "HELP", "CS_VIEW", "STATIC_HTML", "WEBENGINE", "WEB_AUTHORING", "EXPOSE_CONTROL", "LIB", "INSTALL", "SITE", "EDITOR_DEFINITIONS"]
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
import re
import shlex
from importlib import import_module
import os
from pathlib import Path
import select
import stat
import sys
import time

from system.boot import Boot, _root_valid, _boot_script
from system.lib.contracts.errors import Error
from system.lib.build.snapshot import Snapshot
from system.lib.build.dependency_validator import ValidationError
from system.lib.build.local_profile import selection, LOCAL_CP_ROOTS, ONBOARD_CP_ROOTS, CS_VIEW_ROOTS, TEST_CP_ROOTS, STATIC_CP_ROOTS, WEBENGINE_CP_ROOTS, WEB_AUTHORING_CP_ROOTS, REST_CP_ROOTS, LIB_CP_ROOTS, INSTALL_CP_ROOTS, SITE_CP_ROOTS, EDITOR_CP_ROOTS, LOCAL_ADAPTER_INTERFACES
from system.library.expose.static_html import instance_options as static_options, StaticHTMLBinding
from system.library.expose.webengine import WebEngineBinding, DEFAULT_PORT as WEBENGINE_PORT
from system.library.commands.expose_control import register as register_expose
from system.library.commands.basic import register
from system.library.adapters.mem import create_adapter as mem
from system.library.adapters.sqlite import RootBoundSQLiteFactory
from system.lib.onboarding import base_library_bindings, library_bindings, role_library_bindings, system_prompt_bindings, library_directory, provision_user_libraries


SOURCE_ROOT = Path(__file__).resolve().parent
MAX_LINE_BYTES = 65536
POLL_SECONDS = 0.01


def make_definition_projection(root, source, port, errors, execute, restricted, tool_commands=None, *, chat_target=None):
    """Host composition of selected SYSTEM interfaces; no peer imports."""
    from system.library.commands.install import installed_views
    from system.view.engine import resolve_template, project_web_layout
    from system.library.expose.webengine import public_assets
    from system.library.expose.definition_projection import DefinitionProjection

    def selected_layouts(composition):
        records = restricted("get $system.install:modules").require_success().value
        templates = installed_views(records, composition)
        return tuple((module, project_web_layout(resolve_template(templates, module + "/view.tmpl")))
                     for module in records[composition]["components"])

    return DefinitionProjection(root, source, port, errors, execute, restricted,
                                selected_layouts=selected_layouts, public_assets=public_assets, tool_commands=tool_commands,
                                chat_target=chat_target)


def default_exposes():
    """Both installed public Expose types are available, neither autostarts."""
    return {"instances": {">static": {"type": "static"},
                          ">webengine": {"type": "webengine"}},
            "boot_order": []}


def expose_sharing(value):
    """Owner-provisioned external TLS endpoints. No external autostart."""
    if type(value) is not dict or set(value) - {"lan", "public"}:
        raise ValueError("Invalid Expose sharing selection")
    result = {}
    lan = tuple(ipaddress.ip_network(net) for net in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))
    for mode, row in value.items():
        if (type(row) is not dict or (set(row) - ({"public_ip"} if mode == "public" else set())) != {"bind_ip", "host", "certfile", "keyfile"}
                or any(type(v) is not str or not v or len(v) > 1024 or
                       any(ord(c) < 32 or ord(c) == 127 for c in v) for v in row.values())
                or not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9.-]{0,251}[A-Za-z0-9])?", row["host"])
                or not Path(row["certfile"]).is_absolute() or not Path(row["keyfile"]).is_absolute()):
            raise ValueError("Invalid Expose TLS owner configuration")
        ip = ipaddress.ip_address(row["bind_ip"])
        if (ip.version != 4 or ip.is_loopback or ip.is_multicast or ip.is_link_local
                or (mode == "lan" and not any(ip in net for net in lan))):
            raise ValueError("Selected sharing requires an explicit external IPv4 bind")
        selected = dict(row)
        if mode == "public":
            # PUBLIC is an explicit operator choice to listen on every IPv4
            # interface. The advertised address is a separate owner value.
            selected["bind_ip"] = "0.0.0.0"
            if "public_ip" in row:
                address = ipaddress.ip_address(row["public_ip"])
                if address.version != 4 or not address.is_global or address.is_multicast:
                    raise ValueError("Invalid advertised public IPv4")
            else:
                try:
                    address = ipaddress.ip_address(row["host"])
                except ValueError:
                    address = None
                if address is not None and address.version == 4 and address.is_global and not address.is_multicast:
                    selected["public_ip"] = str(address)
        result[mode] = selected
    return result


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
        if type(row) is not dict or row.get("type") not in ("static", "webengine", "rest"):
            raise ValueError("Unselected Expose instance")
        kinds[name] = row["type"]
        copy = dict(row, type="static")
        if kinds[name] == "rest":
            from system.library.expose.rest import _event_bindings
            mode = copy.pop("mode", None)
            if mode not in ("$", "#") or "port" not in copy:
                raise ValueError("REST requires an explicit mode and port")
            if "rest_modules" in copy:
                from system.library.commands.install import rest_module_selection
                if mode != "#" or "post_events" in copy:
                    raise ValueError("Select package REST events or explicit owner events in structured mode")
                rest_module_selection(copy.pop("rest_modules"))
            if "post_events" in copy:
                if mode != "#" or type(copy["post_events"]) is not dict:
                    raise ValueError("REST events require structured mode")
                _event_bindings(copy.pop("post_events"))
            if "site" in copy:
                site = copy.pop("site")
                if (type(site) is not str or not re.fullmatch(r"#SITE:[A-Za-z0-9][A-Za-z0-9_-]*", site)
                        or mode != "#" or site[6:] not in row.get("rest_modules", [])):
                    raise ValueError("REST SITE requires an explicitly selected installed module")
            if copy.setdefault("bind_ip", "127.0.0.1") != "127.0.0.1":
                raise ValueError("Local REST requires loopback")
        if mixed:
            copy.setdefault("bind_ip", network_ip if network_ip is not None else "127.0.0.1")
        if kinds[name] == "webengine":
            if "authoring" in copy and type(copy["authoring"]) is not bool:
                raise ValueError("Invalid WebEngine authoring selection")
            if copy.get("authoring") and copy.get("site"):
                raise ValueError("Select public SITE or local authoring, not both")
            copy.pop("authoring", None)
            site = copy.get("site", False)
            if type(site) is not bool and (type(site) is not str or
                    not re.fullmatch(r"#SITE:[A-Za-z0-9][A-Za-z0-9_-]*", site)):
                raise ValueError("Invalid WebEngine site selection")
            copy.pop("site", None)
            interactive = copy.pop("interactive", False)
            if type(interactive) is not bool or (interactive and (type(site) is not str or row.get("authoring"))):
                raise ValueError("Interactive WebEngine requires a named SITE")
            if "sharing" in copy:
                if not interactive:
                    raise ValueError("Sharing requires an interactive SITE")
                expose_sharing(copy.pop("sharing"))
            copy.setdefault("port", WEBENGINE_PORT)
        normalized[name] = copy
    # Existing static-only catalogs retain their legacy behavior. A selected
    # WebEngine requires an explicit order, including [] for manual startup.
    if "boot_order" not in expose:
        if "webengine" in kinds.values():
            raise ValueError("WebEngine requires explicit boot_order")
        if "rest" in kinds.values():
            raise ValueError("REST requires explicit boot_order")
    checked = dict(expose, instances=normalized)
    endpoints = static_options(checked)
    for name, row in instances.items():
        if row.get("authoring") is True and (kinds[name] != "webengine" or endpoints[name][0] != "127.0.0.1"):
            raise ValueError("Authoring requires explicit loopback WebEngine")
        if row.get("interactive") is True and (kinds[name] != "webengine" or row.get("bind_ip") != "127.0.0.1" or endpoints[name][0] != "127.0.0.1"):
            raise ValueError("Interactive SITE requires loopback WebEngine")
        if row.get("site"):
            address = ipaddress.ip_address(endpoints[name][0])
            if address.is_unspecified or not address.is_private:
                raise ValueError("Selected SITE requires a local/LAN bind address")
    order = expose.get("boot_order", sorted(endpoints))
    # Do not silently reassign ports or stop the service that owns one.
    # A configured autostart collision is invalid; live bind is authoritative.
    if network_ip is not None and any(kind in ("webengine", "rest") for kind in kinds.values()):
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
                                    "errors", "logging", "exp"}:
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
    from system.lib.expressions import valid_config as valid_exp
    exp = config.get("exp")
    if "exp" in config and (not valid_exp(exp) or exp["source"] != "lib"
                            or exp["path"] != "library/expressions"):
        return False
    libraries = library_bindings()
    selected_libraries = set(bindings).intersection(libraries)
    role_libraries = role_library_bindings()
    selected_roles = set(bindings).intersection(role_libraries)
    libraries.update(role_libraries)
    prompt_libraries = system_prompt_bindings()
    selected_prompts = set(bindings).intersection(prompt_libraries)
    libraries.update(prompt_libraries)
    if (set(state) - {"backend", "structured", "bindings", "custom"}
            or state.get("backend", "sqlite") != "sqlite"
            or state.get("structured", False) != (bool({"#SETUPS", "#SITE", "#CHAT", "#BOT", "#REST"}.intersection(bindings)) or bool(selected_libraries))
            or state.get("custom", [])
            or set(bindings) - ({"$SQLITE", "$MEM", "#SETUPS", "#SITE", "#CHAT", "#BOT", "#REST"} | set(libraries))
            or (selected_libraries and selected_libraries not in (set(base_library_bindings()), set(library_bindings())))
            or (selected_roles and selected_roles != set(role_libraries))
            or (selected_prompts and selected_prompts != set(prompt_libraries))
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
    for row in components["exposes"].get("instances", {}).values():
        if row.get("type") == "rest":
            if (exp is None or (row["mode"] == "#" and "#REST" not in bindings)
                    or ("rest_modules" in row and not set(base_library_bindings()).issubset(bindings))):
                return False
    if "#SITE" not in bindings and any(
            row.get("site")
            for row in components["exposes"].get("instances", {}).values()):
        return False
    if any(row.get("authoring") is True for row in components["exposes"].get("instances", {}).values()):
        if "#SITE" not in bindings or not set(library_bindings()).issubset(bindings):
            return False
    for name, binding in bindings.items():
        if type(binding) is not dict or set(binding) != {"adapter", "config"}:
            return False
        options = binding["config"]
        if type(options) is not dict:
            return False
        if name in libraries:
            if binding != libraries[name]:
                return False
        elif name == "$MEM":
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
    for mount, spec in {**library_bindings(), **role_library_bindings(), **system_prompt_bindings()}.items():
        if mount in bindings:
            try:
                library_directory(root, spec["config"]["directory"])
            except (OSError, ValueError):
                return False
    if "exp" in config:
        try:
            library_directory(root, config["exp"]["path"])
        except (OSError, ValueError):
            return False
    protected = (root / "config").resolve()
    definition_dirs = tuple((root / spec["config"]["directory"]).resolve()
                            for name, spec in {**library_bindings(), **role_library_bindings(), **system_prompt_bindings()}.items() if name in bindings)
    if "exp" in config:
        definition_dirs += (library_directory(root, config["exp"]["path"]).resolve(),)
    sqlite_paths = []
    for mount in ("$SQLITE", "#SETUPS", "#SITE", "#CHAT", "#BOT", "#REST"):
        if mount not in bindings:
            continue
        path = (root / bindings[mount]["config"]["path"]).resolve()
        if (any(path == directory or directory in path.parents for directory in definition_dirs)
                or path == protected or protected in path.parents
                or path in ((root / "config.json").resolve(), (root / "boot.cs").resolve())):
            return False
        if any(path == previous or (path.exists() and previous.exists()
                                     and os.path.samefile(path, previous))
               for previous in sqlite_paths):
            return False
        sqlite_paths.append(path)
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
            provision_user_libraries(root)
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


def selected_chat_modules(root):
    """Explicit local package selection from the existing Expose owner."""
    try:
        catalog = json.loads((root / "config/exposes.json").read_text(encoding="utf-8"))
        expose_options(catalog)
    except (OSError, ValueError, TypeError, KeyError):
        return ()
    return tuple(sorted({row["site"][len("#SITE:"):] for row in catalog.get("instances", {}).values()
                         if row.get("interactive") is True}))


def local_q_document(root):
    """Read the explicit Q owner, without following a linked config path."""
    path = root / "config/q.json"
    if path.parent.is_symlink() or path.is_symlink():
        raise ValueError("Linked Q owner configuration")
    with path.open("rb") as stream:
        raw = stream.read(262145)
    if len(raw) > 262144:
        raise ValueError("Q owner configuration too large")
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate Q owner member")
            result[key] = value
        return result

    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)


def local_provider_adapters(specs, supplied=None):
    from system.library.adapters.ollama import Ollama
    if supplied is not None:
        if type(supplied) is dict:
            if set(supplied) != set(specs):
                raise ValueError("Fixture provider selection differs")
            return dict(supplied)
        if set(specs) != {"ollama"}:
            raise ValueError("Fixture requires exact provider mapping")
        return {"ollama": supplied}
    return {alias: Ollama(port=row["port"], provider_alias=alias)
            for alias, row in specs.items()}


def local_chat_row(identity, row, roles):
    """Validate a bounded instance declaration; identity is not a queue alias."""
    from system.cm.q.chat import Chat, bot_identity
    from system.cm.q.roles import _symbol
    from system.cm.q.queue import alias_name
    if (not alias_name(identity) or len(identity) > 64 or identity.casefold() in ("system", "q")
            or type(row) is not dict or not {"alias", "root", "input", "role"}.issubset(row)
            or set(row) - {"alias", "root", "input", "role", "prompt_scope",
                          "model_selection", "tool_scope", "mcp_scope", "history", "system_prompts",
                          "tools", "mcp", "prompt_collection", "routine", "stream_view"}
            or not alias_name(row["alias"])
            or not bot_identity(identity) or row["root"] != "#BOT:" + identity
            or type(row["role"]) is not str or not row["role"].startswith("#ROLE:")
            or row["input"] != "$" + identity + ":input"
            or row.get("model_selection", "$" + identity + ":model") != "$" + identity + ":model"):
        raise ValueError("Invalid selected chat declaration")
    if "routine" in row and (type(row["routine"]) is not str or len(row["routine"]) > 256
            or not re.fullmatch(r"&[A-Za-z0-9_.]+(?::[A-Za-z0-9_.]+)*", row["routine"])):
        raise ValueError("Invalid selected chat routine")
    stream_view = row.get("stream_view", {"response": "live", "thinking": "live", "qc": "live",
                                         "thinking_auto_close": True, "qc_auto_close": True})
    if (type(stream_view) is not dict or set(stream_view) !=
            {"response", "thinking", "qc", "thinking_auto_close", "qc_auto_close"}
            or stream_view["response"] not in ("live", "after")
            or any(stream_view[key] not in ("live", "after", "hidden") for key in ("thinking", "qc"))
            or any(type(stream_view[key]) is not bool for key in ("thinking_auto_close", "qc_auto_close"))):
        raise ValueError("Invalid chat stream presentation")
    for field, prefix in (("prompt_scope", "#P:"), ("tool_scope", "#T:"), ("mcp_scope", "#MCP:")):
        if field in row and row[field] != prefix + identity:
            raise ValueError("Chat scope must be instance-owned")
    role_ref = "#ROLE:" + _symbol(row["role"])[7:-5]
    pin = roles.pin(role_ref)
    role = roles.resolve(role_ref, pin)
    if "system_prompt" not in role or "output_schema" in role:
        raise ValueError("Selected local chat requires a plain chat role")
    grants = role.get("tool_grants", [])
    if grants and (not row.get("tool_scope")
                   or len(grants) > 32
                   or any(not ref.startswith("#T:") for ref in grants)):
        raise ValueError("Local BOT tools require exact instance-owned grants")
    # Retain persisted legacy fields for explicit owner reconciliation only.
    # Definition scope fields are editor ownership, not execution grants.
    for field, prefix, tail in (("tools", "#T:", r"[A-Za-z0-9_-]+(?::[A-Za-z0-9_-]+)*"),
                                ("mcp", "#MCP:", r"[A-Za-z0-9_-]+")):
        refs = row.get(field, [])
        pattern = re.escape(prefix + identity + ":") + tail
        if (type(refs) is not list or len(refs) > 32
                or any(type(ref) is not str or len(ref) > 256 or not re.fullmatch(pattern, ref)
                       for ref in refs) or len(set(refs)) != len(refs)
                or (refs and row.get("tool_scope" if field == "tools" else "mcp_scope") != prefix + identity)):
            raise ValueError("Invalid selected BOT capabilities")
    if len(row.get("tools", [])) + len(row.get("mcp", [])) > 32 or not set(row.get("tools", [])).issubset(grants):
        raise ValueError("Unadmitted BOT capabilities")
    scope = row.get("prompt_scope")
    selection = row["root"] + ":system"
    binding = Chat(row["root"], role_ref, pin, prompt_selection=selection,
                   prompt_scope=scope, history=row.get("history"), system_prompts=row.get("system_prompts", ()),
                   collection=row.get("prompt_collection"))
    return binding, dict(row, role=role_ref, identity=identity, history=binding.target,
                        stream_view=dict(stream_view),
                        prompt_selection=selection, label=role["role_id"].title(),
                        role_name=role["role_id"], model_selection="$" + identity + ":model")


def local_parent_routine(state, row):
    """One owner admission for the selected parent, reused at publication/run."""
    present, routine = state.get_entry(row["routine"])
    if not present:
        raise ValueError("Selected chat routine missing")
    return local_parent_commands(row, routine)


def local_parent_commands(row, routine):
    from system.hc.cs.parser import parse_line
    if type(routine) is not list or not routine:
        raise ValueError("Selected chat routine missing")
    head, raw = parse_line(routine[-1])
    if head not in ("q", "q." + row["alias"]) or raw.split(None, 1) != [row["root"], row["input"]]:
        raise ValueError("Selected chat routine must end with its selected Q input")
    return routine


def local_chat_seed(root, module):
    """Read one explicitly selected package template, never discover packages."""
    directory = root / "library/metamodules" / module
    path = directory / "chat.json"
    if not os.path.lexists(path):
        return None
    for part in (root / "library", root / "library/metamodules", directory, path):
        if part.is_symlink():
            raise ValueError("Linked chat package not selected")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 16384:
            raise ValueError("Unsafe chat declaration")
        raw = stream.read(16385)
    if len(raw) > 16384:
        raise ValueError("Chat declaration too large")
    def unique(pairs):
        row = {}
        for key, value in pairs:
            if key in row:
                raise ValueError("Duplicate chat field")
            row[key] = value
        return row
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)


def local_chat_selection(root, modules, provider=None):
    """Package declarations are only migration seeds, not live Q bindings."""
    from system.cm.q.composition import SelectedQ
    from system.cm.q.roles import Roles
    from system.cm.q.profiles import local_owner
    try:
        specs, defaults = local_owner(local_q_document(root))
    except FileNotFoundError:
        # Only setup's pre-provision validation may reach this branch;
        # BOOT requires an actual Q configuration.
        specs, defaults = {"ollama": {"type": "ollama", "port": 11434}}, {}
    providers = local_provider_adapters(specs, provider)
    roles = Roles.from_roots(SOURCE_ROOT / "system/library/roles", None)
    chats = {}
    for module in modules:
        row = local_chat_seed(root, module)
        if row is None:
            raise ValueError("Missing selected chat declaration")
        local_chat_row(module, row, roles)
        chats[module] = row

    def resource(kind, value):
        if kind == "model":
            return "model:" + ":".join(value[k] for k in ("provider", "model", "digest"))
        if kind in ("role", "target"):
            return value
        raise ValueError("Unselected local Q resource")

    q = SelectedQ(providers, {alias: "local" for alias in specs}, roles, {}, resource,
                  lambda plan, value: True, chats={}, parallelism=1,
                  ordered_qc_aliases=tuple(sorted(defaults)) or ("default",),
                  backend_groups={alias: "local" for alias in specs})
    q.local_provider_specs = specs
    return q, chats


def local_prompt_mount(state, ref):
    """The two systemprompt libraries require their exact configured mount."""
    from system.lib.contracts.symbol_syntax import SYSTEM_PROMPT_ROOTS
    for root in SYSTEM_PROMPT_ROOTS:
        if ref.startswith(root + ":") and state.resource_identity(ref, "storage")[0] != root:
            raise ValueError("System prompt library not provisioned")


def local_chat_store(q, state, selected, seeds, defaults, roles_selected=False, *, legacy=False, migrate=False):
    """Only the selected BOT mount admits a local chat. Legacy reads are offline only."""
    from system.cm.q.profiles import Profiles, chat_model_profile
    from system.cm.q.chat import bot_identity
    profiles = Profiles(defaults, q.locality)
    mount = "#BOT"

    def normalize(identity, raw):
        if not bot_identity(identity) or type(raw) is not dict:
            raise ValueError("Invalid BOT identity")
        if raw.get("root") == "$Q:" + identity:
            raw = dict(raw, root="#BOT:" + identity)
            if "history" in raw:
                old = raw["history"]
                if (type(old) is not str or not old.startswith("$Q:") or
                        not old.endswith(":ch") or not bot_identity(old[3:-3])):
                    raise ValueError("Invalid legacy BOT history")
                raw["history"] = "#BOT:" + old[3:-3] + ":chat"
        if raw.get("root") != "#BOT:" + identity:
            raise ValueError("Invalid BOT root")
        from system.cm.q.roles import _symbol
        return dict(raw, role="#ROLE:" + _symbol(raw.get("role"))[7:-5])

    def alias_profile(alias):
        found, override = state.get_entry("$Q:alias:" + alias + ":model")
        return chat_model_profile(profiles.resolve(alias), override if found else None, q.locality)

    def select_alias(alias, selection):
        from system.hc.cs.outcome import success
        base = profiles.resolve(alias)
        if selection is not None:
            checked = chat_model_profile(base, selection, q.locality)
            provider = q.providers[checked["provider"]]
            inventory = getattr(provider, "installed", None)
            if (not callable(inventory) or (checked["model"], checked["digest"]) not in inventory()):
                raise ValueError("Select an exact installed model and digest")
            selection = {key: checked[key] for key in selection}
        state.set("$Q:alias:" + alias + ":model", selection)
        return success()

    q.alias_profile, q.alias_selection = alias_profile, select_alias
    q.local_tool_rows = lambda identity, grants: local_tool_rows(state, identity, grants)
    q.local_bot_definition = lambda identity: state.get_entry("#BOT:" + identity)
    def system_entry(ref):
        local_prompt_mount(state, ref)
        return state.get_entry(ref)
    q.local_system_entry = system_entry
    q.local_symbol_refs = state.list_references
    q.local_system_bot = selected

    def raw_rows():
        if not selected:
            return {}
        rows = {}
        for identity in state.list_entries(mount):
            if identity.casefold() == "sm":
                continue
            present, raw = state.get_entry(mount + ":" + identity)
            if not present:
                # A payload subtree alone never admits a BOT.
                continue
            if len(rows) >= 256:
                raise ValueError("Invalid chat inventory")
            rows[identity] = raw
        return rows

    def inspect(identity, raw, rows, *, validate_history=True):
        from system.cm.q.roles import Roles, _symbol
        roles = q.roles
        if roles_selected:
            ref = "#ROLE:" + _symbol(raw["role"])[7:-5]
            present, definition = state.get_entry(ref)
            if not present:
                raise ValueError("Unselected role")
            roles = Roles({ref: definition})
        binding, row = local_chat_row(identity, raw, roles)
        if binding.root != "#BOT:" + identity:
            raise ValueError("Invalid persisted BOT root")
        base = alias_profile(row["alias"])
        found, override = state.get_entry(row["model_selection"])
        profile = chat_model_profile(base, override if found else None, q.locality)
        provider = q.providers[profile["provider"]]
        method = "stream_chat" if profile["stream"] else "chat"
        if not callable(getattr(provider, method, None)):
            raise ValueError("Missing selected provider capability")
        if binding.target != binding.own_target:
            # Share only an explicitly admitted instance's own history key.
            owner = binding.target[5:-5]
            prefix = "#BOT:"
            if owner not in rows or type(rows[owner]) is not dict or rows[owner].get("root") != prefix + owner:
                raise ValueError("Unselected shared history")
            if not state.get_entry(binding.target)[0]:
                raise ValueError("Missing shared history")
        found, history = state.get_entry(binding.target)
        if found and validate_history:
            binding.history(history)
        return binding, row, profile, roles

    def inventory():
        rows = raw_rows()
        result = {}
        for identity, raw in rows.items():
            try:
                result[identity] = inspect(identity, raw, rows, validate_history=False)[1]
            except (ValueError, KeyError, TypeError):
                # A malformed/deleted role or definition cannot admit work;
                # it must not prevent unrelated instances from being used.
                continue
        return result

    def resolve(identity):
        rows = raw_rows()
        return inspect(identity, rows[identity], rows)

    def publish(identity, raw, *, admitted=None):
        if not selected:
            raise ValueError("Provision chat storage through the selected owner configuration")
        rows = raw_rows()
        if identity not in rows and len(rows) >= 256:
            raise ValueError("Chat inventory limit")
        if any(other != identity and other.casefold() == identity.casefold() for other in rows):
            raise ValueError("Chat identity collision")
        previous = rows.get(identity)
        rows[identity] = raw
        binding, row, _, _ = inspect(identity, raw, rows if admitted is None else admitted)
        if row.get("routine") is not None and (previous is None or previous.get("routine") != row["routine"]):
            local_parent_routine(state, row)
        # A collection change cannot silently invalidate an active prompt.
        selected_prompt, active = state.get_entry(binding.prompt_selection)
        if selected_prompt and active:
            binding.prompt_reference(active)
        # Stage initialization, rollback ordinary errors; never replace history.
        created = []
        try:
            for ref, value in ((binding.target, {}), (row["prompt_selection"], ""), (row["model_selection"], None)):
                if ref is not None and not state.get_entry(ref)[0]:
                    state.set(ref, value)
                    created.append(ref)
            state.set(mount + ":" + identity, dict(raw, role=row["role"]))
        except Exception:
            for ref in reversed(created):
                state.delete(ref)
            raise
        def undo():
            if previous is None:
                state.delete(mount + ":" + identity)
            else:
                state.set(mount + ":" + identity, previous)
            for ref in reversed(created):
                state.delete(ref)
        return undo

    def prepare_install(identity, raw):
        if not selected:
            raise ValueError("Chat storage not provisioned")
        rows = raw_rows()
        if identity in rows:
            inspect(identity, rows[identity], rows, validate_history=False)
            return None
        rows[identity] = raw
        inspect(identity, raw, rows)
        def apply():
            return publish(identity, raw)
        return apply

    def restore():
        if not migrate:
            inventory()
            return
        # Explicit offline owner migration only, against staged databases.
        # Migrate selected legacy definitions plus installed package seeds.
        # Preflight all histories before any write, preserve old keys, and
        # stage own histories before admitting explicit shared bindings.
        candidates = dict(seeds)
        if legacy:
            for identity in state.list_entries("#CHAT"):
                present, raw = state.get_entry("#CHAT:" + identity)
                if not present:
                    raise ValueError("Invalid legacy chat inventory")
                candidates[identity] = raw
        existing = raw_rows()
        pending = {}
        histories = {}
        for identity, raw in candidates.items():
            marker = "$Q:bot_migrated:" + identity
            done, value = state.get_entry(marker)
            if done:
                if value is not True:
                    raise ValueError("Invalid BOT migration marker")
                continue
            normalized = normalize(identity, raw)
            # Validate the original and the converted declaration through
            # normal admission below; retain the exact source turn data.
            target = "#BOT:" + identity + ":chat"
            old_target = "$Q:" + identity + ":ch"
            found, history = state.get_entry(old_target)
            if found:
                from system.cm.q.chat import Chat
                Chat.history(history)
                present, current = state.get_entry(target)
                if present and current != history:
                    raise ValueError("BOT history migration collision")
                if not present:
                    histories[target] = history
            if identity in existing:
                if existing[identity] != normalized:
                    raise ValueError("BOT definition migration collision")
            pending[identity] = normalized
        # Resolve all definitions first, allowing legacy explicit shared
        # targets from the same batch. Ordinary errors roll back new keys.
        rows = dict(existing, **pending)
        if len(rows) > 256 or len({key.casefold() for key in rows}) != len(rows):
            raise ValueError("BOT inventory collision")
        created, undos = [], []
        try:
            for target, history in histories.items():
                state.set(target, history)
                created.append(target)
            for identity, raw in pending.items():
                inspect(identity, raw, rows)
            for identity, raw in pending.items():
                undos.append(publish(identity, raw, admitted=rows))
            for identity in pending:
                marker = "$Q:bot_migrated:" + identity
                state.set(marker, True)
                created.append(marker)
        except Exception:
            for undo in reversed(undos):
                undo()
            for target in reversed(created):
                state.delete(target)
            raise
        inventory()
        return

    return inventory, resolve, publish, restore, prepare_install


class BotCommandScope:
    """Trusted CP composition of existing BASIC commands, never model CSi ingress.

    A selected job can receive this private capability. The original registry,
    dispatcher and STATE owners remain authoritative. No general tool, event,
    runner, nested execution or atomic-tree capability is selected here.
    """
    _HEADS = frozenset(("get", "set", "cp", "state.copy", "delete"))

    def __init__(self, state, errors, *, remove_chat=None):
        from contextvars import ContextVar
        self._state, self._errors = state, errors
        self._remove_chat = remove_chat
        self._actor = ContextVar("aigmos_bot_actor", default=None)

    def capture(self, identity, execute):
        from system.cm.q.chat import bot_identity
        from system.hc.cs.parser import parse_line
        if not bot_identity(identity) or self._actor.get() is not None:
            raise ValueError("Invalid selected BOT actor")
        root = "#BOT:" + identity
        present, definition = self._state.get_entry(root)
        if (not present or type(definition) is not dict or definition.get("root") != root
                or self._state.resource_identity(root, "storage") != ("#BOT", identity)):
            raise ValueError("Unselected BOT actor")

        def admitted(line):
            if self._actor.get() is not None:
                raise ValueError("Nested BOT execution is not selected")
            name, _ = parse_line(line)
            if name not in self._HEADS:
                raise ValueError("Unselected BOT command")
            if self._state.get_entry(root) != (True, definition):
                raise ValueError("BOT admission changed")
            token = self._actor.set(identity)
            try:
                return execute(line)
            finally:
                self._actor.reset(token)
        return admitted

    def _address(self, address):
        if self._actor.get() is not None:
            if address == "#":
                return "#BOT:SM"
            if address.startswith("#:"):
                return "#BOT:SM" + address[1:]
        return address

    def _destination(self, address):
        actor = self._actor.get()
        address = self._address(address)
        if actor is not None:
            mount, key = self._state.resource_identity(address, "storage")
            parts = key.split(":")
            own_data = (len(parts) > 1 and parts[0] == actor and parts[1] not in ("chat", "system"))
            shared = parts[0] == "SM"
            if (mount != "#BOT" or address != "#BOT:" + key
                    or not (own_data or shared)):
                self._errors.fail("BOT_SCOPE", "BOT write destination rejected", "Q")
        return address

    def _prompt_mount(self, address):
        try:
            local_prompt_mount(self._state, address)
        except ValueError:
            self._errors.fail("PROMPT_MOUNT", "System prompt library not provisioned; use --setup-editors with runtime stopped", "Q")
        return address

    def get_entry(self, address):
        return self._state.get_entry(self._prompt_mount(self._address(address)))

    def set(self, address, value):
        self._state.set(self._prompt_mount(self._destination(address)), value)

    def delete(self, address):
        address = self._prompt_mount(self._destination(address))
        parts = address.split(":")
        if len(parts) >= 3 and parts[0] == "#BOT" and parts[1] != "SM" and parts[2] == "system":
            self._errors.fail("BOT_SCOPE", "Select an empty system prompt instead", "Q")
        if address == "#BOT":
            self._errors.fail("BOT_SCOPE", "Select an exact BOT definition", "Q")
        if len(parts) == 2 and parts[0] == "#BOT" and parts[1] != "SM" and self._remove_chat is not None:
            self._remove_chat(parts[1])
            return
        self._state.delete(address)

    def replace_tree(self, address, entries):
        if address == "#BOT" or address.startswith("#BOT:"):
            self._errors.fail("BOT_SCOPE", "BOT tree replacement is not selected", "Q")
        return self._state.replace_tree(address, entries)

    def publish(self, address, value):
        """Guard selected BOT payload before any authority-bearing owner writer."""
        if self._actor.get() is None:
            return False
        self.set(address, value)
        return True

    def __getattr__(self, name):
        # Human BASIC composition retains the existing selected state facade.
        # BOT gets only the explicit operations above, never tree/input writes.
        if self._actor.get() is not None:
            raise AttributeError("Unselected BOT state operation")
        return getattr(self._state, name)


def local_tool_rows(state, identity, grants):
    """First local #T subset: exact approved read-only get, cat and ls descriptors.

    Scope is resolved against the actual SQLite mount. No model-selected
    resource, arbitrary CS, project alias, MCP or write authority.
    """
    from system.lib.tools import Tools
    rows = {}
    for ref in grants:
        if not ref.startswith("#T:"):
            raise ValueError("Unselected BOT tool")
        present, row = state.get_entry(ref)
        if not present:
            raise ValueError("Missing selected BOT tool")
        row = Tools({ref: row}).resolve(ref)
        handler = row["handler"]
        args = handler["arguments"]
        if (row["status"] != "active" or handler["ref"] not in ("get", "cat", "ls")
                or len(args) != 1 or set(args[0]) != {"literal"}
                or row["input_schema"].get("properties") != {}):
            raise ValueError("Unselected local BOT tool handler")
        target = args[0]["literal"]
        mount, key = state.resource_identity(target, "storage")
        if (mount != "#BOT" or target != "#BOT:" + key
                or not (target == "#BOT:SM" or target.startswith("#BOT:SM:")
                        or (target.startswith("#BOT:" + identity + ":")
                            and key.split(":")[1] not in ("chat", "system")))
                or row["scope_contract"]["resources"] != [target]):
            raise ValueError("Unselected local BOT tool resource")
        rows[ref] = row
    return rows


def attach_local_q(q, registry, execute, restricted, components, errors, jobs):
    from system.cm.q.local import LocalQContext
    from system.cm.q.profiles import Profiles, local_owner
    specs, defaults = local_owner(components["q"])
    if specs != q.local_provider_specs:
        raise ValueError("Q provider selection changed during BOOT")
    aliases = Profiles(defaults, q.locality).aliases()
    commands = {"q", "q.send", "qc"}
    commands.update("q." + alias for alias in aliases)
    commands.update("qc." + alias for alias in q.ordered_qc_aliases)
    context = LocalQContext(execute, restricted, commands, (), (), (), providers=q.locality)

    def start(job, capabilities=None):
        """One local execution admission. QC takes explicit scopes, never a BOT target."""
        phase = "execution admission"
        try:
            from system.cm.q.worker import capability_reference
            from system.cm.q.tool_task import ToolTask
            from system.lib.tools import Tools
            from system.library.tool_dispatch import ToolDispatch
            from system.library.commands.mcp.discover import Session
            from system.library.commands.mcp.save import instance
            from system.lib.structured import encode, check_schema

            ordered = capabilities is not None
            identity = (job.routine_streams.get("owner") if ordered and job.routine_streams is not None
                        else job.chat_id)
            binding = row = roles = None
            profile = dict(job.profile) if ordered else None
            inputs, resources = set(), set()
            grants = []
            read = q.local_system_entry
            selector_entry, prompt_entries = None, {}
            root_definition = None
            system = ""
            phase = "chat identity, model and role"
            if identity is not None:
                binding, row, selected_profile, roles = q.local_chat_resolve(identity)
                if not ordered:
                    if row["alias"] != job.alias or binding.target != job.history_owner:
                        raise ValueError("Queue alias or history owner changed")
                    profile = dict(selected_profile)
                grants = roles.resolve(binding.role, binding.digest).get("tool_grants", [])
                inputs = {row["input"], binding.target, *binding.system_prompts}
                resources = {("read", binding.target), ("write", binding.target), ("read", binding.role)}

            def execution_definition():
                present, raw = q.local_bot_definition(identity)
                if not present or type(raw) is not dict:
                    raise ValueError("Invalid BOT definition")
                return encode({key: value for key, value in raw.items() if key != "stream_view"})

            if binding is not None:
                root_definition = execution_definition()
                # Persisted legacy selections are not execution grants. Require
                # explicit reconciliation rather than silently widening them.
                if row.get("tools") or row.get("mcp"):
                    errors.fail("Q_CONFIG", "Migrate explicit BOT capability lists to symbolic prompt/routine scopes", "Q")

            phase = "selected system prompts"
            if not ordered:
                capabilities = []
                selector_entry = read(binding.prompt_selection)
                selector = binding.prompt_reference(selector_entry[1]) if selector_entry[0] else ""
                token = re.compile(r"(?<![A-Za-z0-9_#$:])[$#][A-Za-z0-9_-]+(?::[A-Za-z0-9_.-]+)+(?![A-Za-z0-9_:-])")

                def selected_prompt(ref, stack=()):
                    if ref not in binding.system_prompts:
                        binding.prompt_reference(ref)
                    if ref in stack or len(stack) >= 16 or len(prompt_entries) >= 64:
                        raise ValueError("Recursive or oversized system prompt")
                    present, value = read(ref)
                    if not present or type(value) is not str or len(value.encode("utf-8")) > 32768:
                        raise ValueError("Invalid system prompt text")
                    prompt_entries[ref] = (present, value)
                    def expand(match):
                        symbol = match.group(0)
                        if capability_reference(symbol):
                            capabilities.append(symbol)
                            return ""
                        try:
                            nested = binding.prompt_reference(symbol)
                        except ValueError:
                            nested = ""
                        if nested or symbol in binding.system_prompts:
                            return selected_prompt(symbol, stack + (ref,))
                        if (symbol == "#BOT:SM" or symbol.startswith("#BOT:SM:")
                                or (symbol.startswith(binding.root + ":")
                                    and symbol.split(":")[2] not in ("chat", "system"))):
                            found, data = read(symbol)
                            # Interpolated data is never recursively scanned for grants.
                            return encode(data) if found else ""
                        return symbol
                    expanded = token.sub(expand, value)
                    if len(expanded.encode("utf-8")) > 32768:
                        raise ValueError("Expanded system prompt exceeds bound")
                    return expanded

                system = "\n\n".join(selected_prompt(ref) for ref in
                                     dict.fromkeys((*binding.system_prompts, *((selector,) if selector else ()))))
                if len(system.encode("utf-8")) > 32768:
                    raise ValueError("Expanded system prompt exceeds bound")

            phase = "capability scope resolution"
            scopes = tuple(dict.fromkeys(capabilities))
            def expand_scopes():
                native, connections = [], []
                if len(scopes) > 32:
                    raise ValueError("Too many capability scopes")
                for scope_ref in scopes:
                    if not re.fullmatch(r"#(?:T|MCP):[A-Za-z0-9_-]+(?::[A-Za-z0-9_-]+)*", scope_ref):
                        raise ValueError("Invalid capability scope")
                    mcp = scope_ref.startswith("#MCP:")
                    if mcp and scope_ref.count(":") > 2:
                        raise ValueError("Invalid MCP scope")
                    # LIB navigation exposes dotted JSON members (arrays) as
                    # symbols too. They are projections, not capability
                    # definitions, for both native tools and MCP connections.
                    refs = [ref for ref in q.local_symbol_refs(scope_ref)
                            if (ref == scope_ref or ref.startswith(scope_ref + ":"))
                            and "." not in ref]
                    if not refs and scope_ref.count(":") > 1:
                        raise ValueError("Missing selected capability")
                    for ref in refs:
                        if mcp:
                            present, definition = read(ref)
                            if not present:
                                raise ValueError("Missing selected MCP definition")
                            instance(ref, definition)
                            if definition["tools"]:
                                connections.append(ref)
                        else:
                            native.append(ref)
                native, connections = tuple(dict.fromkeys(native)), tuple(dict.fromkeys(connections))
                if len(native) + len(connections) > 32 or not set(native).issubset(grants):
                    raise ValueError("Unadmitted native tools or scope exceeds bound")
                return native, connections

            native, connections = expand_scopes()
            refs = native + connections
            phase = "native tool descriptor admission"
            rows = q.local_tool_rows(identity, native)
            tool_binding = tool_dispatch = tool_read = None
            model = q.resource("model", profile)
            phase = "MCP definition and discovery"
            mcp_defs, sessions = {}, {}
            operation_deadline = time.monotonic() + profile["timeout_seconds"]
            for ref in connections:
                present, definition = read(ref)
                if not present:
                    raise ValueError("Missing selected MCP connection")
                port = instance(ref, definition)
                if not definition["tools"]:
                    raise ValueError("Selected MCP connection has no admitted tools")
                mcp_defs[ref] = definition
                session = Session(port, operation_deadline)
                job.context.add_cleanup(session.close)
                try:
                    session.initialize()
                except (OSError, ValueError):
                    errors.fail("MCP_DISCOVERY", "MCP initialization rejected: " + ref, "MCP")
                try:
                    offered = {item["name"]: item for item in session.tools()}
                except (OSError, ValueError):
                    errors.fail("MCP_DISCOVERY", "MCP tools/list rejected: " + ref, "MCP")
                if not set(definition["tools"]).issubset(offered):
                    errors.fail("MCP_DISCOVERY", "Selected MCP tool missing: " + ref, "MCP")
                selected = [offered[name] for name in definition["tools"]]
                for item in selected:
                    def provider_schema(schema):
                        if type(schema) is not dict:
                            raise ValueError("Invalid MCP input schema")
                        result = {key: value for key, value in schema.items()
                                  if key not in ("title", "description", "default", "examples", "$schema", "$comment")}
                        if "properties" in result:
                            result["properties"] = {key: provider_schema(value)
                                                    for key, value in result["properties"].items()}
                        if "items" in result:
                            result["items"] = provider_schema(result["items"])
                        return result
                    try:
                        item["inputSchema"] = provider_schema(item["inputSchema"])
                        check_schema(item["inputSchema"])
                        if type(item.get("description", "")) is not str:
                            raise ValueError("Invalid MCP description")
                    except (ValueError, KeyError, TypeError):
                        errors.fail("MCP_DISCOVERY", "Unsupported selected MCP tool schema: " + ref + ":" + item["name"], "MCP")
                sessions[ref] = (session, selected)
            phase = "tool dispatch binding"
            if refs:
                def current_rows():
                    if binding is not None and (execution_definition() != root_definition
                            or q.local_chat_resolve(identity)[0].digest != binding.digest):
                        raise ValueError("BOT definition or role changed")
                    if not ordered and (read(binding.prompt_selection) != selector_entry
                            or any(read(ref) != entry for ref, entry in prompt_entries.items())):
                        raise ValueError("System prompt selection changed")
                    if expand_scopes() != (native, connections):
                        raise ValueError("Selected capability scope changed")
                    current = q.local_tool_rows(identity, native)
                    if encode(current) != encode(rows) or any(
                            read(ref) != (True, definition) for ref, definition in mcp_defs.items()):
                        raise ValueError("Tool definition changed")
                    return current
                targets = {v["scope_contract"]["resources"][0] for v in rows.values()}
                lines = {v["handler"]["ref"] + " " + v["handler"]["arguments"][0]["literal"]
                         for v in rows.values()}
                resources.update(("execute", ref) for ref in refs)
                resources.update(("read", target) for target in targets)
                class LiveTools:
                    def resolve(self, ref):
                        return current_rows()[ref]
                    def expand(self, selection):
                        return Tools(rows).expand(selection)
                    def bind_arguments(self, ref, arguments):
                        self.resolve(ref)
                        return Tools(rows).bind_arguments(ref, arguments)
                tool_binding = ToolTask(binding.role if binding else None, binding.digest if binding else None,
                                        refs, system_selected=True)
                audit = []
                tool_dispatch = ToolDispatch(LiveTools(), registry, rows, audit.append,
                                             lambda ref, value: value, errors,
                                             mcp=sessions, live=current_rows)
                def tool_read(line):
                    current_rows()
                    return line in lines
            phase = "local job authority binding"
            detached = LocalQContext(execute, restricted, commands, resources, inputs,
                                     (binding.target,) if binding else (), (), providers=q.locality)
            scope = getattr(q, "local_bot_scope", None)
            bot_execute = (scope.capture(row["identity"], execute)
                           if not ordered and scope is not None and binding.root == "#BOT:" + row["identity"] else None)
            job.context.bind_chat(detached, model, bot_execute=bot_execute,
                                  tool_binding=tool_binding, tool_dispatch=tool_dispatch, tool_read=tool_read,
                                  ordered=ordered)
            if ordered:
                role = {"system": ""}
                if tool_binding is not None and binding is not None:
                    role.update(digest=binding.digest, tool_grants=grants)
                return role
            return binding, profile, roles, system
        except (ValueError, KeyError, TypeError, OSError) as exc:
            # Report a fixed phase, not arbitrary descriptor/provider text.
            errors.fail("Q_CONFIG", "Chat admission rejected: " + phase + " (" + type(exc).__name__ + ")", "Q")

    if q.local_system_bot:
        def prepare_clear(identity, target):
            # This composition is explicitly AC-free single-operator ingress.
            # Resolve again before fencing; use the existing human CS writer.
            try:
                binding, _, _, _ = q.local_chat_resolve(identity)
                if binding.target != target or not target.startswith("#BOT:"):
                    raise ValueError("Unselected history owner")
            except (ValueError, KeyError, TypeError):
                errors.fail("Q_CONFIG", "Invalid selected history owner", "Q")
            return lambda: execute("set " + target + " {}")
        q.chat_clear_prepare = prepare_clear
    q.chat_start = start
    q.ordered_start = start
    q.chat_inventory = q.local_chat_inventory
    q.local_chat_jobs = jobs
    q(registry, context, dict(components, q=defaults), errors)
    return q


def local_site_sharing(sharing):
    """Provide an explicitly selected, private-peer-only HTTP test listener."""
    from system.lib.expose_ports import local_ipv4
    networks = tuple(ipaddress.ip_network(net) for net in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))
    selected = dict(sharing or {})
    if "lan" not in selected:
        hosts = ["127.0.0.1"] + [value for value in local_ipv4()
                                 if any(ipaddress.ip_address(value) in net for net in networks)]
        selected["lan"] = {"bind_ip": "0.0.0.0", "scheme": "http", "hosts": hosts}
    return selected


def selected_site(restricted, target):
    """Select the actual published SITE and panel declarations; no actions."""
    from system.view.engine import resolve_template, parse_layout
    from system.library.commands.site.support import symbol
    inventory = restricted("site.tree " + target).require_success().value["templates"]
    templates = {path: restricted("get " + target + symbol(path)[len("#SITE"):]).require_success().value
                 for path in inventory}
    site = restricted("site.tree published " + target).require_success().value
    specs = {}
    for page in site["layouts"]:
        candidates = [path for path in inventory
            if "/" + (path[:-len("index.tmpl")].rstrip("/") if path.endswith("/index.tmpl") or path == "index.tmpl"
                       else path[:-5]) == page]
        if len(candidates) != 1:
            raise ValueError("Invalid selected SITE page")
        _, specs[page], _ = parse_layout(resolve_template(templates, candidates[0]))
    return site, specs


def make_site_projection(source, port, errors, execute, restricted, target, chats, jobs, sharing=None, models=None,
                         model_profile=None, model_select=None, provider_specs=None, definitions_enabled=False,
                         queue_profiles=None, tool_commands=None, *, package_root=None):
    from system.library.expose.site_projection import SiteProjection
    from system.library.expose.webengine import public_assets

    def assets(site, projectors, *, diagnostics=False):
        # Trusted installed site package only, never a request-selected file.
        override = None
        module = target[len("#SITE:"):]
        if package_root is not None:
            base = Path(package_root) / "library/metamodules"
            path = base / module / "style/style.css"
            if os.path.lexists(path):
                records = restricted("get $system.install:modules").require_success().value
                if module not in records or records[module].get("site") != module:
                    raise ValueError("Unselected package style")
                if any(part.is_symlink() for part in (base.parent, base, base / module, path.parent, path)):
                    raise ValueError("Linked package style")
                fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
                with os.fdopen(fd, "rb") as stream:
                    info = os.fstat(stream.fileno())
                    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 65536:
                        raise ValueError("Unsafe package style")
                    css = stream.read(65537)
                override = (module, css)
        return public_assets(source, site=site, projectors=projectors, package_style=override, diagnostics=diagnostics)
    return SiteProjection(port, errors, execute, restricted, lambda: selected_site(restricted, target),
                          assets,
                          chats, jobs, local_site_sharing(sharing), models,
                           model_profile, model_select, provider_specs, definitions_enabled, queue_profiles, tool_commands,
                          site_identity=target[len("#SITE:"):])


def build(root, interactive=False, view_info=None, test_enabled=True, *, q_provider=None, test_progress=None):
    """Bind the existing runtime to an explicitly validated local selection."""
    root = Path(root).resolve()
    # Ordinary source closure gate before opening any selected adapter.
    # This is not a signature check or full installation/artifact validator.
    roots = (CS_VIEW_ROOTS if interactive else LOCAL_CP_ROOTS) + STATIC_CP_ROOTS + WEBENGINE_CP_ROOTS + WEB_AUTHORING_CP_ROOTS + REST_CP_ROOTS + LIB_CP_ROOTS + INSTALL_CP_ROOTS + SITE_CP_ROOTS + EDITOR_CP_ROOTS
    # The explicit owner catalog selects local interactive packages; malformed
    # owners still fail in the ordinary BOOT configuration loader.
    chat_modules = selected_chat_modules(root)
    q_selected = os.path.lexists(root / "config/q.json") or bool(chat_modules)
    if q_selected:
        from system.lib.build.local_profile import Q_CP_ROOTS
        roots += Q_CP_ROOTS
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
    install_enabled = False
    initial_script = []
    tool_commands = None
    q, chats = local_chat_selection(root, (), q_provider) if q_selected else (None, {})
    jobs = {}
    chat_restore = None
    definition_lookup = None
    expression_store = None
    expression_effect = None
    rest_event_selection = None
    from system.library.commands.install import (bind as bind_install, installed_definitions,
                                                 installed_views, installed_rest_events,
                                                 InstallDefinitionError, publish_routine, guard_routine_delete)

    def dependencies(config, components):
        bindings = config["state"]["bindings"]
        if "#CHAT" in bindings or (chat_modules and "#BOT" not in bindings):
            return False
        return _local_dependencies(root, config, {"exposes": components["exposes"]})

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
        if chat_restore is not None:
            chat_restore()
        return (installed_definitions(state, expression_store=expression_store,
                                      expression_effect=expression_effect)
                if install_enabled else ({}, {}, {}))

    def scripts(path):
        original = _boot_script(path)
        return "\n".join(initial_script + ([original] if original is not None else [])) or None

    def commands(registry, state, ter, expose, config, components,
                 errors, execute, authorize):
        nonlocal setup_enabled, install_enabled, tool_commands, chat_restore, definition_lookup
        nonlocal expression_store, expression_effect, rest_event_selection
        from system.library.commands.help import register as register_help
        editors_enabled = set(library_bindings()).issubset(config["state"]["bindings"])
        writers = {}
        if editors_enabled:
            from system.library.commands.tool.save import save as save_tool, handler_inventory
            tool_commands = lambda: handler_inventory(registry)
            from system.library.commands.mcp.save import save as save_mcp
            writers = {
                "#T": lambda ref, value, context: save_tool(errors, state, registry, ref, value, context),
                "#MCP": lambda ref, value, context: save_mcp(errors, state, ref, value, context),
            }
        if q is None and ({"#CHAT", "#BOT", *role_library_bindings()} & set(config["state"]["bindings"])):
            raise ValueError("Q-owned mount without selected Q")
        if q is not None:
            from system.cm.q.profiles import local_owner
            _, defaults = local_owner(components["q"])
            selected = "#BOT" in config["state"]["bindings"]
            mount = "#BOT"
            if "#CHAT" in config["state"]["bindings"] or (chat_modules and not selected):
                raise ValueError("Stop runtime and run --migrate-chat-storage")
            q.local_chat_inventory, q.local_chat_resolve, publish, chat_restore, prepare_chat = local_chat_store(
                q, state, selected, {}, defaults, set(role_library_bindings()).issubset(config["state"]["bindings"]))
            def save_chat(ref, value, context):
                from system.hc.cs.outcome import success
                try:
                    if not selected or not ref.startswith(mount + ":"):
                        raise ValueError("Unselected chat mount")
                    identity = ref[len(mount) + 1:]
                    if ":" in identity and identity.split(":")[0] != "SM" and identity.split(":")[1] == "system":
                        from system.cm.q.chat import system_prompt_reference
                        owner, leaf = identity.split(":", 1)
                        if leaf != "system" or not state.get_entry("#BOT:" + owner)[0]:
                            raise ValueError("Unselected BOT system selector")
                        declaration = state.get_entry("#BOT:" + owner)[1]
                        chosen = system_prompt_reference(value, declaration.get("prompt_collection"))
                        if chosen:
                            present, prompt = q.local_system_entry(chosen)
                            if not present or type(prompt) is not str or len(prompt.encode("utf-8")) > 32768:
                                raise ValueError("Invalid selected prompt")
                        state.set(ref, chosen)
                    elif identity == "SM" or ":" in identity:
                        # Existing human STATE publication; model-origin CS
                        # remains unadmitted. Root declarations use owner validation.
                        state.set(ref, value)
                    else:
                        if type(value) is dict and {"tools", "mcp"}.intersection(value):
                            raise ValueError("Use symbolic prompt/routine scopes, not BOT capability lists")
                        publish(identity, value)
                except (ValueError, KeyError, TypeError):
                    errors.fail("Q_CONFIG", "Invalid chat definition", "Q", cs=context)
                return success()
            if selected:
                writers[mount] = save_chat
            if set(role_library_bindings()).issubset(config["state"]["bindings"]):
                def save_role(ref, value, context):
                    from system.cm.q.roles import Roles
                    from system.hc.cs.outcome import success
                    try:
                        if not ref.startswith("#ROLE:") or ref[6:].split(":")[0].casefold() == "system":
                            raise ValueError("Read-only role")
                        Roles({ref: value})
                    except (ValueError, KeyError, TypeError):
                        errors.fail("Q_CONFIG", "Invalid role definition", "Q", cs=context)
                    state.set(ref, value)
                    return success()
                writers["#ROLE"] = save_role
        def remove_chat(identity):
            """Remove exactly one human-selected declaration, never its payload."""
            from system.cm.q.chat import bot_identity
            root_ref = "#BOT:" + identity
            def reject(message):
                errors.fail("Q_CONFIG", message, "Q")
            if not bot_identity(identity):
                reject("Invalid BOT deletion target")
            if state.resource_identity(root_ref, "storage") != ("#BOT", identity):
                reject("Unselected BOT storage: " + root_ref)
            present, raw = state.get_entry(root_ref)
            if not present:
                reject("BOT declaration does not exist: " + root_ref)
            if type(raw) is not dict or raw.get("root") != root_ref:
                reject("Invalid BOT declaration: " + root_ref)
            # The owner thread serializes CS and queue admission. A composed QC
            # job may reference any selected BOT, so do not mutate during work.
            if q._parent_active() is not None or any(
                    waiting or active is not None for _, waiting, active in q.queue.inventory()):
                reject("Finish or cancel active Q/QC work before deleting a BOT")
            for other in state.list_entries("#BOT"):
                if other == identity or other == "SM":
                    continue
                found, definition = state.get_entry("#BOT:" + other)
                if found and type(definition) is dict and definition.get("history") == root_ref + ":chat":
                    reject("BOT history is shared by #BOT:" + other)
            # Configured SITE defaults and explicit published instance bindings
            # remain valid whether the associated listener is started or stopped.
            from system.library.commands.site.support import selected as site_templates
            from system.view.engine import resolve_template, parse_layout
            for entry in components["exposes"].get("instances", {}).values():
                if entry.get("interactive") is not True:
                    continue
                site = entry["site"]
                if site == "#SITE:" + identity:
                    reject("BOT is the configured SITE instance: " + site)
                templates = site_templates(state, site)
                # Resolve every published page using the existing template
                # resolver, including instance attributes from included parts.
                for path in templates:
                    resolved = resolve_template(templates, path)
                    _, panels, layout = parse_layout(resolved)
                    if "id" in layout["attrs"] and any(attrs.get("instance") == identity for _, _, attrs in panels):
                        reject("BOT is selected by SITE: " + site)
            state.delete(root_ref)
            if q.local_chat_jobs is not None:
                q.local_chat_jobs.pop(identity, None)

        # Only the selected local Q/#BOT composition gets the private BOT
        # capability. Human ingress and other command owners retain state.
        scope = BotCommandScope(state, errors, remove_chat=remove_chat) if q is not None and "#BOT" in config["state"]["bindings"] else None
        if q is not None:
            q.local_bot_scope = scope
            if ter is not None:
                def parent_run(row, prompt, streams):
                    ref = row["routine"]
                    try:
                        routine = local_parent_routine(state, row)
                    except (ValueError, KeyError, TypeError):
                        errors.fail("Q_CONFIG", "Selected chat routine missing or final Q input differs", "Q")
                    return ter.run_once(ref, lambda address: (True, routine) if address == ref else state.get_entry(address),
                                        invocation=(row["identity"], row["history"], prompt, streams))
                q.local_parent_run = parent_run
                q.local_routine_context = ter.routine_context
        expressions = None
        if "exp" in config:
            from system.lib.expressions import Expressions
            path = config["exp"]["path"]
            library_directory(root, path)
            # One selected LIB source for both installed admission and EXP.
            # Only INSTALL receives the trusted RW factory, never REST or CS.
            def open_expression_store(mode):
                return lib(str(library_directory(root, path)), mode, "text")
            expression_store = open_expression_store
            expression_effect = registry.effect
            def lookup(key):
                adapter = expression_store("R")
                try:
                    present, value = adapter.get_entry(key)
                    return value if present else None
                finally:
                    adapter.close()
            definition_lookup = lookup
            expressions = Expressions(config["exp"], {"lib": lambda path: definition_lookup},
                                      execute, authorize, lambda address: address, errors)
        def selected_parents(ref):
            if scope is not None:
                for identity in state.list_entries("#BOT"):
                    if identity == "SM":
                        continue
                    present, row = state.get_entry("#BOT:" + identity)
                    if present and type(row) is dict and row.get("routine") == ref:
                        yield row

        def validate_parent(ref, value):
            for row in selected_parents(ref):
                try:
                    local_parent_commands(row, value)
                except (ValueError, KeyError, TypeError):
                    errors.fail("Q_CONFIG", "Selected chat routine must end with its selected Q input", "Q")

        def before_delete(ref, context):
            if not ref.startswith("&"):
                return
            # A scoped BOT cannot obtain a routine deletion grant or inventory
            # through the ordinary human owner callback.
            if scope is not None:
                scope._destination(ref)
            if "&" not in config["state"]["bindings"]:
                return
            if any(True for _ in selected_parents(ref)):
                errors.fail("Q_CONFIG", "Routine is selected by a BOT: " + ref, "Q", cs=context)
            guard_routine_delete(errors, state, ref, context)

        if "&" in config["state"]["bindings"]:
            writers["&"] = lambda ref, value, context: publish_routine(
                errors, state, ter, ref, value, context, validate_parent=validate_parent)
        names = register(registry, errors, scope if scope is not None else state, ter, expose, expressions, writers=writers,
                         scoped_publish=scope.publish if scope is not None else None,
                         before_delete=before_delete)
        register_expose(registry, errors, expose, execute)
        register_help(registry, errors)
        if test_enabled:
            from tests.system.native_catalog import register_native
            register_native(registry, errors, progress=test_progress)
        if view_info is not None:
            view_info["name"] = config.get("instance_name", "AIGMos")
        setup_enabled = "#SETUPS" in config["state"]["bindings"]
        install_enabled = set(base_library_bindings()).issubset(config["state"]["bindings"])
        if install_enabled:
            rest_event_selection = lambda modules: installed_rest_events(state, modules)
            from system.view.engine import resolve_template
            def prepare_package_chat(module):
                seed = local_chat_seed(root, module)
                if seed is None:
                    return None
                if q is None:
                    raise ValueError("Select Q before installing a chat package")
                return prepare_chat(module, seed)
            registry.register_source("/system/library/commands/install.py",
                                     bind_install(errors, state, ter, root, resolve_template, "#SITE" in config["state"]["bindings"],
                                                  prepare_chat=prepare_package_chat,
                                                  expression_store=expression_store,
                                                  expression_effect=expression_effect,
                                                  native_library=lib), effect="control")
        if editors_enabled:
            from system.library.commands.tool.save import bind as bind_tool_save
            from system.library.commands.mcp.save import bind as bind_mcp_save
            from system.library.commands.mcp.discover import bind as bind_mcp_discover
            registry.register_source("/system/library/commands/tool/save.py",
                                     bind_tool_save(errors, state, registry), effect="write")
            registry.register_source("/system/library/commands/mcp/save.py",
                                     bind_mcp_save(errors, state), effect="write")
            registry.register_source("/system/library/commands/mcp/discover.py",
                                     bind_mcp_discover(errors, state), effect="control")
        if setup_enabled or "#SITE" in config["state"]["bindings"]:
            registry.register_source("/system/library/commands/import/code.py",
                                     import_code.bind(errors, scope if scope is not None else state, root,
                                         {bundled: (SOURCE_ROOT, "library/setups")}),
                                     effect="write")
        if "#SITE" in config["state"]["bindings"]:
            from system.view.engine import (declared_site, project_site_layout,
                                            resolve_template, project_published_site)
            from system.library.commands.site.register import register as register_site
            from system.view.layout_edit import LayoutDraft
            views = SOURCE_ROOT / "system/library/views"
            original_layout = (views / "layout_editor/view.tmpl").read_text(encoding="utf-8")

            def selected_layout():
                if install_enabled:
                    present, records = state.get_entry("$system.install:modules")
                    if present:
                        if type(records) is not dict:
                            raise ValueError("Invalid installed module records")
                        if "layout_editor" in records:
                            return resolve_template(installed_views(records, "layout_editor"),
                                                    "layout_editor/view.tmpl")
                return original_layout

            register_site(registry, errors, state, declared_site, project_site_layout,
                          LayoutDraft, resolve_template,
                          (views / "studio/index.tmpl").read_text(encoding="utf-8"),
                          selected_layout,
                          published=project_published_site)
        return names

    def validate_exposes(value):
        expose_options(value)
        return True

    def expose_setup(config, components, errors, execute, restricted):
        selected = expose_options(components["exposes"], config.get("ip", "127.0.0.1"))
        def published_site(target):
            # Expose.start runs in the owning CS/scheduler thread. The HTTP
            # worker receives only detached public geometry, never STATE or CS.
            result = restricted("site.tree published" + (" " + target if type(target) is str else ""))
            if result.is_failure() or not result.payload_present:
                raise ValueError("Published SITE unavailable")
            return result.value

        def rest_binding(row, port):
            from system.library.expose.rest import from_cs, route_suffix
            from system.library.expose.rest_http_cp import LocalRESTBinding
            if row["mode"] == "$":
                return LocalRESTBinding(from_cs("$", restricted, errors), port)
            bindings = None

            def mapping_factory():
                nonlocal bindings
                if "rest_modules" in row:
                    if rest_event_selection is None:
                        errors.fail("REST_CONFIG", "REST package installation capability not selected", "REST")
                    try:
                        bindings = rest_event_selection(row["rest_modules"])
                    except InstallDefinitionError as error:
                        errors.fail("REST_CONFIG", str(error), "REST")
                else:
                    bindings = row.get("post_events")
                return from_cs("#", restricted, errors, execute,
                               lambda address: definition_lookup(address[1:]) is not None,
                               post_events=bindings)

            def assets():
                from system.library.expose.webengine import public_assets, project_rest_panels
                target = row["site"]
                module = target[6:]
                records = restricted("get $system.install:modules").require_success().value
                if module not in records or records[module].get("site") != module:
                    errors.fail("REST_CONFIG", "Selected REST SITE is not installed", "REST")
                site, specs = selected_site(restricted, target)
                # The actual selected binding snapshot is the action authority.
                # A template cannot grant an event or select raw CS.
                def admitted_read(path):
                    suffix = route_suffix(path)
                    prefix = suffix.split(":", 1)[0]
                    owner = records.get(prefix, {})
                    return (prefix in row["rest_modules"]
                            and "?REST:" + suffix in owner.get("expressions", {})
                            and definition_lookup("REST:" + suffix) is not None)
                projectors = project_rest_panels(specs, admitted_read,
                                                lambda path: path in bindings)
                return public_assets(SOURCE_ROOT, site=site, projectors=projectors)

            return LocalRESTBinding(None, port, assets if "site" in row else None,
                                    mapping_factory=mapping_factory, mode="#")

        rows = components["exposes"].get("instances", {})
        result = {}
        for name, (kind, bind, port) in selected.items():
            if kind == "static":
                result[name] = StaticHTMLBinding(str(root), bind, port, errors)
            elif kind == "rest":
                result[name] = rest_binding(rows[name], port)
            elif rows[name].get("interactive") is True:
                from system.cm.q.profiles import chat_model_profile
                def inventory(provider_alias):
                    adapter = q.providers.get(provider_alias)
                    installed = getattr(adapter, "installed", None)
                    if not callable(installed):
                        raise ValueError("Unselected provider inventory")
                    return installed()

                def select_model(identity, value):
                    keys = {"model", "num_ctx", "max_tokens"}
                    if (type(value) is not dict or not keys.issubset(value)
                            or not set(value).issubset(keys | {"provider", "temperature", "top_p", "presence_penalty",
                                                               "stream", "think", "view_thinking"})
                            or type(value["model"]) is not str):
                        raise ValueError("Invalid chat model selection")
                    _, row, current, _ = q.local_chat_resolve(identity)
                    provider_alias = value["provider"] if "provider" in value else current["provider"]
                    if type(provider_alias) is not str or provider_alias not in q.providers:
                        raise ValueError("Unselected provider")
                    matches = [digest for model, digest in inventory(provider_alias) if model == value["model"]]
                    if len(matches) != 1:
                        raise ValueError("Select an exact installed model")
                    base = q.alias_profile(row["alias"])
                    selection = dict(value, provider=provider_alias, digest=matches[0])
                    checked = chat_model_profile(base, selection, q.locality)
                    if checked["view_thinking"] and not (checked["stream"] and checked["think"]):
                        raise ValueError("Thinking stream requires stream and think")
                    adapter = q.providers[checked["provider"]]
                    if not callable(getattr(adapter, "stream_chat" if checked["stream"] else "chat", None)):
                        raise ValueError("Selected provider does not support requested streaming mode")
                    selection = {key: checked[key] for key in selection}
                    return execute("set " + row["model_selection"] + " " +
                                   json.dumps(selection, ensure_ascii=True))

                result[name] = make_site_projection(SOURCE_ROOT, port, errors, execute, restricted,
                    rows[name]["site"], q.local_chat_inventory, jobs, expose_sharing(rows[name].get("sharing", {})),
                    inventory, lambda identity: q.local_chat_resolve(identity)[2], select_model, q.local_provider_specs,
                    set(library_bindings()).issubset(config["state"]["bindings"]),
                    lambda: {alias: q.alias_profile(alias) for alias in q.profiles.aliases()},
                    tool_commands, package_root=root).binding
            elif rows[name].get("authoring") is True:
                result[name] = make_definition_projection(root, SOURCE_ROOT, port, errors, execute, restricted, tool_commands,
                    chat_target="#BOT" if "#BOT" in config["state"]["bindings"] else None).binding
            else:
                target = rows[name].get("site")
                result[name] = WebEngineBinding(SOURCE_ROOT, bind, port, errors,
                    site_provider=(lambda target=target: published_site(target)) if target else None)
        return result

    # The optional CP installer restores explicit installed definitions only.
    # Library data and pending TER work are never replayed on startup.
    from system.library.adapters.lib import create_adapter as lib

    def open_library(directory, mode, value_type=None, suffix=".json"):
        return lib(str(library_directory(root, directory)), mode, value_type, suffix)

    owners = {"exposes": validate_exposes}
    if q is not None:
        from system.cm.q.profiles import local_owner
        validate_profiles = q.validator()

        def validate_q_owner(value):
            try:
                specs, defaults = local_owner(value)
                return specs == q.local_provider_specs and validate_profiles(defaults)
            except (ValueError, TypeError, KeyError):
                return False
        owners["q"] = validate_q_owner

    return Boot("CP", str(root), ("$SQLITE", "$MEM", "#SETUPS", "#SITE", "#BOT", "#REST", *library_bindings(), *role_library_bindings(), *system_prompt_bindings()), (), "$SQLITE",
                {"mem": (mem, ("storage", "navigation", "atomic_tree")),
                 "sqlite": (RootBoundSQLiteFactory(root).open, ("storage", "navigation", "atomic_tree")),
                 "lib": (open_library, ("storage", "navigation"))},
                None, restore, dependencies, contextual_command_setup=commands,
                script_reader=scripts, expose_setup=expose_setup,
                owners=owners,
                local_deferred_setup=(lambda registry, execute, restricted, components, errors:
                    attach_local_q(q, registry, execute, restricted, components, errors, jobs)) if q else None,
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


def chat_expose_catalog(expose, network_ip):
    """Prepare an explicit owner migration without changing existing endpoints."""
    endpoints = expose_options(expose, network_ip)
    order = list(expose.get("boot_order", sorted(endpoints)))
    if "instances" not in expose:
        instances = {name: {"type": kind, "bind_ip": bind, "port": port}
                     for name, (kind, bind, port) in endpoints.items()}
    else:
        instances = {name: dict(row) for name, row in expose["instances"].items()}
        # Static-only catalogs resolve their default bind differently from a
        # mixed catalog. Pin the existing effective endpoint before adding Q.
        if all(kind == "static" for kind, _, _ in endpoints.values()):
            for name, (_, bind, port) in endpoints.items():
                instances[name].setdefault("bind_ip", bind)
                instances[name].setdefault("port", port)
    return {"instances": instances, "boot_order": order}


def chat_expose_entry(module, existing, port=None):
    entry = {"type": "webengine", "site": "#SITE:" + module, "interactive": True,
             "bind_ip": "127.0.0.1"}
    if existing is not None:
        if {k: v for k, v in existing.items() if k not in ("sharing", "port")} != entry:
            raise ValueError("Existing Expose differs; use the owner config explicitly")
        entry = dict(existing)
    entry["port"] = port if port is not None else entry.get("port", WEBENGINE_PORT)
    return entry


def setup_local_editors(root):
    """Explicit offline enablement of the existing extended library mounts."""
    import tempfile
    paths = (root / "config/config.json", root / "config/exposes.json")
    if paths[0].parent.is_symlink() or any(path.is_symlink() for path in paths):
        raise ValueError("Linked owner configuration rejected")
    config, expose = (json.loads(path.read_text(encoding="utf-8")) for path in paths)
    if not _local_dependencies(root, config, {"exposes": expose}):
        raise ValueError("Invalid existing local owner configuration")
    if not set(base_library_bindings()).issubset(config["state"]["bindings"]):
        raise ValueError("Install the System Library through onboarding first")
    original = json.loads(json.dumps(config))
    provision_user_libraries(root)
    config["state"]["bindings"].update(library_bindings())
    config["state"]["bindings"].update(system_prompt_bindings())
    if not _local_dependencies(root, config, {"exposes": expose}):
        raise ValueError("Extended definition library unavailable")
    if config == original:
        return
    staged = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=paths[0].parent, delete=False) as out:
            staged = Path(out.name)
            json.dump(config, out, ensure_ascii=True, indent=2)
            out.write("\n")
            out.flush()
            os.fsync(out.fileno())
        if paths[0].is_symlink() or paths[1].is_symlink() or (
                json.loads(paths[0].read_text(encoding="utf-8")) != original
                or json.loads(paths[1].read_text(encoding="utf-8")) != expose):
            raise ValueError("Owner configuration changed; retry explicitly")
        os.replace(staged, paths[0])
        staged = None
    finally:
        if staged is not None:
            staged.unlink(missing_ok=True)


def migrate_local_chat_storage(root):
    """Explicit stopped-runtime owner operation; never reached by ordinary BOOT.

    Snapshot the source databases, run the existing admission/migration on
    staged STATE mounts, then publish the BOT database and config in order.
    Old databases and the original config remain as recovery evidence.
    """
    import shutil
    import sqlite3
    import tempfile
    from system.cm.q.profiles import local_owner
    from system.lib.contracts.errors import ErrorSystem
    from system.lib.adapter_registry import AdapterRegistry
    from system.lib.mount_registry import MountRegistry
    from system.hc.state.engine import State
    from system.library.adapters.lib import create_adapter as lib

    root = Path(root).resolve()
    config_path, expose_path = (root / "config" / name for name in ("config.json", "exposes.json"))
    if config_path.parent.is_symlink() or any(path.is_symlink() for path in (config_path, expose_path)):
        raise ValueError("Linked owner configuration rejected")
    config, expose = (json.loads(path.read_text(encoding="utf-8")) for path in (config_path, expose_path))
    original = json.loads(json.dumps(config))
    qdoc = local_q_document(root)
    if not _root_valid(config) or not _local_dependencies(root, config, {"exposes": expose}):
        raise ValueError("Invalid existing local owner configuration")
    bindings = config["state"]["bindings"]
    if "#BOT" in bindings and "#CHAT" not in bindings:
        selected_path = root / bindings["#BOT"]["config"]["path"]
        if selected_path.is_symlink():
            raise ValueError("Unsafe canonical database path")
        if selected_path.is_file():
            # A previous migration may already be committed. Do not recopy
            # stale source history over the canonical owner.
            return None
    provision_user_libraries(root)
    bindings.setdefault("#BOT", {"adapter": "sqlite", "config": {"path": "bot.sqlite"}})
    for mount, spec in {**role_library_bindings(), **system_prompt_bindings()}.items():
        bindings.setdefault(mount, spec)
    config["state"]["structured"] = True
    legacy = bindings.pop("#CHAT", None)
    if not _local_dependencies(root, config, {"exposes": expose}):
        raise ValueError("Invalid destination owner configuration")
    # Validate combined source/dest selection as well: no shared physical DB.
    combined = json.loads(json.dumps(config))
    if legacy is not None:
        combined["state"]["bindings"]["#CHAT"] = legacy
    if not _local_dependencies(root, combined, {"exposes": expose}):
        raise ValueError("Conflicting migration database selection")

    def database(spec):
        path = root / spec["config"]["path"]
        if path.is_symlink() or (path.exists() and
                (not path.is_file() or path.stat().st_nlink != 1)):
            raise ValueError("Unsafe migration database path")
        return path.resolve()

    basic, target = database(bindings["$SQLITE"]), database(bindings["#BOT"])
    source = database(legacy) if legacy is not None else None
    if not basic.is_file() or (source is not None and not source.is_file()):
        raise ValueError("Missing selected source database")
    if not target.parent.is_dir():
        raise ValueError("Missing destination database directory")
    # The operator must stop AIGMos first; there is no claimed cross-process
    # runtime lock. SQLite backup incorporates committed WAL data.
    archive = Path(tempfile.mkdtemp(prefix=".chat-migration-", dir=root))
    def backup(path, destination):
        src = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
        try:
            dst = sqlite3.connect(str(destination))
            try:
                src.backup(dst)
            finally:
                dst.close()
        finally:
            src.close()

    (archive / "config.json").write_text(json.dumps(original, indent=2) + "\n", encoding="utf-8")
    backup(basic, archive / "state.sqlite")
    if source is not None:
        backup(source, archive / "chat.sqlite")
    if target.exists():
        backup(target, archive / "bot.sqlite")
    stage = None
    staged_config = None
    try:
        # Stage on the destination filesystem. Preserve existing BOT payloads
        # and markers in the snapshots; only the BOT file will be published.
        fd, name = tempfile.mkstemp(prefix=".bot-migration-", dir=target.parent)
        os.close(fd)
        stage = Path(name)
        if (archive / "bot.sqlite").exists():
            shutil.copyfile(archive / "bot.sqlite", stage)
        scratch = archive / "staged-state.sqlite"
        shutil.copyfile(archive / "state.sqlite", scratch)
        mounts = {"$SQLITE": {"adapter": "sqlite", "config": {"path": str(scratch)}},
                  "#BOT": {"adapter": "sqlite", "config": {"path": str(stage)}}}
        if source is not None:
            legacy_copy = archive / "staged-chat.sqlite"
            shutil.copyfile(archive / "chat.sqlite", legacy_copy)
            mounts["#CHAT"] = {"adapter": "sqlite", "config": {"path": str(legacy_copy)}}
        mounts.update({name: spec for name, spec in bindings.items() if spec["adapter"] == "lib"})
        errors = ErrorSystem()
        adapters = AdapterRegistry(errors)
        for name, methods in LOCAL_ADAPTER_INTERFACES.items():
            adapters.register_interface(name, methods)
        adapters.register("sqlite", RootBoundSQLiteFactory(root).open,
                          interfaces=("storage", "navigation", "atomic_tree"))
        adapters.register("lib", lambda directory, mode, value_type=None, suffix=".json":
                          lib(str(library_directory(root, directory)), mode, value_type, suffix),
                          interfaces=("storage", "navigation"))
        adapters.seal()
        registry = MountRegistry(errors, adapters, tuple(mounts), ("$SQLITE", "#BOT"))
        registry.configure(mounts)
        try:
            state = State(errors, registry, "$SQLITE", True)
            q, _ = local_chat_selection(root, ())
            _, defaults = local_owner(qdoc)
            found, installed = state.get_entry("$system.install:modules")
            if found and type(installed) is not dict:
                raise ValueError("Invalid installed module records")
            seeds = {}
            for module in selected_chat_modules(root):
                if not found or module not in installed:
                    continue
                if source is not None and state.get_entry("$Q:chat_migrated:" + module)[0]:
                    continue
                seed = local_chat_seed(root, module)
                if seed is None:
                    raise ValueError("Missing installed chat declaration")
                seeds[module] = seed
            inventory, resolve, _, restore, _ = local_chat_store(
                q, state, True, seeds, defaults, True,
                legacy=source is not None, migrate=True)
            restore()
            # Inventory may omit an invalid definition for runtime isolation.
            # Migration must instead reject the entire invalid destination.
            for identity in state.list_entries("#BOT"):
                if identity.casefold() != "sm" and state.get_entry("#BOT:" + identity)[0]:
                    resolve(identity)
            # Archive the old prompt selections with the original basic DB;
            # do not reinterpret a legacy selector as a new system prompt.
        finally:
            registry.close()
        scratch.unlink()
        if source is not None:
            legacy_copy.unlink()
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                         dir=config_path.parent, delete=False) as out:
            staged_config = Path(out.name)
            json.dump(config, out, ensure_ascii=True, indent=2)
            out.write("\n")
            out.flush()
            os.fsync(out.fileno())
        if (config_path.is_symlink() or expose_path.is_symlink()
                or json.loads(config_path.read_text(encoding="utf-8")) != original
                or json.loads(expose_path.read_text(encoding="utf-8")) != expose
                or local_q_document(root) != qdoc):
            raise ValueError("Owner configuration changed; retry explicitly")
        # No stale WAL may be attached to a replacement database.
        if any(Path(str(target) + suffix).exists() for suffix in ("-wal", "-shm", "-journal")):
            raise ValueError("Close all destination SQLite users before migration")
        with stage.open("rb") as stream:
            os.fsync(stream.fileno())
        os.replace(stage, target)
        stage = None
        directory = os.open(target.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
        os.replace(staged_config, config_path)
        staged_config = None
        directory = os.open(config_path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
        return archive
    finally:
        if stage is not None:
            stage.unlink(missing_ok=True)
        if staged_config is not None:
            staged_config.unlink(missing_ok=True)


def setup_local_chat(root, module, model, *, port=None, context=8192, max_tokens=4096):
    """Explicit owner action, never a CS operation or an implicit BOOT write."""
    from system.library.commands.install import read_plan
    from system.cm.q.profiles import Profiles, local_owner
    import tempfile
    if read_plan(root, module).get("site") != module:
        raise ValueError("Selected package has no owned SITE")
    # Validate selected package and role before changing any owner config.
    _, chats = local_chat_selection(root, (module,))
    if set(chats) != {module} or chats[module]["alias"] != "default":
        raise ValueError("Setup expects one default chat profile")
    try:
        existing = local_q_document(root)
        specs, defaults = local_owner(existing)
        provider_alias = defaults["default"]["provider"]
    except FileNotFoundError:
        existing = None
        specs = {"ollama": {"type": "ollama", "port": 11434}}
        provider_alias = "ollama"
    adapter = local_provider_adapters(specs)[provider_alias]
    matches = [digest for name, digest in adapter.installed() if name == model]
    if len(matches) != 1:
        raise ValueError("Select an exact installed local Ollama model")
    qdoc = {"default": {"provider": provider_alias, "model": model, "digest": matches[0],
             "timeout_seconds": 900, "max_tokens": max_tokens, "num_ctx": context,
             "stream": False, "think": False, "view_thinking": False}}
    locality = {alias: "local" for alias in specs}
    Profiles(qdoc, locality)
    paths = {name: root / "config" / (name + ".json") for name in ("config", "exposes", "q")}
    if (root / "config").is_symlink() or any(path.is_symlink() for path in paths.values()):
        raise ValueError("Linked owner configuration rejected")
    config, expose = (json.loads(paths[name].read_text(encoding="utf-8")) for name in ("config", "exposes"))
    if config.get("ac", {}).get("enabled", False):
        raise ValueError("Local chat setup does not change active AccessCore")
    if not set(base_library_bindings()).issubset(config["state"]["bindings"]):
        raise ValueError("Install the System Library through onboarding first")
    bindings = config["state"]["bindings"]
    if "#CHAT" in bindings or ("#BOT" not in bindings and selected_chat_modules(root)):
        raise ValueError("Stop runtime and run --migrate-chat-storage before chat setup")
    config["state"]["bindings"].setdefault("#SITE", {"adapter": "sqlite", "config": {"path": "site.sqlite"}})
    config["state"]["bindings"].setdefault("#BOT", {"adapter": "sqlite", "config": {"path": "bot.sqlite"}})
    provision_user_libraries(root)
    for mount, spec in {**role_library_bindings(), **system_prompt_bindings()}.items():
        config["state"]["bindings"].setdefault(mount, spec)
    config["state"]["structured"] = True
    expose = chat_expose_catalog(expose, config.get("ip", "127.0.0.1"))
    name = ">" + module
    entry = chat_expose_entry(module, expose["instances"].get(name), port)
    expose["instances"][name] = entry
    if not _local_dependencies(root, config, {"exposes": expose}):
        raise ValueError("Invalid selected owner configuration")
    if existing is not None:
        if Profiles(defaults, locality).resolve("default") != Profiles(qdoc, locality).resolve("default"):
            raise ValueError("Existing Q model/profile differs; edit the Q owner explicitly")
        qdoc = existing
    # Stage all documents before publication. Expose is the final selection;
    # if interrupted before that point a later identical setup is idempotent.
    staged = {}
    try:
        for key, doc in (("config", config), ("q", qdoc), ("exposes", expose)):
            path = paths[key]
            if path.exists() and json.loads(path.read_text(encoding="utf-8")) == doc:
                continue
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as out:
                staged[key] = Path(out.name)
                json.dump(doc, out, ensure_ascii=True, indent=2)
                out.write("\n")
                out.flush()
                os.fsync(out.fileno())
        for key in ("config", "q", "exposes"):
            if key in staged:
                os.replace(staged.pop(key), paths[key])
    finally:
        for path in staged.values():
            path.unlink(missing_ok=True)
    print("Selected " + name + " → " + entry["site"] + " at http://127.0.0.1:" + str(entry["port"]))


def editable_local_q_owner(root):
    from system.cm.q.profiles import local_owner
    config_path = root / "config/config.json"
    if (config_path.parent.is_symlink() or config_path.is_symlink()
            or json.loads(config_path.read_text(encoding="utf-8")).get("ac", {}).get("enabled", False)):
        raise ValueError("Local Q owner edit unavailable")
    doc = local_q_document(root)
    specs, profiles = local_owner(doc)
    return doc, specs, profiles


def write_local_q_owner(root, expected, doc):
    """Owner-only offline publication; no browser or CS configuration writes."""
    from system.cm.q.profiles import local_owner
    import tempfile
    local_owner(doc)
    if doc == expected:
        return
    path = root / "config/q.json"
    staged = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as out:
            staged = Path(out.name)
            json.dump(doc, out, ensure_ascii=True, indent=2)
            out.write("\n")
            out.flush()
            os.fsync(out.fileno())
        if local_q_document(root) != expected:
            raise ValueError("Q owner changed; retry explicitly")
        os.replace(staged, path)
        staged = None
    finally:
        if staged is not None:
            staged.unlink(missing_ok=True)


def edit_local_provider(root, alias, port):
    """Create/update an explicit loopback Ollama alias, without repinning models."""
    from system.cm.q.queue import alias_name
    if (not alias_name(alias) or len(alias) > 64 or alias.startswith("-")
            or type(port) is not int or not 1 <= port <= 65535):
        raise ValueError("Invalid local provider alias or port")
    original, specs, profiles = editable_local_q_owner(root)
    specs[alias] = {"type": "ollama", "port": port}
    updated = {"version": 2, "providers": specs, "profiles": profiles}
    write_local_q_owner(root, original, updated)


def select_local_q_model(root, alias, model, *, context=None, max_tokens=None, provider=None, provider_alias=None):
    """Explicit offline Q-owner default-model edit; never callable from WebEngine."""
    from system.cm.q.profiles import Profiles
    from system.cm.q.queue import alias_name
    if not alias_name(alias) or alias in ("status", "cancel") or len(alias) > 64:
        raise ValueError("Invalid Q alias")
    original, specs, defaults = editable_local_q_owner(root)
    locality = {name: "local" for name in specs}
    profile = Profiles(defaults, locality).resolve(alias if alias in defaults else "default")
    selected = profile["provider"] if provider_alias is None else provider_alias
    if selected not in specs:
        raise ValueError("Unselected local provider")
    adapter = local_provider_adapters(specs)[selected] if provider is None else provider
    matches = [digest for name, digest in adapter.installed() if name == model]
    if len(matches) != 1:
        raise ValueError("Select an exact installed local Ollama model")
    row = dict(defaults.get(alias, defaults["default"]), provider=selected, model=model, digest=matches[0])
    if context is not None:
        row["num_ctx"] = context
    if max_tokens is not None:
        row["max_tokens"] = max_tokens
    defaults[alias] = row
    Profiles(defaults, locality)
    updated = (dict(original, profiles=defaults) if type(original.get("version")) is int
               else defaults)
    write_local_q_owner(root, original, updated)


def main(argv=None):
    parser = argparse.ArgumentParser(description="AIGMos 1.9 local CP runtime")
    parser.add_argument("--setup-chat", nargs=2, metavar=("PACKAGE", "MODEL"),
                        help="Explicit owner setup of a local chat package and WebEngine endpoint")
    parser.add_argument("--migrate-chat-storage", action="store_true",
                        help="Stopped-runtime owner migration to canonical BOT SQLite; retain source backups")
    parser.add_argument("--setup-editors", action="store_true",
                        help="Offline owner enablement of existing Tool and MCP library mounts")
    parser.add_argument("--chat-port", type=int, default=None,
                        help="Set WebEngine port explicitly (new instance default: 80; existing port retained)")
    parser.add_argument("--chat-context", type=int, default=None)
    parser.add_argument("--chat-max-tokens", type=int, default=None)
    parser.add_argument("--q-models", action="store_true", help="List installed models from a selected local provider")
    parser.add_argument("--q-provider-name", help="Provider alias for --q-models or --q-alias")
    parser.add_argument("--q-providers", action="store_true", help="List selected local provider aliases")
    parser.add_argument("--q-provider", nargs=2, metavar=("ALIAS", "PORT"),
                        help="Offline Q owner edit: create/update loopback Ollama provider alias")
    parser.add_argument("--q-default-model", "--q-alias", dest="q_alias", nargs=2, metavar=("QUEUE", "MODEL"),
                        help="Offline Q owner edit: create or repin a queue alias to an installed model")
    parser.add_argument("--root", default=str(SOURCE_ROOT),
                        help="Installation root containing config/config.json, config/exposes.json and optional boot.cs")
    args = parser.parse_args(argv)
    if os.name != "posix":
        print("ERROR: This local CP console currently requires POSIX stdin",
              file=sys.stderr)
        return 1
    boot = None
    status = 1
    try:
        root = Path(args.root).resolve()
        if sum((args.setup_chat is not None, args.setup_editors, args.q_alias is not None, args.q_models,
                args.q_providers, args.q_provider is not None, args.migrate_chat_storage)) > 1:
            parser.error("Select one owner operation")
        if args.q_provider_name is not None and not (args.q_models or args.q_alias is not None):
            parser.error("--q-provider-name requires --q-models or --q-alias")
        if args.q_models or args.q_alias is not None or args.q_providers or args.q_provider is not None:
            try:
                if args.q_provider is not None:
                    edit_local_provider(root, args.q_provider[0], int(args.q_provider[1]))
                    print("Provider alias saved. Restart AIGMos to apply; no model was selected.")
                elif args.q_models or args.q_providers:
                    from system.cm.q.profiles import local_owner
                    try:
                        specs, defaults = local_owner(local_q_document(root))
                        fallback = defaults["default"]["provider"]
                    except FileNotFoundError:
                        specs = {"ollama": {"type": "ollama", "port": 11434}}
                        fallback = "ollama"
                    if args.q_providers:
                        for alias, spec in sorted(specs.items()):
                            print(alias + " " + spec["type"] + " 127.0.0.1:" + str(spec["port"]))
                    else:
                        alias = args.q_provider_name or fallback
                        for model, digest in sorted(local_provider_adapters(specs)[alias].installed()):
                            print(model + " " + digest)
                else:
                    select_local_q_model(root, *args.q_alias, context=args.chat_context,
                                         max_tokens=args.chat_max_tokens, provider_alias=args.q_provider_name)
                    print("Q boot alias selected. Restart ordinary AIGMos to apply; chat overrides and history are unchanged.")
            except (OSError, ValueError, TypeError, KeyError) as error:
                print("ERROR: Q owner: " + str(error), file=sys.stderr)
                return 1
            return 0
        if args.migrate_chat_storage:
            import sqlite3
            try:
                archive = migrate_local_chat_storage(root)
            except (Error, OSError, ValueError, TypeError, KeyError, sqlite3.Error) as error:
                print("ERROR: Chat migration: " + str(error), file=sys.stderr)
                return 1
            print("BOT storage already selected." if archive is None else
                  "BOT storage migrated. Source backups: " + str(archive))
            return 0
        if args.setup_editors:
            try:
                setup_local_editors(root)
            except (OSError, ValueError, TypeError, KeyError) as error:
                print("ERROR: Editor setup: " + str(error), file=sys.stderr)
                return 1
            print("Extended definition libraries selected. Restart ordinary AIGMos.")
            return 0
        if args.setup_chat is not None:
            try:
                setup_local_chat(root, *args.setup_chat, port=args.chat_port,
                                 context=8192 if args.chat_context is None else args.chat_context,
                                 max_tokens=4096 if args.chat_max_tokens is None else args.chat_max_tokens)
            except (OSError, ValueError, TypeError, KeyError) as error:
                print("ERROR: Chat setup: " + str(error), file=sys.stderr)
                return 1
            print("Local chat configured. Start ordinary AIGMos, install the package, then open /expose.")
            return 0
        interactive = sys.stdin.isatty() and sys.stdout.isatty()
        view_info = {}
        if needs_onboarding(root):
            if not interactive:
                print("ERROR CONFIG_READ: config/config.json missing; onboarding requires an interactive terminal.",
                      file=sys.stderr)
                return 1
            if not onboard(root):
                print("Onboarding cancelled; no configuration created.", file=sys.stderr)
                return 1
        session = None

        def test_progress(line):
            if session is not None:
                session.test_progress(line)

        boot = build(root, interactive, view_info,
                     test_progress=test_progress if interactive else None)
        # Keep boot outputs in the existing local interactive console buffer.
        # No script results (which can contain transient invitations) go to
        # redirected stdout, persistent diagnostics, STATE or a web response.
        from collections import deque
        startup_output = deque(maxlen=2048)
        boot.start(script_output=startup_output.append if interactive else None)
        if interactive:
            from system.view.engine import ViewEngine, PanelRegistry, resolve_template
            from system.view.cs_host import ConsoleSession, compose_console, run_console
            from system.view.layout_edit import LayoutDraft
            from system.view.studio_host import StudioSession, compose_studio
            session = ConsoleSession(boot.execute, boot.step,
                                     view_info["name"] + " | AIGMos 1.9 | CS")
            while startup_output:
                session.append(startup_output.popleft())
            template = (SOURCE_ROOT / "system/library/views/cs/view.tmpl").read_text(
                encoding="utf-8")
            def load_site(path, draft):
                from system.library.commands.site.support import draft_symbol, symbol
                symbol(path)
                suffix = " draft" if draft else ""
                boot.execute("site.preview " + path + suffix).require_success()
                inventory = boot.execute("site.tree").require_success().value["templates"]
                selected = {name: boot.execute("get " + symbol(name)).require_success().value
                            for name in inventory}
                if draft:
                    selected[path] = boot.execute("get " + draft_symbol(path)).require_success().value
                return compose_console(ViewEngine, PanelRegistry,
                                       resolve_template(selected, path), session)

            def load_studio(path, draft):
                from system.library.commands.site.support import symbol
                controller = StudioSession(boot.execute, LayoutDraft, symbol, path, draft)
                return compose_studio(ViewEngine, PanelRegistry, controller.editor_raw,
                                      controller, session), controller

            def load_definition(mode, name):
                from system.view.definition_host import DefinitionSession, compose_definition
                templates = {"routine": "routine_editor", "prompt": "prompt_editor",
                             "tool": "tool_editor", "mcp": "mcp_editor", "memory": "symbolic_memory"}
                if mode not in templates:
                    raise ValueError("Definition editor not selected")
                controller = DefinitionSession(boot.execute, mode, name)
                from system.library.commands.install import installed_views
                module = templates[mode]
                records = boot.execute("get $system.install:modules").require_success().value
                raw = resolve_template(installed_views(records, module), module + "/view.tmpl")
                return compose_definition(ViewEngine, PanelRegistry, raw, controller), controller

            def load_workspace(path, routine, prompt, *extra):
                from system.view.definition_host import DefinitionSession
                from system.view.studio_host import compose_workspace
                from system.library.commands.install import installed_views
                from system.library.commands.site.support import symbol
                records = boot.execute("get $system.install:modules").require_success().value
                if len(extra) not in (0, 3):
                    raise ValueError("Select tool, MCP and project memory together")
                view_name = "expanded.tmpl" if extra else "workbench.tmpl"
                raw = resolve_template(installed_views(records, "studio"), "studio/" + view_name)
                layout = StudioSession(boot.execute, LayoutDraft, symbol, path, False)
                definitions = {"routine": DefinitionSession(boot.execute, "routine", routine),
                               "prompt": DefinitionSession(boot.execute, "prompt", prompt)}
                for mode, name in zip(("tool", "mcp", "memory"), extra):
                    definitions[mode] = DefinitionSession(boot.execute, mode, name)
                return compose_workspace(ViewEngine, PanelRegistry, raw, layout, definitions)

            status = run_console(compose_console(ViewEngine, PanelRegistry, template, session),
                                 session, load_site, load_studio, load_definition, load_workspace)
        else:
            status = console(boot, sys.stdin.fileno())
    except KeyboardInterrupt:
        status = 130
    except Error as error:
        _diagnostic(error)
    except ValidationError as error:
        print("ERROR: Source validation failed: " + str(error), file=sys.stderr)
    except (OSError, ValueError, EOFError):
        print("ERROR: Local runtime composition or console failed", file=sys.stderr)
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
