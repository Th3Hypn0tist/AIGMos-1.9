# deps: []
# libs: ["SOURCE_SNAPSHOT", "ADAPTER_REGISTRY", "ERROR"]
# target: CP
"""Provisional selected local profile; not a canonical Model or full build manifest."""

# Explicit provisional source ownership, not a competing dependency graph.
# Shared by the local CP checkout launcher and the existing isolation tests.
# BOOT includes config/scheduler; BASIC remains a provisional grouped owner.
GROUPS = (
    ("BOOT","boot",("system/boot.py","system/config.py","system/scheduler.py")),
    ("HC.CS","hardcore",("system/hc/cs/command_registry.py","system/hc/cs/dispatcher.py",
                         "system/hc/cs/parser.py","system/hc/cs/outcome.py")),
    ("HC.STATE","hardcore",("system/hc/state/engine.py",)),
    ("HC.INPUT","hardcore",("system/hc/input/engine.py",)),
    ("HC.TER","hardcore",("system/hc/ter/engine.py",)),
    ("HC.EXPOSE","hardcore",("system/hc/expose/engine.py",)),
    ("SYMBOL_SYNTAX","system_lib",("system/lib/contracts/symbol_syntax.py",)),
    ("DIAGNOSTIC_BUFFER","system_lib",("system/lib/contracts/diagnostic_buffer.py",)),
    ("ERROR","system_lib",("system/lib/contracts/errors.py",)),
    ("LOGGING","system_lib",("system/lib/contracts/logging.py",)),
    ("ADAPTER_REGISTRY","system_lib",("system/lib/adapter_registry.py",)),
    ("MOUNT_REGISTRY","system_lib",("system/lib/mount_registry.py",)),
    ("BASIC","system",("system/library/commands/basic.py",
                      "system/library/commands/get.py",
                      "system/library/commands/cat.py",
                      "system/library/commands/set.py",
                      "system/library/commands/add.py",
                      "system/library/commands/delete.py",
                      "system/library/commands/ls.py",
                      "system/library/commands/state/copy.py",
                      "system/library/commands/cp.py",
                      "system/library/commands/dispatch.py",
                      "system/library/commands/state/eq.py",
                      "system/library/commands/run/__init__.py",
                      "system/library/commands/run/start.py",
                      "system/library/commands/run/stop.py",
                      "system/library/commands/run/flush.py",
                      "system/library/commands/run/validate.py",
                      "system/library/commands/event/emit.py",
                      )),
    ("STATIC_HTML","system",("system/library/expose/static_html.py",)),
    ("WEBENGINE","system",("system/library/expose/webengine.py",)),
    ("WEB_AUTHORING","system",("system/library/expose/definition_projection.py","system/library/expose/site_projection.py")),
    ("PUBLIC_HTTP","system_lib",("system/lib/public_http_cp.py",)),
    ("REST_HTTP","system_lib",("system/library/expose/rest_http_cp.py",)),
    ("REST","system_lib",("system/library/expose/rest.py",)),
    ("EXP","system_lib",("system/lib/expressions.py",)),
    ("WEB_PUBLIC_ASSETS","system_lib",("system/lib/web_public_assets.py",)),
    ("EXPOSE_CONTROL","system",("system/library/commands/expose_control.py",
        "system/library/commands/expose/start.py","system/library/commands/expose/stop.py",
        "system/library/commands/expose/status.py")),
    ("MEM","system",("system/library/adapters/mem.py",)),
    ("INSTALL","system",("system/library/commands/install.py",)),
    ("SITE","system",("system/library/commands/site/support.py",
                       "system/library/commands/site/tree.py",
                       "system/library/commands/site/preview.py",
                       "system/library/commands/site/publish.py",
                       "system/library/commands/site/edit.py",
                       "system/library/commands/site/open.py",
                       "system/library/commands/site/save.py",
                       "system/library/commands/site/authoring.py",
                       "system/library/commands/site/register.py")),
    ("LIB","system",("system/library/adapters/lib.py",)),
    ("STRUCTURED","system_lib",("system/lib/structured.py",)),
    ("PROVIDER_FLOW","system_lib",("system/lib/provider_flow.py",)),
    ("Q","core",("system/cm/q/catalog.py",
        "system/cm/q/chat.py",
        "system/cm/q/composition.py",
        "system/cm/q/concurrent.py",
        "system/cm/q/live.py",
        "system/cm/q/profiles.py",
        "system/cm/q/queue.py",
        "system/cm/q/roles.py",
        "system/cm/q/service.py",
        "system/cm/q/tool_task.py",
        "system/cm/q/worker.py", "system/cm/q/local.py")),
    ("OLLAMA","system",("system/library/adapters/ollama.py",)),
    ("TOOL_DEFINITIONS","system_lib",("system/lib/tools.py",)),
    ("EDITOR_DEFINITIONS","system",("system/library/commands/tool/save.py",
        "system/library/commands/mcp/save.py","system/library/commands/mcp/discover.py",
        "system/library/tool_dispatch.py")),
    ("FILE","system",("system/library/adapters/file.py",)),
    ("SQLITE","system",("system/library/adapters/sqlite.py",)),
    ("IMPORT.CODE","system",("system/library/commands/import/code.py",)),
    ("HELP","system",("system/library/commands/help.py",)),
    ("TEST","system",("system/library/commands/test.py",)),
    ("TEST_RUNNER","system_lib",("system/lib/test_runner.py",)),
    ("CS_VIEW","system",("system/view/cs_host.py","system/view/studio_host.py","system/view/definition_host.py")),
    ("PANEL_LIB","system_lib",(
        "system/lib/panel/model.py",
        "system/lib/panel/catalog.py",
        "system/lib/panel/layout.py",
        "system/lib/panel/tab_registry.py",
        "system/lib/panel/shortcut_registry.py",
        "system/lib/panel/events.py",
        "system/lib/panel/modals.py",
        "system/lib/panel/curses_host.py",
        "system/lib/panel/split_host.py",
        "system/lib/panel/registry_split_host.py",
        "system/lib/panel/path_dialog.py",
        "system/lib/panel/preview_dialog.py",
        "system/lib/panel/dialog.py",
        "system/lib/panel/dialog_curses.py",
    )),
    ("MENUPANEL","system",("system/library/panels/menupanel.py",)),
    ("DIALOG","system",("system/library/commands/dialog.py",)),
    ("VIEW_ENGINE","system",("system/view/engine.py","system/view/layout_edit.py")),
    ("VIEW_MENU_HOST","system",("system/view/menu_host.py",)),
    ("SETUP","system",("system/library/commands/setup/configure.py",
                       "system/library/commands/setup/commit.py",
                       "system/library/commands/setup/test.py",
                       "system/library/commands/setup/expose/open.py",
                       "system/library/commands/setup/expose/order.py",
                       "system/library/commands/setup/expose/ports.py")),
    ("EXPOSE_PORTS","system_lib",("system/lib/expose_ports.py",)),
    ("ONBOARD_CONFIG","system_lib",("system/lib/onboarding.py",)),
)
OWNERSHIP = {p: owner for owner, category, paths in GROUPS for p in paths}
CATEGORIES = {owner: category for owner, category, paths in GROUPS}
INTERFACES = (("Q","SYMBOL_SYNTAX"),("WEB_AUTHORING","SYMBOL_SYNTAX"),("Q","HC.CS"),("Q","STRUCTURED"),("Q","PROVIDER_FLOW"),("OLLAMA","STRUCTURED"),("WEBENGINE","WEB_PUBLIC_ASSETS"),("STATIC_HTML","PUBLIC_HTTP"),("WEBENGINE","PUBLIC_HTTP"),("WEB_AUTHORING","REST_HTTP"),("REST_HTTP","REST"),("REST_HTTP","WEB_PUBLIC_ASSETS"),("EXP","HC.CS"),("EXP","SYMBOL_SYNTAX"),("WEB_AUTHORING","REST"),("WEB_AUTHORING","WEB_PUBLIC_ASSETS"),("WEB_AUTHORING","HC.CS"),("REST","HC.CS"),("HC.CS","SYMBOL_SYNTAX"),("HC.STATE","SYMBOL_SYNTAX"),("HC.TER","SYMBOL_SYNTAX"),("VIEW_ENGINE","SYMBOL_SYNTAX"),("ERROR","DIAGNOSTIC_BUFFER"),("LOGGING","DIAGNOSTIC_BUFFER"),("HC.CS","LOGGING"),("HC.STATE","MOUNT_REGISTRY"),
              ("MOUNT_REGISTRY","ADAPTER_REGISTRY"),("HC.INPUT","HC.STATE"),
              ("HC.TER","HC.CS"),("BASIC","HC.CS"),("EXPOSE_CONTROL","HC.CS"),("IMPORT.CODE","HC.CS"),("INSTALL","HC.CS"),("INSTALL","HC.TER"),("EDITOR_DEFINITIONS","HC.CS"),("EDITOR_DEFINITIONS","TOOL_DEFINITIONS"),("EDITOR_DEFINITIONS","STRUCTURED"),("EDITOR_DEFINITIONS","ERROR"),("TOOL_DEFINITIONS","STRUCTURED"),("SITE","HC.CS"),("MENUPANEL","PANEL_LIB"),("DIALOG","PANEL_LIB"),("DIALOG","HC.CS"),("VIEW_ENGINE","PANEL_LIB"),("VIEW_MENU_HOST","PANEL_LIB"),("SETUP","HC.CS"),("SETUP","ONBOARD_CONFIG"),("HELP","HC.CS"),("TEST","HC.CS"),("TEST","TEST_RUNNER"),("CS_VIEW","PANEL_LIB"),("CS_VIEW","EXPOSE_PORTS"))
ROOTS = ("BOOT","BASIC","MEM")
PLATFORM = ("json","math","os","secrets","stat","sqlite3","pathlib","fnmatch",
            "__future__","dataclasses","collections","typing","threading","curses","re","tempfile","ipaddress","unicodedata","socket","sys","time","traceback","http","urllib","mimetypes","ssl","hashlib","concurrent")
TEST_CP_ROOTS = ("TEST",)
STATIC_CP_ROOTS = ("STATIC_HTML", "EXPOSE_CONTROL")
WEBENGINE_CP_ROOTS = ("WEBENGINE",)
WEB_AUTHORING_CP_ROOTS = ("WEB_AUTHORING",)
REST_CP_ROOTS = ("REST_HTTP", "EXP")
Q_CP_ROOTS = ("Q", "OLLAMA")
LIB_CP_ROOTS = ("LIB",)
INSTALL_CP_ROOTS = ("INSTALL",)
EDITOR_CP_ROOTS = ("EDITOR_DEFINITIONS",)
SITE_CP_ROOTS = ("SITE", "VIEW_ENGINE")
LOCAL_CP_ROOTS = ROOTS + ("SQLITE", "IMPORT.CODE", "HELP")
CS_VIEW_ROOTS = LOCAL_CP_ROOTS + ("VIEW_ENGINE", "CS_VIEW")
PANEL_CP_ROOTS = LOCAL_CP_ROOTS + ("MENUPANEL", "DIALOG")
VIEW_CP_ROOTS = PANEL_CP_ROOTS + ("VIEW_ENGINE", "VIEW_MENU_HOST")
ONBOARD_CP_ROOTS = VIEW_CP_ROOTS + ("SETUP", "ONBOARD_CONFIG", "EXPOSE_PORTS")


# Existing grouped owners, selected explicitly. More modules must be migrated
# before the full local CP checkout can request common-manifest preflight.
# Same selected extension profile definitions feed the existing BOOT host
# and the metadata-only build registry; built-ins remain AdapterRegistry-owned.
LOCAL_ADAPTER_INTERFACES = {"atomic_tree": ("replace_tree",)}


def adapter_profile_registry():
    from system.lib.adapter_registry import AdapterRegistry
    from system.lib.contracts.errors import ErrorSystem
    registry = AdapterRegistry(ErrorSystem())
    for name, methods in sorted(LOCAL_ADAPTER_INTERFACES.items()):
        registry.register_interface(name, methods)
    registry.seal()
    return registry


MANIFEST_PATHS = {"SITE": "system/library/commands/site/module.json",
                  "INSTALL": "system/library/commands/install/module.json",
                  "BASIC": "system/library/commands/basic/module.json",
                  "MEM": "system/library/adapters/mem/module.json",
                  "FILE": "system/library/adapters/file/module.json",
                  "SQLITE": "system/library/adapters/sqlite/module.json",
                  "HELP": "system/library/commands/help/module.json",
                  "TEST": "system/library/commands/test/module.json",
                  "IMPORT.CODE": "system/library/commands/import/module.json",
                  "EXPOSE_CONTROL": "system/library/commands/expose_control/module.json"}


def selection(snap, target, roots=ROOTS, *, manifest_spec=None):
    return snap.select(OWNERSHIP, CATEGORIES, roots, target,
                       allowed_interfaces=INTERFACES, platform_modules=PLATFORM,
                       manifest_spec=manifest_spec,
                       manifest_paths=MANIFEST_PATHS if manifest_spec is not None else None,
                       adapter_registry=adapter_profile_registry() if manifest_spec is not None else None)
