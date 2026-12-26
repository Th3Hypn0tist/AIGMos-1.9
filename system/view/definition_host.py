# deps: []
# libs: ["PANEL_LIB", "ERROR"]
# target: CP
"""Shared local definition editor. CS owns data, validation and publication."""
import curses
import json
import re
import secrets
from system.lib.panel.model import ViewFrame
from system.lib.contracts.errors import Error

_NAME = re.compile(r"[A-Za-z0-9_-]+(?:[.:][A-Za-z0-9_-]+)*\Z")
_LIMIT = 32768
_MODES = {"routine": "#R", "prompt": "#P", "tool": "#T", "mcp": "#MCP", "memory": "$project"}


def _unique_pairs(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("Duplicate JSON member")
        value[key] = item
    return value


class DefinitionSession:
    """One explicit definition at a time; no runner invocation or model output."""
    def __init__(self, execute, mode, name):
        if mode not in _MODES or type(name) is not str or len(name) > 512 or not _NAME.fullmatch(name):
            raise ValueError("Invalid definition selection")
        self.execute, self.mode, self.name = execute, mode, name
        if mode in ("tool", "mcp") and "." in name:
            raise ValueError("Select an exact definition, not a document member")
        if mode == "mcp" and len(name.split(":")) != 2:
            raise ValueError("Select MCP provider:instance")
        if mode == "memory":
            parts = name.split(":")
            if len(parts) != 2 or "." in parts[0]:
                raise ValueError("Select project:key")
            self.address = "$project:" + parts[0] + ":memory:" + parts[1]
        else:
            self.address = _MODES[mode] + ":" + name
        self.readonly = mode in ("routine", "prompt", "tool") and (
            name == "system" or name.startswith("system:"))
        if mode in ("routine", "prompt", "tool") and name == "system":
            raise ValueError("Select an exact definition, not the System root")
        if mode == "tool" and name.split(":")[0].casefold() == "system" and not self.readonly:
            raise ValueError("Reserved System tool namespace")
        result = execute("cat " + self.address)
        if result.is_failure():
            if result.error.record["code"] != "STATE_MISSING" or self.readonly:
                result.require_success()
            value = ({"endpoint": "http://127.0.0.1:9999/mcp", "tools": []} if mode == "mcp"
                     else {} if mode == "tool" else None if mode == "memory"
                     else [] if mode == "routine" else "")
            self.saved = None
        else:
            value = result.require_success().value
            self.saved = self.format(value)
        self.text = self.format(value)
        if len(self.text.encode("utf-8")) > _LIMIT:
            raise ValueError("Definition exceeds editor size limit")
        self.cursor = len(self.text)
        self.status = "System original (read only)" if self.readonly else "F2 / Ctrl-S save | Esc return"
        if self.mode == "mcp":
            self.status += " | F5 discover"
        self.version = 0
        self.confirm = False

    def format(self, value):
        if self.mode == "routine":
            if type(value) is not list or any(type(step) is not str for step in value):
                raise ValueError("Routine must be an ordered CS list")
            return json.dumps(value, ensure_ascii=False, indent=2)
        if self.mode in ("tool", "mcp", "memory"):
            if self.mode != "memory" and type(value) is not dict:
                raise ValueError("Definition must be a JSON object")
            return json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)
        if type(value) is not str:
            raise ValueError("Prompt must be text")
        return value

    def value(self):
        if self.mode == "routine":
            value = json.loads(self.text, object_pairs_hook=_unique_pairs)
            self.format(value)
            if not value:
                raise ValueError("Routine must contain at least one CS step")
            return value
        if self.mode in ("tool", "mcp", "memory"):
            value = json.loads(self.text)
            self.format(value)
            return value
        return self.text

    def save(self):
        if self.readonly:
            raise ValueError("System definitions are read only")
        data = self.value()
        # Validate a detached draft through the existing TER command.
        # This is local single-editor scope, not an installed/admitted routine.
        encoded = json.dumps(data, ensure_ascii=True, allow_nan=False)
        if len(encoded.encode("utf-8")) > 60000:
            raise ValueError("Definition exceeds CS input limit")
        if self.mode == "routine":
            temporary = "$definition_editor:routine:" + secrets.token_hex(16)
            self.execute("set " + temporary + " " + encoded).require_success()
            try:
                self.execute("run.validate " + temporary).require_success()
            finally:
                self.execute("delete " + temporary).require_success()
        if self.mode in ("tool", "mcp"):
            request = json.dumps({"symbol": self.address, "definition": data}, ensure_ascii=True, allow_nan=False)
            self.execute(self.mode + ".save " + request).require_success()
        else:
            self.execute("set " + self.address + " " + encoded).require_success()
        self.saved = self.text
        self.status = ("Saved project memory" if self.mode == "memory" else
                       "Saved definition; not installed or executed")

    def key(self, key):
        self.version += 1
        if key == "\x1b":
            if self.text != self.saved and not self.readonly and not self.confirm:
                self.confirm = True
                self.status = "Unsaved definition. Esc again discards it."
                return True
            return False
        self.confirm = False
        if key == curses.KEY_F5 and self.mode == "mcp":
            try:
                if self.text != self.saved:
                    raise ValueError("Save the selected MCP definition before discovery")
                found = self.execute("mcp.discover " + self.address).require_success().value
                self.status = "Discovered: " + ", ".join(row["name"] for row in found["tools"])
                if found["missing"]:
                    self.status += " | Missing: " + ", ".join(found["missing"])
            except (ValueError, Error) as error:
                self.status = error.record["message"] if isinstance(error, Error) else str(error)
            return True
        if key in ("\x13", curses.KEY_F2):
            try:
                self.save()
            except (ValueError, Error) as error:
                self.status = error.record["message"] if isinstance(error, Error) else str(error)
            return True
        if key == curses.KEY_LEFT:
            self.cursor = max(0, self.cursor-1)
        elif key == curses.KEY_RIGHT:
            self.cursor = min(len(self.text), self.cursor+1)
        elif key == curses.KEY_HOME:
            self.cursor = self.text.rfind("\n", 0, self.cursor)+1
        elif key == curses.KEY_END:
            end = self.text.find("\n", self.cursor)
            self.cursor = len(self.text) if end < 0 else end
        elif key in (curses.KEY_UP, curses.KEY_DOWN):
            start = self.text.rfind("\n", 0, self.cursor)+1
            column = self.cursor-start
            if key == curses.KEY_UP and start:
                end = start-1
                begin = self.text.rfind("\n", 0, end)+1
                self.cursor = min(end, begin+column)
            elif key == curses.KEY_DOWN:
                end = self.text.find("\n", self.cursor)
                if end >= 0:
                    next_end = self.text.find("\n", end+1)
                    self.cursor = min(len(self.text) if next_end < 0 else next_end, end+1+column)
        elif not self.readonly:
            if key in (curses.KEY_BACKSPACE, "\b", "\x7f") and self.cursor:
                self.text = self.text[:self.cursor-1] + self.text[self.cursor:]
                self.cursor -= 1
            elif key == curses.KEY_DC:
                self.text = self.text[:self.cursor] + self.text[self.cursor+1:]
            elif isinstance(key, str) and (key.isprintable() or key in ("\n", "\r")):
                c = "\n" if key == "\r" else key
                candidate = self.text[:self.cursor] + c + self.text[self.cursor:]
                if len(candidate.encode("utf-8")) <= _LIMIT:
                    self.text = candidate
                    self.cursor += 1
        return True

    def lines(self, height):
        line = self.text.count("\n", 0, self.cursor)
        column = self.cursor-(self.text.rfind("\n", 0, self.cursor)+1)
        rows = self.text.split("\n")
        count = max(1, height)
        start = max(0, line-count+1)
        result = []
        for i, contents in enumerate(rows[start:start+count], start):
            if i == line:
                contents = contents[:column] + "▏" + contents[column:]
            result.append(contents)
        return tuple(result)


class DefinitionPanel:
    kind = "editor"

    def __init__(self, session, part):
        self.session, self.part = session, part

    def measure(self, width):
        return (1, self.part == "body")

    def frame_for(self, width, height):
        s = self.session
        if self.part == "body":
            lines = s.lines(height)
        else:
            marker = ("> " if s.workspace_active else "  ") if hasattr(s, "workspace_active") else ""
            lines = (marker + s.address + (" [modified]" if s.text != s.saved else ""), s.status)
            if getattr(s, "workspace_active", False):
                lines += ("F6 next editor | Esc exit workbench",)
        return ViewFrame(self.part, str(s.version), tuple(
            "".join(c if c.isprintable() else " " for c in line) for line in lines))

    def frame(self):
        return self.frame_for(80, 20)


def register_definition_panels(registry, sessions):
    """One trusted factory for independent selected definition sessions."""
    if (type(sessions) is not dict or not sessions or
            any(mode != session.mode for mode, session in sessions.items())):
        raise ValueError("Invalid selected definition sessions")

    def create(attrs):
        binding = {key: value for key, value in attrs.items()
                   if key not in ("border", "align", "flow")}
        if (set(binding) != {"mode", "part"} or binding["mode"] not in sessions
                or binding["part"] not in ("body", "status")):
            raise ValueError("Unselected definition panel binding")
        return DefinitionPanel(sessions[binding["mode"]], binding["part"])

    registry.register("editor", create)


def compose_definition(engine_type, registry_type, template, session):
    registry = registry_type()
    register_definition_panels(registry, {session.mode: session})
    registry.seal()
    view = engine_type(registry).compose(template)
    try:
        if sorted(view.panel(key).part for key, _ in view.frames()) != ["body", "status"]:
            raise ValueError("Definition editor requires body and status")
        return view
    except BaseException:
        view.close()
        raise
