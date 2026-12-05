# deps: ["HC.CS", "MENUPANEL"]
# libs: ["ERROR", "LOGGING", "PANEL_LIB"]
# target: CP
"""Host-neutral copied primitives and MenuPanel with actual CS dispatch."""
import json
from system.lib.panel.model import ViewFrame, ViewItem
from system.lib.panel.layout import LayoutPane
from system.lib.panel.tab_registry import TabRegistry, TabDefinition
from system.lib.panel.shortcut_registry import ShortcutRegistry, ShortcutDefinition
from system.lib.panel.events import UIEventBus
from system.lib.panel.modals import ModalManager
from system.library.panels.menupanel import MenuPanel
from system.hc.cs.command_registry import CommandRegistry
from system.hc.cs.dispatcher import Dispatcher
from system.hc.cs.outcome import success
from system.lib.contracts.errors import Error, ErrorSystem
from system.lib.contracts.logging import LogSystem


ROOT = "#SETUPS:menupanel:onboarding"
MENU = ROOT + ":menu"


def rejects(operation, error=ValueError):
    try:
        operation()
    except error:
        return
    raise AssertionError("Expected failure")


def test_primitives():
    pane = LayoutPane(1, "Menu", lambda: ["Ready"])
    assert pane.render() == ["Ready"]
    rejects(lambda: LayoutPane(0, "Invalid", lambda: []))
    frame = ViewFrame("Title", "Ready", ("line",), (ViewItem("x", "X", "1"),))
    assert frame.text() == "Title\nReady\n\nline\n"
    tabs = TabRegistry((TabDefinition("root", "Root"), TabDefinition("child", "Child", "root", "c")))
    assert tuple(row.id for row in tabs.path("child")) == ("root", "child")
    rejects(lambda: tabs.register(TabDefinition("duplicate", "Duplicate", "root", "c")))
    shortcuts = ShortcutRegistry((ShortcutDefinition("action", ("g", "o"), "Go", "Menu"),))
    first = shortcuts.match((), "g")
    assert first.kind == "prefix"
    assert shortcuts.match(first.buffer, "o").kind == "exact"
    rejects(lambda: shortcuts.register(ShortcutDefinition("other", ("g",), "Other", "Menu")))


def test_modal_ownership():
    bus = UIEventBus()
    manager = ModalManager(bus)
    seen = []
    bus.subscribe("ui.modal.closed", lambda event: seen.append(event.payload["depth"]))

    def outer():
        rejects(lambda: manager.run("other", "select", lambda: 1), RuntimeError)
        assert manager.run("owner", "select", lambda: manager.active.depth) == 2
        return manager.active.depth

    assert manager.run("owner", "menu", outer) == 1
    assert manager.active is None and seen == [1, 0]

    def broken(event):
        raise RuntimeError("fixture failure")

    bus.subscribe("ui.modal.opened", broken)
    rejects(lambda: manager.run("owner", "menu", lambda: None), RuntimeError)
    assert manager.active is None
    bus.unsubscribe("ui.modal.opened", broken)
    assert manager.run("another", "menu", lambda: 42) == 42


def row(label, shortcut, command, order):
    return json.dumps(dict(label=label, shortcut=shortcut, command=command, order=order))


def fixture():
    values = {
        MENU + ":setup:storage:validate.json": row("Validate", "v", "sample validate", 20),
        MENU + ":setup:storage:check.json": row("Check", "c", "sample check", 10),
        MENU + ":system:status.json": row("Status", "s", "sample status", 10),
    }
    denied = set()
    executed = []
    errors = ErrorSystem()
    logging = LogSystem()
    registry = CommandRegistry()

    def ls(path, ctx):
        if path in denied:
            errors.fail("AC_DENIED", "Read denied", "TEST")
        prefix = path + ":"
        return success(sorted({key[len(prefix):].split(":", 1)[0]
                               for key in values if key.startswith(prefix)}))

    def get(path, ctx):
        if path in denied or path not in values:
            errors.fail("AC_DENIED", "Read denied", "TEST")
        return success(values[path])

    def sample(raw, ctx):
        if raw in denied:
            errors.fail("AC_DENIED", "Execution denied", "TEST")
        executed.append(raw)
        return success(raw)

    registry.register("ls", ls, effect="read")
    registry.register("get", get, effect="read")
    registry.register("sample", sample, effect="read")
    registry.seal()
    cs = Dispatcher(registry, errors, logging)
    return MenuPanel(ROOT, cs.execute), values, denied, executed


def test_menu_projection():
    panel, _, _, executed = fixture()
    assert [t.shortcut for t in panel.refresh()] == ["1", "2"]
    assert panel.frame().lines == ("1. setup", "2. system")
    assert panel.select("1") is None
    assert panel.select("1") is None
    assert panel.frame().lines == ("c. Check", "v. Validate")
    assert panel.select("v").cso() == "validate"
    assert executed == ["validate"]
    panel.back()
    panel.back()
    panel.select("2")
    assert panel.select("s").cso() == "status"


def test_menu_invalid():
    panel, values, _, executed = fixture()
    base = MENU + ":setup:storage:"
    values[base + "duplicate.json"] = row("Duplicate", "v", "sample bad", 10)
    rejects(panel.refresh)
    assert not panel.children() and not executed
    del values[base + "duplicate.json"]
    values[base + "bad.json"] = '{"label":"Bad","shortcut":"b","command":"sample x","order":true}'
    rejects(panel.refresh)
    del values[base + "bad.json"]
    values[base + "bad.json"] = '{"label":"Bad","label":"Other","shortcut":"b","command":"sample x","order":1}'
    rejects(panel.refresh)
    del values[base + "bad.json"]
    values[base + "validate.json:child"] = "bad"
    rejects(panel.refresh)
    assert not executed


def test_menu_live_checks():
    panel, values, denied, executed = fixture()
    target = MENU + ":setup:storage:validate.json"
    panel.refresh()
    panel.select("1")
    panel.select("1")
    denied.add(target)
    rejects(lambda: panel.select("v"), Error)
    denied.clear()
    values[target] = row("Validate", "v", "sample changed", 20)
    rejects(lambda: panel.select("v"))
    assert not executed
    panel.refresh()
    panel.select("1")
    panel.select("1")
    denied.add("changed")
    assert panel.select("v").is_failure()
    assert not executed


PANEL_CASES = (
    ("PANEL.primitives", test_primitives),
    ("PANEL.modal_ownership", test_modal_ownership),
    ("PANEL.menu_projection", test_menu_projection),
    ("PANEL.menu_invalid", test_menu_invalid),
    ("PANEL.menu_live_checks", test_menu_live_checks),
)
