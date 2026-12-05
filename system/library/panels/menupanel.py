# deps: []
# libs: ["PANEL_LIB"]
# target: CP
"""Transient projection of the #SETUPS directory tree via ordinary CS.

The selected host supplies its session-bound executor. No adapter handles,
filesystem, callback discovery, permissions, or direct writes.
"""
import json
from system.lib.panel.tab_registry import TabDefinition, TabRegistry
from system.lib.panel.model import ViewFrame


MAX_DEPTH = 64
MAX_NODES = 8192
MAX_DEFINITION_BYTES = 65536
NUMBERS = "1234567890"


def _segment(value):
    return (type(value) is str and bool(value)
            and not value.startswith(".") and not value.endswith(".")
            and all(c in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._"
                    for c in value))


def _text(value):
    return (type(value) is str and bool(value) and value == value.strip()
            and not any(ord(c) < 32 or ord(c) == 127 for c in value))


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate menu definition key")
        result[key] = value
    return result


def _read_definition(raw):
    if type(raw) is not str or len(raw.encode("utf-8")) > MAX_DEFINITION_BYTES:
        raise ValueError("Invalid menu definition content")
    row = json.loads(raw, object_pairs_hook=_unique)
    if (type(row) is not dict or set(row) != {"label", "shortcut", "command", "order"}
            or not all(_text(row[k]) for k in ("label", "shortcut", "command"))
            or any(c.isspace() for c in row["shortcut"])
            or type(row["order"]) is not int):
        raise ValueError("Invalid menu definition")
    return row


class MenuPanel:
    def __init__(self, root, execute):
        parts = root.split(":") if type(root) is str else ()
        if (len(parts) != 3 or parts[:2] != ["#SETUPS", "menupanel"]
                or not _segment(parts[2]) or not callable(execute)):
            raise ValueError("Invalid MenuPanel binding")
        self.root = root
        self._execute = execute
        self._tabs = TabRegistry()
        self._actions = {}
        self._parent = None

    def _read(self, line):
        outcome = self._execute(line)
        outcome.require_success()
        if not outcome.payload_present:
            raise ValueError("Menu read has no payload")
        return outcome.value

    def _children(self, path):
        rows = self._read("ls " + path)
        if (type(rows) is not list or len(rows) > MAX_NODES
                or not all(_segment(row) for row in rows)
                or len(set(rows)) != len(rows)):
            raise ValueError("Invalid menu hierarchy")
        return sorted(rows)

    def _definition(self, address):
        if self._children(address):
            raise ValueError("Menu file also contains children")
        return _read_definition(self._read("get " + address))

    def refresh(self):
        """Bounded detached projection; failed refresh clears it."""
        self._tabs = TabRegistry()
        self._actions = {}
        self._parent = None
        tabs = TabRegistry()
        actions = {}
        count = 0

        def visit(path, parent, depth):
            nonlocal count
            if depth > MAX_DEPTH:
                raise ValueError("Menu depth exceeded")
            folders, leaves = [], []
            children = self._children(path)
            count += len(children)
            if count > MAX_NODES:
                raise ValueError("Menu size exceeded")
            for name in children:
                address = path + ":" + name
                if name.endswith(".json"):
                    if parent is None:
                        raise ValueError("Main menu requires folder groups")
                    leaves.append((address, self._definition(address)))
                else:
                    folders.append((name, address))
            if len(folders) > len(NUMBERS):
                raise ValueError("Too many numbered menu groups")
            for i, (name, address) in enumerate(folders):
                tabs.register(TabDefinition(address, name, parent, NUMBERS[i], i))
                visit(address, address, depth + 1)
            for i, (address, row) in enumerate(sorted(
                    leaves, key=lambda item: (item[1]["order"], item[0]))):
                tabs.register(TabDefinition(address, row["label"], parent,
                                            row["shortcut"], len(folders) + i))
                actions[address] = row

        visit(self.root + ":menu", None, 0)
        if not tabs.children():
            raise ValueError("Empty main menu")
        self._tabs, self._actions = tabs, actions
        return self.children()

    def children(self):
        return self._tabs.children(self._parent)

    @property
    def at_root(self):
        return self._parent is None

    def back(self):
        if self._parent is not None:
            self._parent = self._tabs.get(self._parent).parent
        return self.children()

    def select(self, shortcut):
        tab = self._tabs.resolve_child_shortcut(self._parent, shortcut)
        if tab is None:
            raise ValueError("Unknown menu shortcut")
        if tab.id not in self._actions:
            self._parent = tab.id
            return None
        expected = self._actions[tab.id]
        current = self._definition(tab.id)
        if current != expected:
            raise ValueError("Menu definition changed; refresh required")
        return self._execute(current["command"])

    def frame(self):
        path = self._tabs.path(self._parent) if self._parent else ()
        title = " / ".join(tab.label for tab in path) or self.root.split(":")[-1]
        return ViewFrame(title, "", tuple(
            tab.shortcut + ". " + tab.label for tab in self.children()))
