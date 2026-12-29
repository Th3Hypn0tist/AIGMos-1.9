# deps: []
# libs: []
# target: MP
"""Volatile STATE adapter. A19-055 / A19-058.

UNLOCKED: JSON-compatible value domain and synchronous adapter ABI.
No file persistence, routing, authorization or other adapter imports.
Storage errors propagate to the owning STATE execution boundary.
"""


def _copy(value, active=None):
    kind = type(value)
    if value is None or kind in (bool, int, str):
        return value
    if kind is float:
        if value != value or value == float("inf") or value == -float("inf"):
            raise ValueError("Non-finite storage value")
        return value
    if kind not in (dict, list):
        raise ValueError("Unsupported storage value")
    if active is None:
        active = set()
    marker = id(value)
    if marker in active:
        raise ValueError("Cyclic storage value")
    active.add(marker)
    try:
        if kind is list:
            return [_copy(item, active) for item in value]
        result = {}
        for key in value:
            if type(key) is not str:
                raise ValueError("Storage object keys must be strings")
            result[key] = _copy(value[key], active)
        return result
    finally:
        active.remove(marker)


class MemAdapter:
    def __init__(self):
        self._store = {}
        self._closed = False

    def _ensure_open(self):
        if self._closed:
            raise RuntimeError("MEM adapter closed")

    def _check(self, symbol):
        self._ensure_open()
        if type(symbol) is not str or not symbol or "\x00" in symbol:
            raise ValueError("Invalid storage address")

    def get_entry(self, symbol):
        self._check(symbol)
        if symbol not in self._store:
            return False, None
        return True, _copy(self._store[symbol])

    def set(self, symbol, value):
        self._check(symbol)
        # Validate and detach before changing the current entry.
        copied = _copy(value)
        self._store[symbol] = copied

    def delete(self, symbol):
        self._check(symbol)
        self._store.pop(symbol, None)

    def list_symbols(self):
        self._ensure_open()
        return sorted(self._store)

    def list_entries(self, address):
        """List sorted distinct immediate child names under a relative scope.

        Empty scope is the mount root. Symbol keys remain opaque to storage
        operations; navigation projects only colon-delimited addressable keys.
        """
        if (type(address) is not str
                or any(c.isspace() or c == "\x00" for c in address)
                or (address and any(not part for part in address.split(":")))):
            raise ValueError("Invalid navigation address")
        prefix = address + ":" if address else ""
        children = set()
        for symbol in self.list_symbols():
            if (any(c.isspace() or c == "\x00" for c in symbol)
                    or any(not part for part in symbol.split(":"))):
                continue
            if symbol.startswith(prefix) and len(symbol) > len(prefix):
                children.add(symbol[len(prefix):].split(":", 1)[0])
        return sorted(children)

    def replace_tree(self, prefix, rows, admit):
        """Validate and admit the complete mutation before swapping the store."""
        self._ensure_open()
        if (type(prefix) is not str or "\x00" in prefix
                or type(rows) is not dict or not callable(admit)):
            raise ValueError("Invalid tree replacement")
        boundary = prefix + ":" if prefix else ""
        prepared = {}
        for key, value in rows.items():
            self._check(key)
            if key != prefix and not key.startswith(boundary):
                raise ValueError("Tree key outside scope")
            prepared[key] = _copy(value)
        affected = {key for key in self._store
                    if not prefix or key == prefix or key.startswith(boundary)}
        admit(tuple(sorted(affected - set(prepared))), tuple(sorted(prepared)))
        replacement = {key: value for key, value in self._store.items()
                       if key not in affected}
        replacement.update(prepared)
        self._store = replacement

    def close(self):
        self._store.clear()
        self._closed = True


def create_adapter():
    return MemAdapter()
