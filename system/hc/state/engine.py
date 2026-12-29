# deps: []
# libs: ["ERROR", "MOUNT_REGISTRY", "SYMBOL_SYNTAX"]
# target: MP
"""Private HC.STATE routing. A19-007/055/058, CLEAN-003/005.

Trusted BOOT supplies configured mounts and the basic storage identity.
No backend imports, no public API, no implicit persistence or authorization.
General operations are owned by CS; INPUT receives only a restricted writer.
UNLOCKED development ABI.
"""

from system.lib.contracts.errors import Error
from system.lib.mount_registry import MountRegistry
from system.lib.contracts.symbol_syntax import split_reference, is_reference_segment, child_reference


class State:
    def __init__(self, errors, mounts, basic_mount, structured=False):
        self._errors = errors
        if (not isinstance(mounts, MountRegistry)
                or type(basic_mount) is not str or not basic_mount.startswith("$")
                or type(structured) is not bool):
            self._fail("STATE_CONFIG", "Invalid STATE composition")
        self._mounts = mounts
        self._basic = basic_mount
        self._structured = structured
        self._mutation_admission = None
        mounts.resolve_typed(basic_mount, "storage")
        if basic_mount not in mounts.names():
            self._fail("STATE_CONFIG", "Basic storage must be an exact mount")

    def _fail(self, code, message):
        self._errors.fail(code, message, "HC.STATE")

    def bind_mutation_admission(self, admit):
        """One trusted BOOT binding; accepts resolved storage identity only."""
        if self._mutation_admission is not None or not callable(admit):
            self._fail("STATE_CONFIG", "Invalid mutation admission binding")
        self._mutation_admission = admit

    def _admit_mutation(self, identity, key):
        if self._mutation_admission is not None:
            if self._mutation_admission((identity, key)) is not True:
                self._fail("STATE_ADMISSION", "STATE mutation rejected")

    def _address(self, address):
        try:
            root, parts = split_reference(address, "$#&")
        except ValueError:
            self._fail("STATE_ADDRESS", "Invalid STATE address")
        # Retain the existing owner policy; do not reinterpret a physical
        # key or silently narrow the accepted STATE segment alphabet.
        if root == "$" and "$" in address[1:]:
            self._fail("STATE_ADDRESS", "Invalid STATE address")
        if root == "&" and not all(is_reference_segment(part) for part in parts):
            self._fail("STATE_ADDRESS", "Invalid ordered list address")
        if root == "#" and not self._structured:
            self._fail("STATE_STRUCTURE", "Structured facility not selected")

    def _route(self, address, profile):
        if address != "&" or profile != "navigation":
            self._address(address)
        selected = self._mounts.match_address(address)
        if selected is not None or address.startswith("#"):
            identity, adapter, key = self._mounts.resolve_typed(address, profile)
            # Full basic-symbol keys belong exclusively to their logical
            # roots. A mount-relative spelling must not bypass that owner.
            if identity == self._basic and key.startswith(("$", "&")):
                self._fail("STATE_ADDRESS", "Reserved basic symbol key")
            return identity, adapter, key
        # Unmounted dollar symbols and ordered lists use the explicitly bound basic store.
        # An unbound declaration or a failed adapter never reaches this branch.
        identity, adapter, _ = self._mounts.resolve_typed(self._basic, profile)
        return identity, adapter, address

    def _key(self, address):
        identity, adapter, key = self._route(address, "storage")
        if not key:
            self._fail("STATE_ADDRESS", "A storage entry is required")
        return identity, adapter, key

    def resource_identity(self, address, profile):
        """Private resolved identity for a selected authorization boundary.
        
        No adapter handles, physical connection details or grants returned.
        Storage operations require an entry, navigation may use mount roots.
        """
        if profile == "storage":
            identity, _, key = self._key(address)
        elif profile == "navigation":
            identity, _, key = self._route(address, profile)
        else:
            self._fail("STATE_CONFIG", "Unsupported resource profile")
        return identity, key

    def _call(self, operation, *args):
        try:
            return operation(*args)
        except Error:
            raise
        except Exception:
            self._fail("STATE_ADAPTER", "STATE adapter operation failed")

    def get_entry(self, address):
        _, adapter, key = self._key(address)
        result = self._call(adapter.get_entry, key)
        if (type(result) is not tuple or len(result) != 2
                or type(result[0]) is not bool
                or (not result[0] and result[1] is not None)):
            self._fail("STATE_RESULT", "Invalid storage result")
        if address.startswith("&") and result[0] and type(result[1]) is not list:
            self._fail("STATE_LIST", "Stored ordered list is invalid")
        return result

    def set(self, address, value):
        identity, adapter, key = self._key(address)
        if address.startswith("&") and type(value) is not list:
            self._fail("STATE_LIST", "Ordered list requires an array")
        self._admit_mutation(identity, key)
        self._call(adapter.set, key, value)

    def delete(self, address):
        identity, adapter, key = self._key(address)
        self._admit_mutation(identity, key)
        self._call(adapter.delete, key)

    def _entries(self, adapter, key):
        result = self._call(adapter.list_entries, key)
        if (type(result) is not list
                or any(type(item) is not str or not item or ":" in item
                       or any(c.isspace() or c == "\x00" for c in item)
                       for item in result)
                or result != sorted(set(result))):
            self._fail("STATE_RESULT", "Invalid navigation result")
        return result

    def _visible_children(self, address, names):
        """A declared but unbound child must not expose parent-store rows."""
        bound = set(self._mounts.names())
        visible = []
        for name in set(names):
            selected = self._mounts.match_address(child_reference(address, name))
            if selected is None or selected in bound:
                visible.append(name)
        return sorted(visible)

    def list_entries(self, address):
        if address in ("$", "#", "&"):
            if address == "#" and not self._structured:
                self._fail("STATE_STRUCTURE", "Structured facility not selected")
            names = {mount[1:].split(":", 1)[0] for mount in self._mounts.names()
                     if mount.startswith(address) and len(mount) > 1}
            if address == "#":
                # Dotted instances are first-level logical references, not
                # colon children of the shared physical mount.
                for mount in self._mounts.names():
                    if (not self._mounts.is_entity_namespace(mount)
                            or "navigation" not in self._mounts.interfaces(mount)):
                        continue
                    adapter = self._mounts.resolve(mount)
                    for key in self._entries(adapter, ""):
                        ref = self._mounts.address_for_key(mount, key)
                        if ref is not None and ref.startswith(mount + "."):
                            names.add(ref[1:])
                return self._visible_children(address, names)
            if address == "&" and self._mounts.match_address("&") == "&":
                _, adapter, _ = self._mounts.resolve_typed("&", "navigation")
                names.update(key for key in self._entries(adapter, "")
                             if self._mounts.address_for_key("&", key) is not None)
                return self._visible_children(address, names)
            if address != "#":
                _, adapter, _ = self._mounts.resolve_typed(self._basic, "navigation")
                names.update(key[1:] for key in self._entries(adapter, "")
                             if key.startswith(address) and len(key) > 1
                             and self._mounts.match_address(key) is None)
            return self._visible_children(address, names)
        # An undeclared structured ancestor may be a virtual navigation
        # branch of selected mounts. Never treat a declared unbound mount
        # as virtual, and never permit storage through this branch.
        self._address(address)
        if address.startswith("#") and self._mounts.match_address(address) is None:
            prefix = address + ":"
            children = {mount[len(prefix):].split(":", 1)[0]
                        for mount in self._mounts.names() if mount.startswith(prefix)}
            if children:
                return self._visible_children(address, children)
        identity, adapter, key = self._route(address, "navigation")
        result = self._entries(adapter, key)
        if address == identity == self._basic:
            result = [item for item in result if not item.startswith(("$", "&"))]
        if address == identity and self._mounts.is_entity_namespace(identity):
            # Decode physical root entries; dotted instances are exposed
            # through the bare # root instead of as fictitious colon children.
            prefix = address + ":"
            refs = (self._mounts.address_for_key(identity, item) for item in result)
            result = [ref[len(prefix):] for ref in refs
                      if ref is not None and ref.startswith(prefix)]
        # Logical children include separately mounted resources, not just
        # entries of the selected physical adapter. DWH/AC still filter each.
        prefix = address + ":"
        children = {mount[len(prefix):].split(":", 1)[0]
                    for mount in self._mounts.names() if mount.startswith(prefix)}
        return self._visible_children(address, set(result) | children)

    def list_nodes(self, address):
        """Typed immediate structured children, composed from existing navigation.

        A leaf is an exact stored entry, even when its value is null or an
        empty container. A branch is an addressable namespace/directory;
        both flags can be true. Never infer shape from stored value types.
        This is trusted STATE metadata; protected facades must filter it.
        """
        if type(address) is not str or not address.startswith("#"):
            self._fail("STATE_ADDRESS", "Structured navigation required")
        names = self.list_entries(address)
        refs = set(self._references(address, subtree=True))
        prefix = address if address == "#" else address + ":"
        branches = set()
        for ref in refs.union(self._mounts.names()):
            if ref.startswith(prefix):
                head, sep, _ = ref[len(prefix):].partition(":")
                if sep:
                    branches.add(head)
        result = []
        for name in names:
            ref = child_reference(address, name)
            leaf = ref in refs
            # A listed non-leaf is a branch (including an empty LIB directory).
            # A leaf may also have logical descendants or mounted children.
            result.append({"name": name, "leaf": leaf,
                           "branch": not leaf or name in branches})
        return result

    def project_read_allowed(self, root, address, command):
        """Trusted ToolDispatch gate: no nested mount or alternate route."""
        if (type(root) is not str or not root.startswith("#project:")
                or type(address) is not str or command not in ("ls", "cat")
                or (address != root and not address.startswith(root + ":"))
                or (command == "cat" and address == root)
                or self._mounts.has_descendant_mount(root)):
            return False
        try:
            identity, _, _ = self._route(root, "navigation")
            selected, _, _ = self._route(address, "navigation" if command == "ls" else "storage")
            return identity == selected
        except Error:
            return False

    def list_references(self, prefix):
        """Exact address prefix, not a physical store wildcard."""
        return self._references(prefix)

    def _references(self, prefix, subtree=False):
        """One inverse projection; typed trees use exact colon boundaries."""
        if prefix not in ("$", "#", "&"):
            self._address(prefix)
        elif prefix == "#" and not self._structured:
            self._fail("STATE_STRUCTURE", "Structured facility not selected")
        refs = set()
        selected_root = self._mounts.match_address(prefix) if subtree else None
        for mount in self._mounts.names():
            if "navigation" not in self._mounts.interfaces(mount):
                continue
            basic = mount == self._basic
            if subtree:
                if not (mount.startswith("#") if prefix == "#" else
                        mount == selected_root or mount.startswith(prefix + ":")):
                    continue
            elif not basic and not (mount.startswith(prefix) or prefix.startswith(mount)):
                continue
            adapter = self._mounts.resolve(mount)
            # Typed navigation needs exact inventory, not guesses based on
            # a missing storage profile or an unsupported enumeration method.
            if ((subtree and "storage" not in self._mounts.interfaces(mount))
                    or not callable(getattr(adapter, "list_symbols", None))):
                if subtree:
                    self._fail("MOUNT_INTERFACE", "Typed navigation requires storage enumeration")
                continue
            for key in self._call(adapter.list_symbols):
                # The basic store mixes full unmounted symbols and
                # explicit mount-relative keys; each has exactly one inverse.
                implicit = basic and key.startswith(("$", "&"))
                ref = key if implicit else self._mounts.address_for_key(mount, key)
                if ref is None or not ref.startswith(prefix):
                    continue
                if subtree and prefix != "#" and ref != prefix and not ref.startswith(prefix + ":"):
                    continue
                try:
                    self._address(ref)
                except Error:
                    continue
                selected = self._mounts.match_address(ref)
                if (implicit and selected is None) or (not implicit and selected == mount):
                    refs.add(ref)
        return sorted(refs)

    def replace_tree(self, address, entries, authorize=None):
        """One selected atomic subtree mutation, with optional trusted admission.

        {} removes the exact entry and its colon descendants; {"": value}
        replaces that whole scope with an exact value. A mount root cannot
        hold an exact value. Other keys are relative colon-delimited leaves.
        File-tree collisions remain invalid. No per-entry write fallback.
        The adapter calls admission on the actual affected set before mutation;
        callers may only narrow admission, never change the selected scope.
        """
        self._address(address)
        if (not address.startswith("#") or type(entries) is not dict
                or (authorize is not None and not callable(authorize))
                or ("" in entries and len(entries) != 1)):
            self._fail("STATE_TREE", "Invalid tree replacement")
        if (self._mounts.has_descendant_mount(address)
                or self._mounts.is_entity_namespace(address)):
            self._fail("STATE_TREE", "Tree crosses a declared or shared mount boundary")
        identity, adapter, prefix = self._route(address, "atomic_tree")
        rows = {}
        for relative, value in entries.items():
            if relative == "":
                if not prefix:
                    self._fail("STATE_TREE", "Mount root cannot hold an exact value")
                ref = address
            else:
                if (type(relative) is not str
                        or any(c.isspace() or c in "\x00$#/\\" for c in relative)
                        or any(not part or part in (".", "..")
                               for part in relative.split(":"))):
                    self._fail("STATE_TREE", "Invalid relative tree key")
                parts = relative.split(":")
                if any(":".join(parts[:i]) in entries for i in range(1, len(parts))):
                    self._fail("STATE_TREE", "Tree entry collision")
                ref = child_reference(address, relative)
            actual, _, key = self._route(ref, "atomic_tree")
            if actual != identity or not key or key in rows:
                self._fail("STATE_TREE", "Tree entry crosses mount boundary")
            rows[key] = value

        def admit(removed, written):
            # Invert every actual physical key before authorizing it. Hidden,
            # malformed or shadowed rows cannot be erased through a bulk call.
            affected = []
            for action, keys in (("delete", removed), ("write", written)):
                for key in keys:
                    ref = self._mounts.address_for_key(identity, key)
                    if (not ref or (ref != address and not ref.startswith(address + ":"))
                            or self.resource_identity(ref, "storage") != (identity, key)):
                        self._fail("STATE_TREE", "Tree entry crosses mount boundary")
                    if authorize is not None:
                        authorize(action, ref)
                    affected.append(key)
            # All affected keys have passed owner/AC admission before any
            # reservation conflict is reported, and before adapter mutation.
            for key in affected:
                self._admit_mutation(identity, key)

        self._call(adapter.replace_tree, prefix, rows, admit)

    def input_writer(self, root):
        """Trusted composition only; returns a write-only scoped callable.

        The selected root and its adapter route are fixed. Nested mount
        declarations cannot redirect the INPUT capability into another store.
        """
        if root not in ("$I", "#I"):
            self._fail("STATE_INPUT", "Invalid INPUT root")
        identity, _, _ = self._route(root, "storage")

        def write(relative, value):
            if (type(relative) is not str or not relative
                    or any(c in "$#" or c.isspace() or c == "\x00"
                           for c in relative)
                    or any(not part for part in relative.split(":"))):
                self._fail("STATE_INPUT", "Invalid INPUT destination")
            address = child_reference(root, relative)
            actual, adapter, key = self._key(address)
            if actual != identity:
                self._fail("STATE_INPUT", "INPUT mount boundary exceeded")
            self._admit_mutation(actual, key)
            self._call(adapter.set, key, value)

        return write
