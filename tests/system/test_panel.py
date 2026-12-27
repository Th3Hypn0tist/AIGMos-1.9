# deps: ["HC.CS", "MENUPANEL", "DIALOG", "VIEW_ENGINE", "VIEW_MENU_HOST"]
# libs: ["ERROR", "LOGGING", "PANEL_LIB"]
# target: CP
"""Host-neutral copied primitives and MenuPanel with actual CS dispatch."""
import json
from system.view.engine import ViewEngine, PanelRegistry, parse_template
from system.view.menu_host import menu_factory
from pathlib import Path
from system.lib.panel.dialog import DialogSession
from system.library.commands.dialog import bind as bind_dialog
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


DIALOG = ROOT + ":dialog:sample.json"


class Renderer:
    def __init__(self):
        self.result = None
        self.before_return = lambda: None
        self.last = None

    def interact(self, kind, title, data):
        self.last = (kind, title, data)
        self.before_return()
        return self.result

    def progress(self, title, lines, done, poll_ms, cancel):
        assert lines() == ["Running"] and not done() and poll_ms == 200
        cancel()
        assert done()


def dialog_fixture():
    errors = ErrorSystem()
    registry = CommandRegistry()
    values = {}
    denied = set()
    renderer = Renderer()
    session = None

    def get(path, context):
        if path in denied or path not in values:
            errors.fail("AC_DENIED", "Read denied", "TEST")
        return success(values[path])

    def cancel(raw, context):
        if "cancel" in denied:
            errors.fail("AC_DENIED", "Cancel denied", "TEST")
        values["#BUILD:done"] = True
        return success()

    registry.register("get", get, effect="read")
    registry.register("build.cancel", cancel, effect="control")
    registry.register_source("/system/library/commands/dialog.py",
                             bind_dialog(errors, lambda: session), effect="control")
    registry.seal()
    cs = Dispatcher(registry, errors, LogSystem())

    def read(address):
        return cs.execute("get " + address).require_success().value

    session = DialogSession("test", renderer, read, cs.execute)
    return cs, values, denied, renderer, session


def test_dialog_types():
    cs, values, _, renderer, _ = dialog_fixture()
    values["#BUILD:options"] = ["MP", "CP"]
    values["#BUILD:preview"] = [["First"], ["Second"]]
    for kind, fields, result, expected in (
        ("select", {"options": "#BUILD:options"}, 1, 1),
        ("multiselect", {"options": ["MP", "CP"], "selected": [0]}, {1, 0}, [0, 1]),
        ("preview", {"options": "#BUILD:options", "preview": "#BUILD:preview"}, 0, 0),
        ("integer", {"default": 32, "minimum": 1, "maximum": 999}, 64, 64),
        ("text", {"initial": ""}, "", ""),
        ("directory", {"initial": "."}, Path("example"), "example"),
    ):
        values[DIALOG] = json.dumps(dict(type=kind, title="Example", **fields))
        renderer.result = result
        outcome = cs.execute("dialog " + DIALOG)
        assert not outcome.is_failure() and outcome.value == expected
        assert renderer.last[0] == kind
    values[DIALOG] = json.dumps(dict(type="multiselect", title="Example", options=["A"]))
    renderer.result = set()
    assert cs.execute("dialog " + DIALOG).value == []
    renderer.result = None
    outcome = cs.execute("dialog " + DIALOG)
    assert outcome.payload_present and outcome.value is None


def test_dialog_invalid():
    cs, values, _, renderer, session = dialog_fixture()
    for raw in (
        '{"type":"other","title":"X"}',
        '{"type":"text","title":"X","callback":"danger"}',
        '{"type":"text","title":"X","title":"Y"}',
        '{"type":"select","title":"X","options":["A","A"]}',
        '{"type":"select","title":"X","options":["A"],"selected":true}',
        '{"type":"integer","title":"X","minimum":3,"maximum":2}',
        '{"type":"preview","title":"X","options":["A"],"preview":[]}',
    ):
        values[DIALOG] = raw
        assert cs.execute("dialog " + DIALOG).is_failure()
    values[DIALOG] = '{"type":"select","title":"X","options":["A"]}'
    renderer.result = 9
    assert cs.execute("dialog " + DIALOG).is_failure()
    assert not session.active and session.modals.active is None
    assert cs.execute("dialog #OTHER:file.json").is_failure()


def test_dialog_live():
    cs, values, denied, renderer, session = dialog_fixture()
    values[DIALOG] = '{"type":"select","title":"X","options":"#BUILD:options"}'
    values["#BUILD:options"] = ["A", "B"]
    renderer.result = 0
    renderer.before_return = lambda: values["#BUILD:options"].reverse()
    assert cs.execute("dialog " + DIALOG).is_failure()
    renderer.before_return = lambda: denied.add("#BUILD:options")
    assert cs.execute("dialog " + DIALOG).is_failure()
    denied.clear()
    renderer.before_return = lambda: None
    assert cs.execute_restricted("dialog " + DIALOG).is_failure()
    assert not session.active


def test_dialog_progress():
    cs, values, denied, _, session = dialog_fixture()
    values[DIALOG] = json.dumps(dict(type="progress", title="Build",
                                   render_lines="#BUILD:lines", is_done="#BUILD:done",
                                   poll_ms=200, cancel="build.cancel"))
    values["#BUILD:lines"] = ["Running"]
    values["#BUILD:done"] = False
    denied.add("cancel")
    assert cs.execute("dialog " + DIALOG).is_failure()
    assert not values["#BUILD:done"] and not session.active
    denied.clear()
    assert cs.execute("dialog " + DIALOG).value is True


def test_dialog_host():
    errors = ErrorSystem()
    registry = CommandRegistry()
    registry.register("dialog", bind_dialog(errors, lambda: None), effect="control")
    registry.seal()
    cs = Dispatcher(registry, errors, LogSystem())
    result = cs.execute("dialog " + DIALOG)
    assert result.is_failure() and result.error.record["code"] == "DIALOG_HOST"


PANEL_CASES += (
    ("PANEL.dialog_types", test_dialog_types),
    ("PANEL.dialog_invalid", test_dialog_invalid),
    ("PANEL.dialog_live", test_dialog_live),
    ("PANEL.dialog_progress", test_dialog_progress),
    ("PANEL.dialog_host", test_dialog_host),
)


def test_view_composition():
    panel, _, _, executed = fixture()
    registry = PanelRegistry()
    registry.register("menupanel", menu_factory(MenuPanel, panel._execute))
    registry.seal()
    engine = ViewEngine(registry)
    template = ('<layout title="Example"><row><menupanel id="a" input="' + ROOT +
                '"></row><row><cell><menupanel id="b" input="' + ROOT +
                '"></cell></row></layout>')
    view = engine.compose(template)
    try:
        assert view.panel("a") is not view.panel("b")
        view.panel("a").select("1")
        assert view.panel("b").frame().lines == ("1. setup", "2. system")
        view.focus("b")
        assert [p.primary for p in view.panes()] == [False, True]
        assert len(view.frames()) == 2 and not executed
    finally:
        view.close()
    rejects(view.frames)


def test_view_template():
    raw = '<layout title="Help Bot"><row><label input="|:title" border=1></row><row><q id="q" role="system/help"></row><row><cs qtarget="|:q" border=1></row></layout>'
    title, specs = parse_template(raw)
    assert title == "Help Bot" and [row[0] for row in specs] == ["label", "q", "cs"]
    assert specs[0][2]["border"] == "1"
    for template in (
        '<layout title="X"><row><label id="x"><cell><label></cell></row></layout>',
        '<layout title="X"><row><label id="x"></row><row><label id="x"></row></layout>',
        '<layout title="X"><row><label input="a" input="b"></row></layout>',
        '<layout title="X"><row></row></layout>',
        '<layout title="X"><row><label></row></layout>junk',
        '<layout title="X"><row><cell w="101"><label></cell></row></layout>',
    ):
        rejects(lambda: parse_template(template))


def test_view_lifecycle():
    registry = PanelRegistry()
    seen = []

    class Panel:
        def frame(self):
            return ViewFrame("Test", "", ())

        def close(self):
            seen.append("closed")

    def create(attrs):
        seen.append("created")
        return Panel()

    def fail(attrs):
        raise ValueError("Fixture failure")

    registry.register("label", create)
    registry.register("fail", fail)
    registry.seal()
    rejects(lambda: registry.register("extra", create))
    engine = ViewEngine(registry)
    rejects(lambda: engine.compose('<layout title="X"><row><label></row><row><unselected></row></layout>'))
    assert seen == []
    rejects(lambda: engine.compose('<layout title="X"><row><label></row><row><fail></row></layout>'))
    assert seen == ["created", "closed"]
    view = engine.compose('<layout title="X"><row><label></row></layout>')
    view.close()
    view.close()
    assert seen == ["created", "closed", "created", "closed"]


PANEL_CASES += (
    ("VIEW.composition", test_view_composition),
    ("VIEW.template", test_view_template),
    ("VIEW.lifecycle", test_view_lifecycle),
)


def test_modal_screen_cleanup():
    """Simulate independent popup pixels surviving window destruction."""
    import curses
    from system.lib.panel.curses_host import CursesViewHost
    from system.lib.panel.preview_dialog import choose_with_preview

    class Screen:
        def __init__(self):
            self.buffer = "parent view"
            self.visible = self.buffer
            self.touched = False
            self.clear = False
            self.restores = 0

        def getmaxyx(self):
            return 40, 140

        def touchwin(self):
            self.touched = True

        def clearok(self, flag):
            self.clear = flag

        def refresh(self):
            assert self.touched and self.clear
            self.visible = self.buffer
            self.touched = self.clear = False
            self.restores += 1

    class Popup:
        def keypad(self, flag):
            pass

        def erase(self):
            pass

        def box(self):
            pass

        def addnstr(self, *args):
            pass

        def move(self, *args):
            pass

        def timeout(self, value):
            pass

        def refresh(self):
            screen.visible = "popup pixels"

        def get_wch(self):
            if isinstance(key, Exception):
                raise key
            return key

        def getch(self):
            return self.get_wch()

    screen = Screen()
    host = CursesViewHost("Test", lambda: [], lambda: "")
    old_newwin, old_cursor = curses.newwin, curses.curs_set
    curses.newwin = lambda *args: Popup()
    curses.curs_set = lambda value: None
    try:
        cases = (
            (lambda: host.choose(screen, "Startup", ["Test all", "Setup"]), "\n", 0),
            (lambda: choose_with_preview(screen, "Results", ["Back"],
                                         lambda index: ["TOTAL 258 | OK 258"]),
             "\n", 0),
            (lambda: host.choose(screen, "Startup", ["Test all", "Setup"]), "\x1b", None),
            (lambda: choose_with_preview(screen, "Results", ["Back"], lambda index: []),
             "\x1b", None),
            (lambda: host.choose_many(screen, "Select", ["A"]), "\n", set()),
            (lambda: host.input_integer(screen, "Capacity", default=64), "\n", 64),
            (lambda: host.input_multiline(screen, "Name", initial="Demo"), curses.KEY_F2, "Demo"),
            (lambda: host.progress_dialog(screen, "Progress", lambda: ["Done"],
                                          lambda: True), 10, None),
        )
        for operation, key, expected in cases:
            before = screen.restores
            assert operation() == expected
            assert screen.restores == before + 1 and screen.visible == "parent view"
        key = RuntimeError("fixture input failure")
        before = screen.restores
        rejects(lambda: choose_with_preview(screen, "Results", ["Back"], lambda index: []),
                RuntimeError)
        assert screen.restores == before + 1 and screen.visible == "parent view"
    finally:
        curses.newwin, curses.curs_set = old_newwin, old_cursor


PANEL_CASES += (("PANEL.modal_screen_cleanup", test_modal_screen_cleanup),)


def test_cs_view_session():
    import curses
    from system.view.cs_host import ConsoleSession, compose_console
    calls = []
    session = ConsoleSession(lambda line: (calls.append(line), success("result"))[1],
                             lambda: None, "Example | CS")
    template = (Path(__file__).resolve().parents[2] /
                "system/library/views/cs/view.tmpl").read_text(encoding="utf-8")
    view = compose_console(ViewEngine, PanelRegistry, template, session)
    try:
        assert [frame.title for _, frame in view.frames()] == ["monitor", "label", "cs"]
        assert view.panel().kind == "cs"
        for key in "get $system:key":
            session.key(key)
        session.key("\n")
        assert calls == ["get $system:key"] and session.lines[-1] == "result"
        session.key(curses.KEY_UP)
        assert session.text == calls[0]
        session.key(curses.KEY_DOWN)
        assert session.text == ""
        for key in "/clear":
            session.key(key)
        session.key("\n")
        assert not session.lines
        for key in "/exit":
            session.key(key)
        session.key("\n")
        assert session.closed and len(calls) == 1
    finally:
        view.close()


def test_cs_live_test_buffer():
    from system.view.cs_host import ConsoleSession, ConsolePanel
    from system.hc.cs.outcome import failure
    starts = "TEST | START | all"
    first = "fixture.one | OK | 1.000 ms"
    total = "TOTAL 1 | OK 1 | ERROR 0 | 1.000 ms"
    redraws = []
    failed = False

    def execute(line):
        assert session.test_running and line == "test all"
        assert "TEST RUNNING" in ConsolePanel("label", session).frame().lines[0]
        session.test_progress(starts)
        session.test_progress(first)
        assert session.lines[-1] == first
        if failed:
            detail = "fixture.two | ERROR | 1.000 ms"
            failure_total = "TOTAL 2 | OK 1 | ERROR 1 | 2.000 ms"
            report = [starts, first, detail, failure_total, "fixture.two: AssertionError"]
            for row in report[2:]:
                session.test_progress(row)
            try:
                ErrorSystem().fail("TEST_FAILED", "\n".join(report), "TEST")
            except Error as error:
                return failure(error)
        session.test_progress(total)
        return success("\n".join((starts, first, total)))

    session = ConsoleSession(execute, lambda: None, "AIGMos")
    session.redraw = lambda: redraws.append(tuple(session.lines))
    session.test_progress("unselected")
    assert session.lines[-1] != "unselected"
    session.text = "test all"
    session.submit()
    assert not session.test_running
    assert list(session.lines).count(first) == 1
    assert session.lines[-1] == total
    assert any(frame[-1] == first for frame in redraws)
    failed = True
    session.text = "test all"
    session.submit()
    assert not session.test_running and session.failed
    assert list(session.lines).count(first) == 2
    assert list(session.lines).count("fixture.two: AssertionError") == 1
    assert session.lines[-1].startswith("[error] TEST_FAILED:")
    assert "TEST RUNNING" not in ConsolePanel("label", session).frame().lines[0]


PANEL_CASES += (("PANEL.cs_live_test_buffer", test_cs_live_test_buffer),)


def test_expose_console_projection():
    import curses
    from system.view.cs_host import ConsoleSession
    calls = []
    row = {"identity": ">front", "status": "RUNNING",
           "endpoint": {"scheme": "http", "bind_ip": "192.168.0.18", "port": 80}}
    def execute(line):
        calls.append(line)
        return success([row]) if line == "expose.status" else success()
    session = ConsoleSession(execute, lambda: None, "AIGMos")
    for key in "/expose":
        session.key(key)
    session.key("\n")
    assert session.expose_mode
    assert "http://192.168.0.18" in "\n".join(session.expose_lines())
    session.key("r")
    assert calls == ["expose.status", "expose.stop >front", "expose.start >front", "expose.status"]
    session.key("q")
    assert not session.expose_mode


PANEL_CASES += (("PANEL.expose_console_projection", test_expose_console_projection),)


def test_cs_splash():
    import curses
    from system.view.cs_host import GREETING, splash, cells
    events = []
    drawn = []

    class Screen:
        def getmaxyx(self):
            return 40, 100

        def erase(self):
            events.append("clear")

        def clearok(self, flag):
            assert flag

        def addnstr(self, y, x, text, width):
            drawn.append((y, x, text))
            if "The HGI Command Surface" in text:
                events.append("greeting")

        def refresh(self):
            events.append("refresh")

        def get_wch(self):
            events.append("key")
            return "\n"

    old_cursor = curses.curs_set
    curses.curs_set = lambda value: None
    try:
        splash(Screen(), lambda: events.append("step"))
    finally:
        curses.curs_set = old_cursor
    assert events == ["clear", "greeting", "refresh", "step", "key", "clear", "refresh"]
    art = GREETING[:-2]
    art_x = (100 - max(cells(line) for line in art)) // 2
    assert [row[2] for row in drawn[:len(art)]] == list(art)
    assert all(row[1] == art_x for row in drawn[:len(art)])
    assert drawn[len(art)+1][1] == (100 - len("The HGI Command Surface")) // 2


PANEL_CASES += (
    ("PANEL.cs_view_session", test_cs_view_session),
    ("PANEL.cs_splash", test_cs_splash),
)


def test_recursive_view_geometry():
    registry = PanelRegistry()

    class Panel:
        def __init__(self, attrs):
            self.attrs = attrs

        def frame(self):
            return ViewFrame("Test", "", ())

        def measure(self, width):
            return 1, self.attrs.get("fixed") != "1"

    registry.register("monitor", Panel)
    registry.register("label", Panel)
    registry.seal()
    engine = ViewEngine(registry)
    template = ('<layout title="Geometry"><row h="75"><cell w="25">'
                '<monitor id="left"></cell><cell><row h="50">'
                '<monitor id="upper"></row><row><monitor id="lower">'
                '</row></cell></row><row><label id="footer" border=1 fixed=1>'
                '</row></layout>')
    view = engine.compose(template)
    try:
        assert {key: rect for key, _, rect in view.layout(80, 40)} == {
            "left": (0, 0, 20, 30), "upper": (20, 0, 60, 15),
            "lower": (20, 15, 60, 15), "footer": (0, 30, 80, 10)}
        assert {key: rect for key, _, rect in view.layout(100, 20)} == {
            "left": (0, 0, 25, 15), "upper": (25, 0, 75, 8),
            "lower": (25, 8, 75, 7), "footer": (0, 15, 100, 5)}
        for key, attrs, (x, y, w, h) in view.layout(1, 1):
            assert 0 <= x < 1 and 0 <= y < 1 and x+w <= 1 and y+h <= 1
    finally:
        view.close()
    view = engine.compose('<row><monitor id="body"></row>'
                          '<row><label id="label" border=1 fixed=1></row>')
    try:
        assert {key: rect for key, _, rect in view.layout(80, 24)} == {
            "body": (0, 0, 80, 21), "label": (0, 21, 80, 3)}
    finally:
        view.close()


PANEL_CASES += (("VIEW.recursive_geometry", test_recursive_view_geometry),)


def test_uploaded_legacy_view_corpus():
    """Geometry/attribute compatibility only. No Q execution or fake grants."""
    directory = Path(__file__).resolve().parents[1] / "fixtures/views/1.8"
    expected = {
        "xx": ("qmon", "q", "label", "cs", "cs", "monitor"),
        "coder": ("label", "q", "cs", "monitor"),
        "cs": ("monitor", "label", "cs"),
        "dblw": ("label", "q", "cs", "monitor"),
        "help": ("label", "q", "cs"),
        "q": ("label", "q", "cs", "monitor"),
        "qcs": ("qmon", "label", "cs"),
        "qcue": ("label",),
        "qmon": ("label", "qcue", "label", "monitor", "label", "qmon",
                 "label", "qmon", "label", "qmon", "label", "cs"),
        "qq": ("label", "q", "cs", "monitor"),
    }

    class GeometryPanel:
        def __init__(self, kind, attrs):
            self.kind, self.attrs = kind, attrs

        def frame(self):
            return ViewFrame(self.kind, "", ())

        def measure(self, width):
            return 1, self.kind not in ("label", "cs")

    registry = PanelRegistry()
    for tag in ("label", "monitor", "cs", "q", "qmon", "qcue"):
        registry.register(tag, lambda attrs, tag=tag: GeometryPanel(tag, attrs))
    registry.seal()
    engine = ViewEngine(registry)
    for name, kinds in expected.items():
        template = (directory / (name + ".tmpl")).read_text(encoding="utf-8")
        title, specs = parse_template(template)
        assert tuple(tag for tag, _, _ in specs) == kinds, name
        view = engine.compose(template)
        try:
            assert len(view.frames()) == len(kinds)
            for width, height in ((120, 60), (160, 80)):
                placements = view.layout(width, height)
                identifiers = [key for key, _, _ in placements if key is not None]
                assert identifiers == [key for _, key, _ in specs], name
                occupied = set()
                for key, attrs, (x, y, w, h) in placements:
                    assert 0 <= x < width and 0 <= y < height
                    assert 0 < w <= width-x and 0 < h <= height-y
                    area = {(cx, cy) for cx in range(x, x+w) for cy in range(y, y+h)}
                    assert not occupied.intersection(area), name
                    occupied.update(area)
                    if key is not None:
                        assert view.panel(key).attrs == attrs, name
                assert len(occupied) == width * height, name
            if name == "xx":
                editors = [view.panel(key) for tag, key, _ in specs if tag == "cs"]
                assert editors[0] is not editors[1]
                assert editors[0].attrs["target"] == "|Q"
                assert "target" not in editors[1].attrs
            elif name == "qmon":
                placements = view.layout(120, 60)
                assert [attrs["target"] for tag, _, attrs in specs if tag == "qmon"] == [
                    "|Q:q", "|CODER:code", "|HELP:q"]
                assert {attrs.get("border") for _, _, attrs in specs} >= {"W", "WS", "WE"}
                by_kind = [(view.panel(key).kind, rect) for key, _, rect in placements]
                queue_rect = next(rect for tag, rect in by_kind if tag == "qcue")
                assert queue_rect[2:] == (40, 3), "Nested h=5 not applied"
            elif name == "qcue":
                assert any(key is None and attrs["text"] == "skosdksoödsköo"
                           for key, attrs, _ in view.layout(120, 60))
        finally:
            view.close()

    # Real unselected Q must remain unavailable, even when a template is valid.
    selected = PanelRegistry()
    selected.register("label", lambda attrs: GeometryPanel("label", attrs))
    selected.seal()
    rejects(lambda: ViewEngine(selected).compose(
        (directory / "help.tmpl").read_text(encoding="utf-8")))


PANEL_CASES += (("VIEW.uploaded_legacy_corpus", test_uploaded_legacy_view_corpus),)


def test_view_session():
    from system.view.engine import ViewSession
    registry = PanelRegistry()
    closed = []

    class Panel:
        def frame(self):
            return ViewFrame("Test", "", ())

        def close(self):
            closed.append(self)

    registry.register("label", lambda attrs: Panel())
    registry.seal()
    engine = ViewEngine(registry)
    template = '<layout title="Test"><row><label id="menu"></row></layout>'
    session = ViewSession()
    first, second = engine.compose(template), engine.compose(template)
    a, b = first.panel(), second.panel()
    for invalid in ("|", "||X", "|A:B", "|A::B", "|A B", "#A", "|A/B", None):
        rejects(lambda: session.register(invalid, first))
    session.register("|ONBOARDING", first)
    session.register("|EXPOSE", second)
    rejects(lambda: session.register("|OTHER", first))
    rejects(lambda: session.open("|UNKNOWN"))
    session.open("|ONBOARDING")
    session.open("|EXPOSE")
    rejects(lambda: session.open("|ONBOARDING"))
    assert session.current is second and session.handle == "|EXPOSE"
    assert session.back() and session.current is first
    assert not session.back() and not closed
    session.open("|EXPOSE")
    assert session.current.panel() is b
    session.close()
    session.close()
    assert closed == [b, a]
    rejects(lambda: session.current)


PANEL_CASES += (("VIEW.session", test_view_session),)

