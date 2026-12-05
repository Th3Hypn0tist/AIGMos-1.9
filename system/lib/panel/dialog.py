# deps: []
# libs: []
# target: CP
"""Validate and execute declarative dialogs through an explicitly bound host.

No runtime or filesystem ownership. The caller supplies session-bound read
and dispatch capabilities. Synchronous use only in a host which owns input
and has no running cooperative scheduler to starve.
"""
import json
from pathlib import Path
from .modals import ModalManager

MAX_BYTES = 65536
MAX_OPTIONS = 4096
MAX_INTEGER = 999999999
FIELDS = {
    "select": ({"options"}, {"selected"}),
    "multiselect": ({"options"}, {"selected", "include_all", "all_label"}),
    "preview": ({"options", "preview"}, {"selected"}),
    "integer": (set(), {"default", "minimum", "maximum"}),
    "text": (set(), {"initial"}),
    "directory": (set(), {"initial"}),
    "progress": ({"render_lines", "is_done"}, {"poll_ms", "cancel"}),
}


def reference(value):
    return (type(value) is str and len(value) > 1 and value[0] in "$#"
            and all(part and all(c in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._"
                                 for c in part) for part in value[1:].split(":")))


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate dialog field")
        result[key] = value
    return result


def definition(raw):
    if type(raw) is not str or len(raw.encode("utf-8")) > MAX_BYTES:
        raise ValueError("Invalid dialog content")
    row = json.loads(raw, object_pairs_hook=_unique)
    if type(row) is not dict or type(row.get("type")) is not str or row["type"] not in FIELDS:
        raise ValueError("Unknown dialog type")
    required, optional = FIELDS[row["type"]]
    keys = set(row) - {"type", "title"}
    if not required <= keys or not keys <= required | optional or not _label(row.get("title")):
        raise ValueError("Invalid dialog fields")
    return row


def _label(value):
    return (type(value) is str and bool(value.strip())
            and len(value) <= MAX_BYTES
            and not any(ord(c) < 32 or ord(c) == 127 for c in value))


def _integer(value, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError("Invalid dialog integer")
    return value


def _lines(value):
    if (type(value) is not list or len(value) > MAX_OPTIONS
            or any(type(line) is not str or len(line) > MAX_BYTES
                   or any(ord(c) < 32 or ord(c) == 127 for c in line)
                   for line in value)):
        raise ValueError("Invalid dialog lines")
    return list(value)


def _options(value):
    if (type(value) is not list or not 1 <= len(value) <= MAX_OPTIONS
            or not all(_label(item) for item in value)
            or len(set(value)) != len(value)):
        raise ValueError("Invalid dialog options")
    return list(value)


def _selection(value, count):
    if type(value) is not list or len(value) > count:
        raise ValueError("Invalid dialog selection")
    result = [_integer(i, 0, count - 1) for i in value]
    if len(set(result)) != len(result):
        raise ValueError("Duplicate selection")
    return sorted(result)


class DialogSession:
    """One explicit host context, not a global dialog service.

    read(address) returns a CS-authorized payload; dispatch(line) executes
    ordinary CS. A renderer receives only checked data and bounded callbacks.
    """
    def __init__(self, owner, renderer, read, dispatch, modals=None):
        if not _label(owner) or not callable(read) or not callable(dispatch):
            raise ValueError("Invalid dialog session")
        self.owner = owner
        self.renderer = renderer
        self.read = read
        self.dispatch = dispatch
        self.modals = ModalManager() if modals is None else modals
        self.active = False

    def _value(self, value):
        return self.read(value) if reference(value) else value

    def _snapshot(self, row):
        kind = row["type"]
        data = {}
        if kind in ("select", "multiselect", "preview"):
            options = _options(self._value(row["options"]))
            data["options"] = options
            if kind == "multiselect":
                data["selected"] = _selection(row.get("selected", []), len(options))
                data["include_all"] = row.get("include_all", True)
                data["all_label"] = row.get("all_label", "All")
                if type(data["include_all"]) is not bool or not _label(data["all_label"]):
                    raise ValueError("Invalid All option")
            else:
                data["selected"] = _integer(row.get("selected", 0), 0, len(options) - 1)
            if kind == "preview":
                values = self._value(row["preview"])
                if type(values) is not list or len(values) != len(options):
                    raise ValueError("Invalid preview alignment")
                data["preview"] = [_lines(lines) for lines in values]
        elif kind == "integer":
            minimum = _integer(row.get("minimum", 1), 0, MAX_INTEGER)
            maximum = _integer(row.get("maximum", 999), minimum, MAX_INTEGER)
            data.update(minimum=minimum, maximum=maximum,
                        default=_integer(self._value(row.get("default", minimum)), minimum, maximum))
        elif kind in ("text", "directory"):
            initial = self._value(row.get("initial", "." if kind == "directory" else ""))
            if (type(initial) is not str or len(initial.encode("utf-8")) > MAX_BYTES
                    or "\x00" in initial or (kind == "directory" and
                        (not initial.strip() or "\r" in initial or "\n" in initial))):
                raise ValueError("Invalid initial value")
            data["initial"] = initial
        else:
            data["poll_ms"] = _integer(row.get("poll_ms", 200), 20, 60000)
            cancel = row.get("cancel")
            if cancel is not None and not _label(cancel):
                raise ValueError("Invalid cancel command")
            data["cancel"] = cancel
            # Validate both sources before opening the modal.
            _lines(self._value(row["render_lines"]))
            self._done(row)
        return data

    def _done(self, row):
        result = self._value(row["is_done"])
        if type(result) is not bool:
            raise ValueError("Invalid progress status")
        return result

    def run(self, address):
        if (not reference(address) or not address.startswith("#SETUPS:")
                or not address.endswith(".json") or self.active):
            raise ValueError("Invalid or nested dialog invocation")
        row = definition(self.read(address))
        data = self._snapshot(row)
        kind = row["type"]

        def unchanged():
            if definition(self.read(address)) != row:
                raise ValueError("Dialog definition changed")

        def progress():
            def lines():
                unchanged()
                return _lines(self._value(row["render_lines"]))

            def done():
                unchanged()
                return self._done(row)

            def cancel():
                unchanged()
                if not done():
                    self.dispatch(data["cancel"]).require_success()

            self.renderer.progress(row["title"], lines, done, data["poll_ms"],
                                   cancel if data["cancel"] is not None else None)
            return done()

        def interact():
            if kind == "progress":
                return progress()
            result = self.renderer.interact(kind, row["title"], data)
            if result is None:
                return None
            unchanged()
            if self._snapshot(row) != data:
                raise ValueError("Dialog inputs changed")
            if kind in ("select", "preview"):
                return _integer(result, 0, len(data["options"]) - 1)
            if kind == "multiselect":
                if type(result) is set:
                    result = list(result)
                return _selection(result, len(data["options"]))
            if kind == "integer":
                return _integer(result, data["minimum"], data["maximum"])
            if kind == "directory" and isinstance(result, Path):
                result = str(result)
            if (type(result) is not str or len(result.encode("utf-8")) > MAX_BYTES
                    or "\x00" in result or (kind == "directory" and
                        (not result.strip() or "\n" in result or "\r" in result))):
                raise ValueError("Invalid dialog result")
            return result

        self.active = True
        try:
            return self.modals.run(self.owner, kind, interact)
        finally:
            self.active = False
