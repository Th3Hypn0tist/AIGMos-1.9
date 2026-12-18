# deps: ["HC.STATE.MEM"]
# libs: []
# target: BOTH
"""Private STATE service, adapting the 1.8 StateRequest and StateEngine.

Only trusted Hardcore composition may hold this object. CS will use its
general operations; TER can be given a read-only interface and INPUT receives
only the restricted callback. Python object privacy is not a security sandbox.
No actual CS, AccessCore, BOOT or TER implementation is asserted here.
"""

from .memory import MemAdapter, clone_value
from .symbols import validate_symbol, contains_symbol


class StateEngine:
    def __init__(self, mounts=None):
        self._mem = MemAdapter()
        routes = {} if mounts is None else dict(mounts)
        for prefix, adapter in routes.items():
            validate_symbol(prefix, allow_root=True)
            for method in ("get", "contains", "set", "delete", "list_symbols"):
                if not callable(getattr(adapter, method, None)):
                    raise TypeError("invalid mount adapter: " + prefix)
        # Bindings are frozen for this instance. BOOT/restart replaces it.
        self._mounts = tuple(sorted(routes.items(), key=lambda item: -len(item[0])))
        self._metadata = {}
        self._sequence = 0

    def _resolve(self, symbol):
        validate_symbol(symbol)
        for prefix, adapter in self._mounts:
            if contains_symbol(prefix, symbol):
                return adapter
        if symbol[0] == "#":
            raise ValueError("structured STATE mount is not selected")
        return self._mem

    def read_state(self, symbol):
        return clone_value(self._resolve(symbol).get(symbol))

    def contains(self, symbol):
        return self._resolve(symbol).contains(symbol)

    def _validate_writer(self, writer, op):
        if type(writer) is not str or not writer or type(op) is not str or not op:
            raise ValueError("STATE writer and operation identity required")

    def _record(self, symbol, writer, op):
        self._sequence += 1
        self._metadata[symbol] = (self._sequence, writer, op)

    def write_state(self, symbol, value, writer, op="set"):
        self._validate_writer(writer, op)
        adapter = self._resolve(symbol)
        payload = clone_value(value)
        adapter.set(symbol, payload)
        self._record(symbol, writer, op)

    def delete_state(self, symbol, writer, op="delete"):
        self._validate_writer(writer, op)
        self._resolve(symbol).delete(symbol)
        self._record(symbol, writer, op)

    def read_record(self, symbol):
        adapter = self._resolve(symbol)
        exists = adapter.contains(symbol)
        write_id, writer, op = self._metadata.get(symbol, (0, None, None))
        return {
            "exists": exists,
            "value": clone_value(adapter.get(symbol)) if exists else None,
            "write_id": write_id,
            "writer": writer,
            "op": op,
        }

    def list_symbols(self):
        visible = set()
        for adapter in (self._mem,) + tuple(item[1] for item in self._mounts):
            for symbol in adapter.list_symbols():
                # Do not expose records belonging to another route.
                if self._resolve(symbol) is adapter:
                    visible.add(symbol)
        return sorted(visible)

    def _write_input_mem(self, symbol, value):
        # Validate the final absolute address even if the caller misbinds INPUT.
        if not contains_symbol("$I", symbol) or symbol == "$I":
            raise ValueError("INPUT outside $I keys")
        if self._resolve(symbol) is not self._mem:
            raise ValueError("INPUT route is not MEM")
        self.write_state(symbol, value, writer="HC.INPUT")

    def _ter_read_port(self):
        # TER receives only the read operation, not a general STATE handle.
        return self.read_record
