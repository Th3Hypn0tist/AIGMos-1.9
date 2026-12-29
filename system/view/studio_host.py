# deps: []
# libs: ["PANEL_LIB", "ERROR"]
# target: CP
"""Keyboard layout authoring in the ordinary View host; no runtime or storage."""
import curses
import json
from system.lib.panel.model import ViewFrame
from system.lib.contracts.errors import Error
from system.view.cs_host import register_console_panels
from system.lib.panel.catalog import DEFAULTS, PANEL_STYLE, PARTS, allowed
MEASURES = {"label": (1, False), "cs": (1, False), "monitor": (1, True),
            "studio": (1, True)}


class StudioSession:
    """One selected template, its own draft, one explicit operator publish."""
    def __init__(self, execute, draft_type, symbol, path, use_draft):
        self.execute, self.draft_type, self.symbol = execute, draft_type, symbol
        self.path = ""
        self.draft = None
        self.saved = ""
        self.selection = ()
        self.mark = None
        self.undo = None
        self.prompt = None
        self.input = ""
        self.status = ""
        self.confirm = None
        self.version = 0
        self.open_selected(path, use_draft)

    def open_selected(self, path, use_draft=False):
        self.symbol(path)
        projection = self.call("site.open " + path + (" draft" if use_draft else ""))
        self.open_source(path, projection["draft"]["raw"])
        self.inventory = projection["templates"]
        self.editor_raw = projection["editor"]["raw"]
        if not projection["saved"]:
            self.saved = ""
            self.status = "New root draft; not published"

    def call(self, line):
        return self.execute(line).require_success().value

    def open_source(self, path, raw):
        self.symbol(path)
        # Reused fragments remain separate source templates. Do not silently flatten.
        draft = self.draft_type(raw)
        self.path, self.draft, self.saved = path, draft, raw
        self.selection, self.mark, self.undo = (), None, None
        self.status = "Opened " + path

    @property
    def dirty(self):
        return self.draft.raw != self.saved

    def _index(self, items):
        return next((i for i, item in enumerate(items) if item[0] == self.selection), 0)

    def _edit(self, operation, *args):
        old = self.draft.raw
        self.selection = operation(*args)
        self.undo = old
        self.status = "Draft changed"

    def _allowed(self, name):
        return allowed(name)

    def _set_attr(self, text):
        key, sep, value = text.partition("=")
        if not sep or not key.strip():
            raise ValueError("Use parameter=value; empty value removes optional parameter")
        key = key.strip()
        self._edit(self.draft.apply, {"op": "attribute", "path": list(self.selection),
                                      "key": key, "value": value or None})

    def _resize(self, delta):
        name, attrs = self.draft.details(self.selection)
        key = {"row": "h", "cell": "w"}.get(name)
        if key is None:
            raise ValueError("Select row height or cell width")
        value = max(0, min(100, int(attrs.get(key, "50")) + delta))
        self._edit(self.draft.attribute, self.selection, key, str(value), {})

    def _save(self):
        raw = self.draft.raw
        target = "$studio:drafts:" + self.symbol(self.path)[len("#SITE:"):]
        self.execute("set " + target + " " + json.dumps(raw, ensure_ascii=True)).require_success()
        self.saved = raw
        self.status = "Draft saved and validated; not published"

    def _publish(self):
        self._save()
        self.execute("site.publish " + json.dumps({"path": self.path, "raw": self.draft.raw},
                                                  ensure_ascii=True)).require_success()
        self.inventory = self.call("site.tree")["templates"]
        self.status = "Published " + self.path

    def _new(self, text):
        args = text.split()
        if len(args) not in (1, 2):
            raise ValueError("Use path.tmpl [explicit-page-id]; omit ID for reusable fragment")
        path = args[0]
        self.symbol(path)
        if path in self.inventory:
            raise ValueError("Template already exists")
        if self.dirty:
            raise ValueError("Save the current draft first")
        if len(args) == 2:
            identity = args[1]
            if not identity or not identity[0].isascii() or not identity[0].isalnum() or any(
                    not c.isascii() or not (c.isalnum() or c in "_-") for c in identity):
                raise ValueError("Invalid explicit Page ID")
            attrs = ' id="' + identity + '" title="' + identity + '"'
        else:
            attrs = ""
        self.open_source(path, "<layout" + attrs +
                         '><row><monitor id="monitor" target="|"></row></layout>')
        self.saved = ""
        self.status = "New template draft"

    def _finish_prompt(self):
        mode, value = self.prompt, self.input.strip()
        self.prompt, self.input = None, ""
        if mode in ("row", "cell", "panel"):
            self._edit(self.draft.apply, {"op": "insert", "path": list(self.selection),
                                          "mode": mode, "kind": value})
        elif mode == "attr":
            self._set_attr(value)
        elif mode == "open":
            if self.dirty:
                raise ValueError("Save the current draft first")
            self.inventory = self.call("site.tree")["templates"]
            if value not in self.inventory:
                raise ValueError("Template not selected")
            self.open_selected(value)
        elif mode == "new":
            self._new(value)

    def key(self, key):
        """Return False to leave Studio. All writes still use ordinary CS."""
        self.version += 1
        try:
            if self.prompt:
                if key == "\x1b":
                    self.prompt, self.input = None, ""
                elif key in ("\n", "\r", curses.KEY_ENTER):
                    self._finish_prompt()
                elif key in ("\b", "\x7f", curses.KEY_BACKSPACE):
                    self.input = self.input[:-1]
                elif isinstance(key, str) and key.isprintable() and len(self.input) < 1024:
                    self.input += key
                return True
            if key == "\x1b":
                if self.dirty and self.confirm != "exit":
                    self.confirm = "exit"
                    self.status = "Unsaved changes. Esc again discards them; S saves draft"
                    return True
                return False
            if key in ("p", "P"):
                if self.confirm == "publish":
                    self.confirm = None
                    self._publish()
                else:
                    self.confirm = "publish"
                    self.status = "Press P again to validate and publish this template"
                return True
            self.confirm = None
            items = self.draft.items()
            index = self._index(items)
            if key in (curses.KEY_UP, curses.KEY_DOWN):
                index = max(0, min(len(items)-1, index + (-1 if key == curses.KEY_UP else 1)))
                self.selection = items[index][0]
            elif isinstance(key, str) and key.lower() in ("r", "c", "a", "e", "o", "n"):
                self.prompt = {"r": "row", "c": "cell", "a": "panel", "e": "attr",
                               "o": "open", "n": "new"}[key.lower()]
                self.input = ""
            elif key in ("+", "-"):
                self._resize(5 if key == "+" else -5)
            elif key in ("[", "]"):
                self._edit(self.draft.reorder, self.selection, -1 if key == "[" else 1)
            elif key in ("d", "D"):
                self._edit(self.draft.remove, self.selection)
                self.mark = None
            elif key in ("m", "M"):
                if items[index][1] != "panel":
                    raise ValueError("Select a panel to mark")
                self.mark = self.draft.details(self.selection)[1]["id"]
                self.status = "Marked #" + self.mark + "; select a destination cell and press V"
            elif key in ("v", "V"):
                source = next((path for path, kind, _ in items if kind == "panel" and
                               self.draft.details(path)[1]["id"] == self.mark), None)
                if source is None:
                    raise ValueError("No marked panel")
                self._edit(self.draft.move_panel, source, self.selection)
                self.mark = None
            elif key in ("u", "U") and self.undo is not None:
                self.draft, self.undo = self.draft_type(self.undo), None
                self.selection, self.mark = (), None
                self.status = "Undid last edit"
            elif key in ("s", "S"):
                self._save()
        except (ValueError, Error) as error:
            self.status = ("Rejected: " + error.record["message"] if isinstance(error, Error)
                           else str(error))
        return True

    def tree_lines(self, height):
        items = self.draft.items()
        index = self._index(items)
        count = max(1, height-2)
        start = max(0, min(index-count//2, max(0, len(items)-count)))
        return ("Template tree", self.path, *(
            ("> " if i == index else "  ") + "  " * len(path) + label
            for i, (path, _, label) in enumerate(items[start:start+count], start)))

    def inspector_lines(self):
        name, attrs = self.draft.details(self.selection)
        values = [name, *(key + "=" + value for key, value in attrs.items())]
        if self.mark:
            values += ["Marked #" + self.mark]
        values += ["", "Selected panel types", *DEFAULTS]
        allowed = self._allowed(name)
        if allowed:
            values += ["", "Parameters", *(key + ": " + "/".join(choices)
                                          for key, choices in allowed.items())]
        if self.prompt == "open":
            values += ["", "Selected templates", *self.inventory]
        return tuple(values)

    def preview_lines(self, width, height):
        width, height = min(100, max(1, width)), min(40, max(1, height-1))
        grid = [[" "] * width for _ in range(height)]
        selected_id = self.draft.details(self.selection)[1].get("id")
        for identity, attrs, (x, y, w, h) in self.draft.geometry(width, height, MEASURES):
            # Draw only the placements from the shared layout planner, never
            # allocate a second geometry tree or instantiate executable panels.
            char = "*" if identity == selected_id and identity is not None else "-"
            for yy in (y, y+h-1):
                for xx in range(x, x+w):
                    grid[yy][xx] = char
            for yy in range(y, y+h):
                for xx in (x, x+w-1):
                    grid[yy][xx] = "|" if char == "-" else "*"
            label = identity or attrs.get("text", "")
            yy = y+h//2
            offset = x+1 if w > 2 else x
            for i, c in enumerate(label[:max(0, w-2)]):
                grid[yy][offset+i] = c if c.isprintable() else " "
        return ("Geometry preview", *("".join(row) for row in grid))


class StudioPanel:
    kind = "studio"

    def __init__(self, session, part):
        self.session, self.part = session, part

    def measure(self, width):
        return (2, self.part in ("tree", "preview", "inspector"))

    def frame_for(self, width, height):
        session = self.session
        if self.part == "tree":
            lines = session.tree_lines(height)
        elif self.part == "preview":
            lines = session.preview_lines(width, height)
        elif self.part == "inspector":
            lines = session.inspector_lines()
        elif self.part == "status":
            prompt = (session.prompt + "> " + session.input) if session.prompt else session.status
            marker = ("> " if session.workspace_active else "  ") if hasattr(session, "workspace_active") else ""
            lines = (marker + session.path + (" | unsaved" if session.dirty else ""), prompt)
            if getattr(session, "workspace_active", False):
                lines += ("F6 next editor | Esc exit workbench",)
        else:
            lines = ("Up/Down select | R Row | C Cell | A Panel | +/- Size | [ ] Reorder",
                     "E Attribute | M Mark/V Move | D Delete | U Undo | O Open | N New",
                     "S Save draft | P Publish twice | Esc Back")
        return ViewFrame(self.part, str(session.version), tuple(
            "".join(c if c.isprintable() else " " for c in line) for line in lines))

    def frame(self):
        return self.frame_for(36, 12)


def register_layout_panels(registry, session):
    """Select the existing layout editor panes within any trusted View."""

    def create(attrs):
        binding = {key: value for key, value in attrs.items() if key not in PANEL_STYLE}
        if set(binding) != {"part"} or binding["part"] not in PARTS:
            raise ValueError("Unsupported Studio panel binding")
        return StudioPanel(session, binding["part"])

    registry.register("studio", create)


def compose_studio(engine_type, registry_type, template, session, console):
    registry = registry_type()
    register_console_panels(registry, console)
    register_layout_panels(registry, session)
    registry.seal()
    view = engine_type(registry).compose(template)
    try:
        parts = [view.panel(identity).part for identity, _ in view.frames()
                 if view.panel(identity).kind == "studio"]
        if len(parts) != len(view.frames()) or sorted(parts) != sorted(PARTS):
            raise ValueError("Studio requires one of each selected editor pane")
        return view
    except BaseException:
        view.close()
        raise


class WorkspaceSession:
    """Input focus only: independent editor sessions keep their own state."""
    def __init__(self, view, controllers):
        if not controllers:
            raise ValueError("No selected workspace editors")
        self.view, self.controllers = view, tuple(controllers)
        self.index, self.confirm = 0, False
        self._focus()

    def _focus(self):
        for i, controller in enumerate(self.controllers):
            controller.workspace_active = i == self.index
            controller.confirm = None if isinstance(controller, StudioSession) else False
            controller.version += 1
        for identity, _ in self.view.frames():
            panel = self.view.panel(identity)
            if panel.session is self.controllers[self.index]:
                self.view.focus(identity)
                return
        raise ValueError("Selected editor has no pane")

    def key(self, key):
        current = self.controllers[self.index]
        if key == curses.KEY_F6:
            self.confirm = False
            self.index = (self.index + 1) % len(self.controllers)
            self._focus()
            return True
        if key == "\x1b" and not getattr(current, "prompt", None):
            dirty = any((controller.dirty if isinstance(controller, StudioSession)
                         else controller.text != controller.saved and not controller.readonly)
                        for controller in self.controllers)
            if dirty and not self.confirm:
                self.confirm = True
                current.status = "Unsaved editor changes. Esc again discards all."
                current.version += 1
                return True
            return False
        self.confirm = False
        current.key(key)
        return True


def compose_workspace(engine_type, registry_type, template, layout, definitions):
    """Reuse the actual editor factories under one ordinary ViewEngine."""
    from system.view.definition_host import register_definition_panels
    registry = registry_type()
    register_layout_panels(registry, layout)
    register_definition_panels(registry, definitions)
    registry.seal()
    view = engine_type(registry).compose(template)
    try:
        # A view can arrange its panes freely, but cannot instantiate an
        # editor without its selected controller or lose required parts.
        groups = {}
        for identity, _ in view.frames():
            pane = view.panel(identity)
            groups.setdefault(pane.session, []).append(pane.part)
        expected = {layout: sorted(PARTS)}
        expected.update({controller: ["body", "status"] for controller in definitions.values()})
        if {session: sorted(parts) for session, parts in groups.items()} != expected:
            raise ValueError("Incomplete workspace editor pane selection")
        return view, WorkspaceSession(view, [layout, *definitions.values()])
    except BaseException:
        view.close()
        raise
