# deps: []
# libs: ["PANEL_LIB", "ERROR"]
# target: CP
"""Keyboard layout authoring in the ordinary View host; no runtime or storage."""
import curses
import json
from system.lib.panel.model import ViewFrame
from system.lib.contracts.errors import Error
from system.view.cs_host import CONSOLE_BINDINGS, PANEL_STYLE, register_console_panels


PARTS = ("tree", "preview", "inspector", "status", "help")
DEFAULTS = {**CONSOLE_BINDINGS, "studio": {"part": "tree"}}
MEASURES = {"label": (1, False), "cs": (1, False), "monitor": (1, True),
            "studio": (1, True)}


class StudioSession:
    """One selected template, one draft, one explicit operator publish."""
    def __init__(self, execute, draft_type, symbol, path, use_draft, seed):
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
        self.inventory = self.call("site.tree")["templates"]
        self.symbol(path)
        if use_draft:
            self.open_source(path, self.call("get $studio:draft"))
        elif path in self.inventory:
            self.open_source(path, self.call("get " + self.symbol(path)))
        elif not self.inventory and path == "index.tmpl":
            self.open_source(path, seed)
            self.saved = ""
            self.status = "New root draft; not published"
        else:
            raise ValueError("Template not selected; open an existing page or create the root first")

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
        if name not in DEFAULTS:
            return {}
        fields = {key: (value,) for key, value in DEFAULTS[name].items()}
        if name == "studio":
            fields["part"] = PARTS
        return {**fields, **PANEL_STYLE}

    def _set_attr(self, text):
        key, sep, value = text.partition("=")
        if not sep or not key.strip():
            raise ValueError("Use parameter=value; empty value removes optional parameter")
        key = key.strip()
        name, attrs = self.draft.details(self.selection)
        # Distinguish a panel called row/cell from reserved container names.
        item = self.draft.items()[self._index(self.draft.items())]
        allowed = self._allowed(name) if item[1] == "panel" else {}
        if allowed:
            if key not in allowed or (value and value not in allowed[key]):
                raise ValueError("Parameter/value not selected")
            if not value and key in DEFAULTS[name]:
                raise ValueError("Required binding cannot be removed")
        self._edit(self.draft.attribute, self.selection, key, value or None,
                   {name: tuple(allowed)})

    def _resize(self, delta):
        name, attrs = self.draft.details(self.selection)
        key = {"row": "h", "cell": "w"}.get(name)
        if key is None:
            raise ValueError("Select row height or cell width")
        value = max(0, min(100, int(attrs.get(key, "50")) + delta))
        self._edit(self.draft.attribute, self.selection, key, str(value), {})

    def _save(self):
        raw = self.draft.raw
        self.execute("set $studio:draft " + json.dumps(raw, ensure_ascii=True)).require_success()
        self.saved = raw
        self.call("site.preview " + self.path + " draft")
        self.status = "Draft saved and validated; not published"

    def _publish(self):
        self._save()
        self.execute("site.publish " + self.path).require_success()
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
            if value not in DEFAULTS:
                raise ValueError("Choose a selected panel type")
            self._edit(self.draft.insert, self.selection, mode, value, DEFAULTS[value])
        elif mode == "attr":
            self._set_attr(value)
        elif mode == "open":
            if self.dirty:
                raise ValueError("Save the current draft first")
            self.inventory = self.call("site.tree")["templates"]
            if value not in self.inventory:
                raise ValueError("Template not selected")
            self.open_source(value, self.call("get " + self.symbol(value)))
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
            lines = (session.path + (" | unsaved" if session.dirty else ""), prompt)
        else:
            lines = ("Up/Down select | R Row | C Cell | A Panel | +/- Size | [ ] Reorder",
                     "E Attribute | M Mark/V Move | D Delete | U Undo | O Open | N New",
                     "S Save draft | P Publish twice | Esc Back")
        return ViewFrame(self.part, str(session.version), tuple(
            "".join(c if c.isprintable() else " " for c in line) for line in lines))

    def frame(self):
        return self.frame_for(36, 12)


def compose_studio(engine_type, registry_type, template, session, console):
    registry = registry_type()
    register_console_panels(registry, console)

    def create(attrs):
        binding = {key: value for key, value in attrs.items() if key not in PANEL_STYLE}
        if set(binding) != {"part"} or binding["part"] not in PARTS:
            raise ValueError("Unsupported Studio panel binding")
        return StudioPanel(session, binding["part"])

    registry.register("studio", create)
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
