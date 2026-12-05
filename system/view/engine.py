# deps: []
# libs: ["PANEL_LIB"]
# target: CP
"""Selected View composition and instance lifecycle (UNLOCKED).

Keep .tmpl and legacy layout/row/cell syntax. Initial binding supports
vertical rows, one panel per row. No template-driven imports or authority.
"""
import re
from system.lib.panel.layout import LayoutPane
from system.lib.panel.model import ViewFrame

MAX_TEMPLATE_BYTES = 65536
MAX_PANELS = 9
_TAG = re.compile(r'<(/?)([A-Za-z_][A-Za-z0-9_-]*)([^<>]*)>')
_ATTR = re.compile(r"""\s+([A-Za-z_][A-Za-z0-9_.:-]*)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>]+))""")
_ID = re.compile(r"[A-Za-z_][A-Za-z0-9_.-]*\Z")


def _attrs(raw):
    result = {}
    pos = 0
    while raw[pos:].strip():
        match = _ATTR.match(raw, pos)
        if match is None or match[1] in result:
            raise ValueError("Invalid or duplicate template attribute")
        key = match[1]
        value = next(v for v in match.groups()[1:] if v is not None)
        if any(ord(c) < 32 or ord(c) == 127 for c in value):
            raise ValueError("Invalid template attribute")
        result[key] = value
        pos = match.end()
    return result


def parse_template(raw):
    """Bounded legacy vertical-row subset; unsupported layouts fail closed."""
    if type(raw) is not str or len(raw.encode("utf-8")) > MAX_TEMPLATE_BYTES:
        raise ValueError("Invalid view template")
    stack, rows, ids = [], [], set()
    title = None
    pos = 0
    for match in _TAG.finditer(raw):
        if raw[pos:match.start()].strip():
            raise ValueError("Unexpected view content")
        pos = match.end()
        closing, tag, tail = match.groups()
        if closing:
            if tail.strip() or not stack or stack[-1] != tag:
                raise ValueError("Invalid closing tag")
            stack.pop()
            if tag in ("row", "cell") and not rows[-1]:
                raise ValueError("Empty view row or cell")
            continue
        attrs = _attrs(tail)
        if tag == "layout":
            if stack or title is not None or set(attrs) != {"title"} or not attrs["title"].strip():
                raise ValueError("Invalid layout root")
            title = attrs["title"]
            stack.append(tag)
        elif tag == "row":
            if stack != ["layout"] or attrs or len(rows) >= MAX_PANELS:
                raise ValueError("Unsupported view row")
            rows.append([])
            stack.append(tag)
        elif tag == "cell":
            if stack != ["layout", "row"] or attrs or rows[-1]:
                raise ValueError("Unsupported view cell")
            stack.append(tag)
        else:
            if stack not in (["layout", "row"], ["layout", "row", "cell"]) or rows[-1]:
                raise ValueError("Unsupported panel placement")
            instance = attrs.pop("id", tag + "_" + str(len(rows)))
            if not _ID.fullmatch(instance) or instance in ids:
                raise ValueError("Invalid or duplicate panel instance")
            ids.add(instance)
            rows[-1].append((tag, instance, attrs))
    if raw[pos:].strip() or stack or title is None or not rows:
        raise ValueError("Incomplete view template")
    return title, tuple(row[0] for row in rows)


class PanelRegistry:
    """Trusted selected factories; view data cannot load Python code."""
    def __init__(self):
        self._factories = {}
        self._sealed = False

    def register(self, name, factory):
        if (self._sealed or type(name) is not str or not _ID.fullmatch(name)
                or name in ("layout", "row", "cell") or name in self._factories
                or not callable(factory)):
            raise ValueError("Invalid panel registration")
        self._factories[name] = factory

    def seal(self):
        self._sealed = True

    def factory(self, name):
        if not self._sealed or name not in self._factories:
            raise ValueError("Panel not selected")
        return self._factories[name]


class View:
    """One view instance. Panel type identity is separate from instance ID."""
    def __init__(self, title, panels):
        self.title = title
        self._panels = panels
        self._focus = panels[0][0]
        self._closed = False

    def _active(self):
        if self._closed:
            raise ValueError("View is closed")

    def focus(self, identity):
        self._active()
        if identity not in tuple(key for key, _ in self._panels):
            raise ValueError("Unknown panel instance")
        self._focus = identity

    def panel(self, identity=None):
        self._active()
        identity = self._focus if identity is None else identity
        for key, panel in self._panels:
            if key == identity:
                return panel
        raise ValueError("Unknown panel instance")

    def frames(self):
        self._active()
        frames = tuple((key, panel.frame()) for key, panel in self._panels)
        if not all(isinstance(frame, ViewFrame) for _, frame in frames):
            raise ValueError("Invalid panel frame")
        return frames

    def panes(self):
        self._active()
        def render(key):
            def lines():
                frame = self.panel(key).frame()
                if not isinstance(frame, ViewFrame):
                    raise ValueError("Invalid panel frame")
                return frame.lines
            return lines
        return tuple(LayoutPane(i, key, render(key), primary=key == self._focus)
                     for i, (key, panel) in enumerate(self._panels, 1))

    def close(self):
        if self._closed:
            return
        self._closed = True
        _close(self._panels)


def _close(panels):
    failed = False
    for _, panel in reversed(panels):
        try:
            close = getattr(panel, "close", None)
            if callable(close):
                close()
        except Exception:
            failed = True
    if failed:
        raise ValueError("Panel cleanup failed")


class ViewEngine:
    def __init__(self, registry):
        if not isinstance(registry, PanelRegistry):
            raise ValueError("Selected panel registry required")
        self._registry = registry

    def compose(self, template):
        title, specs = parse_template(template)
        bindings = [(identity, self._registry.factory(tag), attrs)
                    for tag, identity, attrs in specs]
        panels = []
        try:
            for identity, factory, attrs in bindings:
                panel = factory(dict(attrs))
                if any(panel is existing for _, existing in panels):
                    raise ValueError("Panel instance reused")
                panels.append((identity, panel))
                if not callable(getattr(panel, "frame", None)):
                    raise ValueError("Invalid panel instance")
            return View(title, tuple(panels))
        except BaseException:
            _close(panels)
            raise
