# deps: []
# libs: ["PANEL_LIB", "SYMBOL_SYNTAX"]
# target: CP
"""Selected View composition and instance lifecycle (UNLOCKED).

Restore the 1.8 recursive row/cell tree and measure/allocate geometry.
No template-driven imports or authority.
"""
import re
from system.lib.panel.layout import LayoutPane
from system.lib.panel.model import ViewFrame
from system.lib.contracts.symbol_syntax import split_reference

MAX_TEMPLATE_BYTES = 65536
MAX_PANELS = 128
MAX_NODES = 512
MAX_DEPTH = 32
MAX_SITE_PAGES = 512
_TEMPLATE_PART = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*\Z")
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


def parse_layout(raw):
    """Preserve the 1.8 layout tree instead of flattening it into rows."""
    if type(raw) is not str or len(raw.encode("utf-8")) > MAX_TEMPLATE_BYTES:
        raise ValueError("Invalid view template")
    raw = raw.strip()
    if raw.startswith("<row"):
        raw = "<layout>" + raw + "</layout>"
    root = None
    stack, specs, ids = [], [], set()
    pos = count = 0

    def append(node):
        nonlocal count
        count += 1
        if count > MAX_NODES:
            raise ValueError("Too many layout nodes")
        if not stack:
            raise ValueError("Unexpected layout content")
        stack[-1]["children"].append(node)

    def text_between(value):
        value = " ".join(value.split())
        if value:
            if "<" in value or ">" in value:
                raise ValueError("Invalid template content")
            append({"type": "text", "value": value})

    for match in _TAG.finditer(raw):
        text_between(raw[pos:match.start()])
        pos = match.end()
        closing, tag, tail = match.groups()
        if closing:
            if tail.strip() or not stack or stack[-1]["type"] != tag:
                raise ValueError("Invalid closing tag")
            stack.pop()
            continue
        attrs = _attrs(tail)
        if tag == "include":
            raise ValueError("Unresolved template include")
        if tag in ("layout", "row", "cell"):
            node = {"type": tag, "attrs": attrs, "children": []}
            parent = stack[-1]["type"] if stack else None
            if tag == "layout":
                if root is not None or stack:
                    raise ValueError("Invalid layout root")
                root = node
            else:
                if ((tag == "row" and parent not in ("layout", "row", "cell"))
                        or (tag == "cell" and parent != "row")):
                    raise ValueError("Invalid container placement")
                append(node)
                key = "h" if tag == "row" else "w"
                if key in attrs:
                    if not attrs[key].isascii() or not attrs[key].isdigit() or int(attrs[key]) > 100:
                        raise ValueError("Invalid layout percentage")
            stack.append(node)
            if len(stack) > MAX_DEPTH:
                raise ValueError("Layout depth exceeded")
        else:
            if not stack or stack[-1]["type"] not in ("row", "cell"):
                raise ValueError("Invalid panel placement")
            instance = attrs.pop("id", tag + "_" + str(len(specs) + 1))
            if not _ID.fullmatch(instance) or instance in ids or len(specs) >= MAX_PANELS:
                raise ValueError("Invalid or duplicate panel instance")
            ids.add(instance)
            specs.append((tag, instance, attrs))
            append({"type": "panel", "id": instance})

    text_between(raw[pos:])
    if stack or root is None or not root["children"] or not specs:
        raise ValueError("Incomplete view template")

    def normalize(row):
        children = row["children"]
        if not children:
            raise ValueError("Empty view row")
        explicit = [child for child in children if child["type"] == "cell"]
        if explicit and len(explicit) != len(children):
            raise ValueError("Mixed cells and direct row content")
        row["cells"] = explicit or [{"type": "cell", "attrs": {}, "children": children}]
        del row["children"]
        for cell in row["cells"]:
            if not cell["children"]:
                raise ValueError("Empty view cell")
            for child in cell["children"]:
                if child["type"] == "row":
                    normalize(child)

    for row in root["children"]:
        if row["type"] != "row":
            raise ValueError("Layout requires rows")
        normalize(row)
    title = root["attrs"].get("title", "View")
    if not title.strip():
        raise ValueError("Invalid layout title")
    return title, tuple(specs), root


def _template_path(path):
    if (type(path) is not str or len(path) > 1024
            or not path.endswith(".tmpl")):
        raise ValueError("Invalid selected template path")
    parts = path[:-5].split("/")
    if len(parts) > MAX_DEPTH or not all(_TEMPLATE_PART.fullmatch(p) for p in parts):
        raise ValueError("Invalid selected template path")
    return parts


def resolve_template(templates, path):
    """Expand selected .tmpl references, then use the existing layout parser.

    The trusted host supplies already-selected text, never filesystem access.
    Include src is relative to that selection's root, not to the current
    template or machine. Each included layout contributes its rows.
    """
    if type(templates) is not dict:
        raise ValueError("Selected template mapping required")
    remaining = MAX_TEMPLATE_BYTES
    visits = 0

    def expand(name, stack):
        nonlocal remaining, visits
        _template_path(name)
        if name in stack:
            raise ValueError("Template include cycle")
        visits += 1
        if len(stack) >= MAX_DEPTH or visits > MAX_NODES:
            raise ValueError("Template include limit exceeded")
        raw = templates.get(name)
        if type(raw) is not str:
            raise ValueError("Missing selected template")
        remaining -= len(raw.encode("utf-8"))
        if remaining < 0:
            raise ValueError("Template expansion too large")
        raw = raw.strip()
        first = _TAG.match(raw)
        if first is None or first[1] or first[2] not in ("layout", "row"):
            raise ValueError("Invalid included layout root")
        if first[2] == "row":
            raw = "<layout>" + raw + "</layout>"
        pieces = []
        pos = 0
        for match in _TAG.finditer(raw):
            closing, tag, tail = match.groups()
            if tag != "include":
                continue
            if closing:
                raise ValueError("Invalid template include")
            attrs = _attrs(tail)
            if set(attrs) != {"src"}:
                raise ValueError("Template include requires src")
            fragment = expand(attrs["src"], stack + (name,))
            # Each fragment has already been validated as a complete layout.
            # Only its inner rows are composed into the parent.
            tags = tuple(_TAG.finditer(fragment))
            pieces.extend((raw[pos:match.start()],
                           fragment[tags[0].end():tags[-1].start()]))
            pos = match.end()
        pieces.append(raw[pos:])
        result = "".join(pieces)
        parse_layout(result)
        # A reused pane must keep its identity when neighbouring panes move.
        # Existing standalone templates may still use positional default IDs.
        if stack or pos:
            for match in _TAG.finditer(result):
                if (not match[1] and match[2] not in ("layout", "row", "cell")
                        and "id" not in _attrs(match[3])):
                    raise ValueError("Composed panels require explicit IDs")
        return result

    return expand(path, ())


def project_site_tree(templates, page_ids):
    """Derive the existing SiteTree shape from selected .tmpl page identities.

    DWH supplies Page IDs; this projection does not invent canonical IDs.
    Templates with no Page identity are reusable fragments, not menu entries.
    The provisional index.tmpl convention provides each directory's main page.
    No stored navigation tree, implicit grant or public route is created here.
    """
    if (type(templates) is not dict or type(page_ids) is not dict
            or not 1 <= len(page_ids) <= MAX_SITE_PAGES):
        raise ValueError("Invalid selected site pages")
    nodes = {}
    identities = set()
    for template, identity in page_ids.items():
        parts = _template_path(template)
        if (type(identity) is not str
                or not _TEMPLATE_PART.fullmatch(identity) or identity in identities):
            raise ValueError("Invalid or duplicate Page identity")
        identities.add(identity)
        logical = "/" + "/".join(parts[:-1] if parts[-1] == "index" else parts)
        if logical in nodes:
            raise ValueError("Ambiguous site page path")
        title, _, _ = parse_layout(resolve_template(templates, template))
        nodes[logical] = ({"id": identity, "label": title.strip(), "path": logical,
                           "children": []}, parts[-1] == "index")
    if "/" not in nodes:
        raise ValueError("Missing site index")
    for logical in sorted(nodes):
        if logical == "/":
            continue
        parent = logical.rsplit("/", 1)[0] or "/"
        if parent not in nodes or not nodes[parent][1]:
            raise ValueError("Missing directory index")
        nodes[parent][0]["children"].append(nodes[logical][0])
    return nodes["/"][0]



def _declared_pages(templates):
    if type(templates) is not dict or len(templates) > MAX_SITE_PAGES:
        raise ValueError("Invalid selected template inventory")
    page_ids = {}
    for path in sorted(templates):
        _, _, tree = parse_layout(resolve_template(templates, path))
        if "id" in tree["attrs"]:
            page_ids[path] = tree["attrs"]["id"]
    return page_ids


def declared_site(templates):
    """Derive navigation from explicit Page IDs in selected layout roots.

    No id denotes a reusable template, not a navigation entry.
    """
    page_ids = _declared_pages(templates)
    return project_site_tree(templates, page_ids) if templates else None


def project_published_site(templates):
    """One detached public snapshot: navigation and layout, never bindings."""
    page_ids = _declared_pages(templates)
    tree = project_site_tree(templates, page_ids) if templates else None
    layouts = {}
    for path in page_ids:
        parts = _template_path(path)
        logical = "/" + "/".join(parts[:-1] if parts[-1] == "index" else parts)
        layouts[logical] = project_site_layout(templates, path)
    return {"tree": tree, "layouts": layouts}


def project_site_layout(templates, path):
    """Derive web geometry from the same resolver used by ViewEngine."""
    return project_web_layout(resolve_template(templates, path))


def project_web_layout(raw):
    """Derive #WEB layout geometry from the shared, validated .tmpl.

    The DWH provider must select the template and its authorized projector
    placements separately. Panel IDs join those placements; panel types,
    private attributes, bindings and commands are deliberately not exported.
    """
    _, _, tree = parse_layout(raw)

    def project(node):
        kind = node["type"]
        result = {"type": kind}
        if kind == "panel":
            result["id"] = node["id"]
        elif kind == "text":
            result["value"] = node["value"]
        else:
            key = {"row": "h", "cell": "w"}.get(kind)
            if key and key in node["attrs"]:
                result[key] = int(node["attrs"][key])
            children = "cells" if kind == "row" else "children"
            result[children] = [project(child) for child in node[children]]
        return result

    return project(tree)


def parse_template(raw):
    """Compatibility projection for callers that only need panel identities."""
    title, specs, _ = parse_layout(raw)
    return title, specs


# Allocation semantics adapted from 1.8 system/layout/render.py.
def _split(total, count):
    if not count:
        return []
    base, rem = divmod(total, count)
    return [base + (i < rem) for i in range(count)]


def _shrink(total, minima):
    if total <= 0:
        return [0] * len(minima)
    result = [0] * len(minima)
    for i in range(min(total, len(result))):
        result[i] = 1
    remaining = total - sum(result)
    while remaining and any(result[i] < n for i, n in enumerate(minima)):
        for i, n in enumerate(minima):
            if remaining and result[i] < n:
                result[i] += 1
                remaining -= 1
    return result


def _distribute(total, infos):
    minima = [max(1, item[0]) for item in infos]
    if total < sum(minima):
        return _shrink(total, minima)
    leftover = total - sum(minima)
    scalable = [i for i, item in enumerate(infos) if item[1]]
    if not scalable and minima:
        scalable = [len(minima) - 1]
    for i, extra in zip(scalable, _split(leftover, len(scalable))):
        minima[i] += extra
    return minima


def _allocate(total, nodes, key, infos=None):
    sizes = [None] * len(nodes)
    explicit, unspecified = [], []
    for i, node in enumerate(nodes):
        if key in node["attrs"]:
            pct = int(node["attrs"][key])
            sizes[i] = max(int(pct > 0), (total * pct + 50) // 100)
            explicit.append(i)
        else:
            unspecified.append(i)
    remaining = total - sum(sizes[i] for i in explicit)
    if remaining < 0:
        for i, size in zip(explicit, _shrink(total, [sizes[i] for i in explicit])):
            sizes[i] = size
        for i in unspecified:
            sizes[i] = 0
    elif unspecified:
        allocation = (_split(remaining, len(unspecified)) if infos is None else
                      _distribute(remaining, [infos[i] for i in unspecified]))
        for i, size in zip(unspecified, allocation):
            sizes[i] = size
    elif sizes:
        sizes[-1] += remaining
    return sizes


def _border(attrs):
    return attrs.get("border", "").lower() in ("1", "true", "yes", "on")


def plan_layout(tree, specs, panels, width, height):
    """Renderer-independent geometry. No terminal access or callback discovery."""
    if (type(width) is not int or type(height) is not int
            or not 0 <= width <= 8192 or not 0 <= height <= 8192):
        raise ValueError("Invalid viewport")
    attrs_by_id = {identity: attrs for _, identity, attrs in specs}
    by_id = dict(panels)
    placements = []

    def widths(row, w):
        return _allocate(w, row["cells"], "w")

    def measure(child, w):
        kind = child["type"]
        if kind == "text":
            return max(1, (len(child["value"]) + max(1, w) - 1) // max(1, w)), False
        if kind == "row":
            infos = [cell_measure(cell, cw) for cell, cw in zip(child["cells"], widths(child, w))]
            return max(item[0] for item in infos), any(item[1] for item in infos)
        identity = child["id"]
        border = 2 if _border(attrs_by_id[identity]) else 0
        method = getattr(by_id[identity], "measure", None)
        info = method(max(1, w - border)) if callable(method) else (1, True)
        if (type(info) is not tuple or len(info) != 2 or type(info[0]) is not int
                or not 1 <= info[0] <= 8192 or type(info[1]) is not bool):
            raise ValueError("Invalid panel measure contract")
        return info[0] + border, info[1]

    def cell_measure(cell, w):
        infos = [measure(child, w) for child in cell["children"]]
        return sum(item[0] for item in infos), any(item[1] for item in infos)

    def row_plan(row, x, y, w, h):
        if not w or not h:
            return
        cx = x
        for cell, cw in zip(row["cells"], widths(row, w)):
            if cw:
                children = cell["children"]
                # A nested row's h percentage is relative to its cell.
                # All other children use the same minimum/scalable allocation.
                sizing = [{"attrs": child["attrs"] if child["type"] == "row" else {}}
                          for child in children]
                heights = _allocate(h, sizing, "h",
                                    [measure(child, cw) for child in children])
                cy = y
                for child, ch in zip(children, heights):
                    if ch:
                        if child["type"] == "row":
                            row_plan(child, cx, cy, cw, ch)
                        elif child["type"] == "panel":
                            identity = child["id"]
                            placements.append((identity, dict(attrs_by_id[identity]), (cx, cy, cw, ch)))
                        else:
                            placements.append((None, {"text": child["value"]}, (cx, cy, cw, ch)))
                    cy += ch
            cx += cw

    rows = tree["children"]
    heights = _allocate(height, rows, "h", [measure(row, width) for row in rows])
    y = 0
    for row, h in zip(rows, heights):
        row_plan(row, 0, y, width, h)
        y += h
    return tuple(placements)


class PanelRegistry:
    """Trusted selected factories; view data cannot load Python code."""
    def __init__(self):
        self._factories = {}
        self._sealed = False

    def register(self, name, factory):
        if (self._sealed or type(name) is not str or not _ID.fullmatch(name)
                or name in ("layout", "row", "cell", "include") or name in self._factories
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
    def __init__(self, title, panels, tree, specs):
        self.title = title
        self._tree, self._specs = tree, specs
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

    def layout(self, width, height):
        self._active()
        return plan_layout(self._tree, self._specs, self._panels, width, height)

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

    def compose_site(self, templates, path):
        return self.compose(resolve_template(templates, path))

    def compose(self, template):
        title, specs, tree = parse_layout(template)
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
            return View(title, tuple(panels), tree, specs)
        except BaseException:
            _close(panels)
            raise


class ViewSession:
    """Named View instances owned by one host session.

    Navigation changes only the active View. Panel instances remain alive
    until session shutdown. Names are trusted composition, not file paths.
    """
    def __init__(self):
        self._views = {}
        self._stack = []
        self._closed = False

    def register(self, handle, view):
        _, parts = split_reference(handle, "|")
        if (self._closed or len(parts) != 1
                or not _ID.fullmatch(parts[0]) or handle in self._views
                or not isinstance(view, View) or view in self._views.values()):
            raise ValueError("Invalid View instance registration")
        view._active()
        self._views[handle] = view

    @property
    def handle(self):
        if self._closed or not self._stack:
            raise ValueError("No active View")
        return self._stack[-1]

    @property
    def current(self):
        return self._views[self.handle]

    def open(self, handle):
        if self._closed or handle not in self._views:
            raise ValueError("Unknown View instance")
        if handle in self._stack:
            raise ValueError("Recursive View navigation")
        self._stack.append(handle)

    def back(self):
        if self._closed or len(self._stack) < 2:
            return False
        self._stack.pop()
        return True

    def close(self):
        if self._closed:
            return
        self._closed = True
        self._stack.clear()
        _close(tuple(self._views.items()))
        self._views.clear()

