# deps: ["HC.STATE"]
# libs: []
# target: BOTH
"""Hardcore write-only INPUT binding. No parser, STATE reader or transport."""

from .state.symbols import validate_key


class InputGate:
    def __init__(self, write_mem, root="$I"):
        if root != "$I":
            # #I requires the selected structured Core module, not a fallback.
            raise ValueError("minimal INPUT requires $I; #I is not implemented")
        if not callable(write_mem):
            raise TypeError("missing INPUT MEM binding")
        self._write_mem = write_mem

    def write(self, key, value):
        # Key is relative; cannot supply a symbol in another namespace.
        validate_key(key)
        self._write_mem("$I:" + key, value)
