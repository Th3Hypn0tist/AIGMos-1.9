# deps: []
# libs: []
# target: BOTH
"""Volatile MEM adapter adapted from AIGMos 1.8 system/adapters/mem.py.

The 1.9 scheduler owns serialization; this adapter does not create threads,
perform I/O, or mirror data into persistent storage.
"""


def clone_value(value, active=None):
    """Copy inert supported values without a CPython deepcopy dependency."""
    kind = type(value)
    if value is None or kind in (bool, int, float, str, bytes):
        return value
    if kind not in (dict, list, tuple):
        raise TypeError("unsupported MEM value type")
    if active is None:
        active = set()
    identity = id(value)
    if identity in active:
        raise ValueError("cyclic MEM value")
    active.add(identity)
    try:
        if kind is dict:
            result = {}
            for key, item in value.items():
                if type(key) is not str:
                    raise TypeError("MEM mapping keys must be strings")
                result[key] = clone_value(item, active)
            return result
        items = [clone_value(item, active) for item in value]
        return tuple(items) if kind is tuple else items
    finally:
        active.remove(identity)


class MemAdapter:
    def __init__(self):
        self._store = {}

    def get(self, symbol):
        return clone_value(self._store.get(symbol))

    def contains(self, symbol):
        return symbol in self._store

    def set(self, symbol, value):
        # Validate/copy first; failed writes cannot change stored data.
        self._store[symbol] = clone_value(value)

    def delete(self, symbol):
        self._store.pop(symbol, None)

    def list_symbols(self):
        return sorted(self._store)
