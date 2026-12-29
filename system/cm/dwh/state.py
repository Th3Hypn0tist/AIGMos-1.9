# deps: ["HC.STATE"]
# libs: ["ERROR", "SYMBOL_SYNTAX"]
# target: MP
"""Selected local DWH structural boundary, UNLOCKED development ABI.

Use the actual STATE mount resolver, never a second mount registry.
The owning schema supplies exact declarations for resolved mount/key
pairs. Declarations are structural admissibility, not AC grants.
No remote traversal, field projection, CW inference or raw adapter API.
"""
from system.lib.contracts.errors import Error
from system.lib.contracts.symbol_syntax import child_reference


def _identity(value):
    return (type(value) is str and bool(value)
            and not any(c.isspace() or c in "\x00*>" for c in value))


class DWHState:
    """Trusted state composition, before the optional AccessCore facade.

    declare(mount, key) -> (canonical_id, profiles, actions) or None.
    The provider owns alias equivalence and exact schema semantics. It
    must remain stable during a synchronous operation; no path-derived
    lineage, prefix admission or fallback is supplied here.
    Storage entries are atomic values, not field-level projections.
    """

    def __init__(self, state, declare, errors):
        if not callable(declare):
            raise ValueError("DWH declaration provider required")
        self._state = state
        self._declare = declare
        self._errors = errors

    def _fail(self):
        self._errors.fail("DWH_DENIED", "Structural path inadmissible", "DWH")

    def _declaration(self, mount, key):
        try:
            row = self._declare(mount, key)
            if (type(row) is tuple and len(row) == 3 and _identity(row[0])
                    and type(row[1]) in (tuple, list) and bool(row[1])
                    and all(p in ("storage", "navigation") for p in row[1])
                    and type(row[2]) in (tuple, list) and bool(row[2])
                    and all(a in ("read", "write", "delete") for a in row[2])):
                return row[0], tuple(row[1]), tuple(row[2])
        except Exception:
            pass
        self._fail()

    def canonical_resource(self, mount, key):
        """For trusted AC composition; no implicit canonical identity."""
        return self._declaration(mount, key)[0]

    def _resolve(self, address, profile, action=None):
        mount, key = self._state.resource_identity(address, profile)
        if address.startswith("#"):
            if not _identity(address):
                self._fail()
            _, profiles, actions = self._declaration(mount, key)
            if profile not in profiles or (action is not None and action not in actions):
                self._fail()
        return mount, key

    def resource_identity(self, address, profile):
        return self._resolve(address, profile)

    def get_entry(self, address):
        self._resolve(address, "storage", "read")
        return self._state.get_entry(address)

    def set(self, address, value):
        self._resolve(address, "storage", "write")
        self._state.set(address, value)

    def delete(self, address):
        self._resolve(address, "storage", "delete")
        self._state.delete(address)

    def replace_tree(self, address, entries, authorize=None):
        if authorize is not None and not callable(authorize):
            self._fail()
        self._resolve(address, "navigation", "read")

        def admit(action, ref):
            self._resolve(ref, "storage", action)
            if authorize is not None:
                authorize(action, ref)

        self._state.replace_tree(address, entries, admit)

    def _navigation_root(self, address):
        if address not in ("$", "#", "&"):
            self._resolve(address, "navigation", "read")

    def _read_admitted(self, address, profile):
        try:
            self._resolve(address, profile, "read")
        except Error:
            return False
        return True

    def list_entries(self, address):
        self._navigation_root(address)
        entries = self._state.list_entries(address)
        if not address.startswith("#"):
            return entries
        return [child for child in entries
                if self._read_admitted(child_reference(address, child), "navigation")]

    def list_nodes(self, address):
        self._navigation_root(address)
        visible = []
        for row in self._state.list_nodes(address):
            ref = child_reference(address, row["name"])
            if not self._read_admitted(ref, "navigation"):
                continue
            # Navigation alone does not grant exact storage presence.
            # Both flags must be unknown: branch=False would imply a leaf.
            leaf = row["leaf"] if self._read_admitted(ref, "storage") else None
            visible.append({"name": row["name"], "leaf": leaf,
                            "branch": row["branch"] if leaf is not None else None})
        return visible

    def list_references(self, prefix):
        if prefix not in ("$", "#", "&"):
            self._resolve(prefix, "navigation", "read")
        visible = []
        for ref in self._state.list_references(prefix):
            try:
                self._resolve(ref, "storage", "read")
            except Error:
                continue
            visible.append(ref)
        return visible
