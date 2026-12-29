# deps: []
# libs: ["ERROR", "ADAPTER_REGISTRY", "SYMBOL_SYNTAX"]
# target: MP
"""Private STATE mount composition. A19-058 / CLEAN-008.

UNLOCKED ABI. Trusted BOOT supplies standard and required identities.
A binding selects one factory and its private config. No public mount
mutation, implicit fallback, adapter sharing or automatic retry.
Mount identities also serve as logical address templates. Backend-specific
connection and resource parameters stay in the selected adapter config.
"""

from system.lib.adapter_registry import AdapterRegistry
from system.lib.contracts.symbol_syntax import ENTITY_NAMESPACES


def _identity(value):
    return (type(value) is str and bool(value)
            and not any(c.isspace() or c == "\x00" for c in value))


class MountRegistry:
    def __init__(self, errors, adapters, standard, required=()):
        self._errors = errors
        if not isinstance(adapters, AdapterRegistry):
            self._fail("MOUNT_CONFIG", "Invalid adapter registry")
        self._adapters = adapters
        self._standard = self._identities(standard)
        self._required = self._identities(required)
        self._mounts = {}
        self._known = ()
        self._state = "new"

    def _fail(self, code, message):
        self._errors.fail(code, message, "MOUNT_REGISTRY")

    def _identities(self, values):
        if type(values) not in (tuple, list):
            self._fail("MOUNT_CONFIG", "Invalid mount identity list")
        if any(not _identity(value) for value in values):
            self._fail("MOUNT_CONFIG", "Invalid mount identity")
        if len(set(values)) != len(values):
            self._fail("MOUNT_CONFIG", "Duplicate mount identity")
        return tuple(sorted(values))

    def configure(self, bindings, custom=()):
        """Open all selected mounts exactly once.

        bindings: {identity: {"adapter": name, "config": {...}}}.
        Standard identity inventory is immutable. Custom identities must
        be explicitly declared. A required mount may not be omitted.
        Failed composition closes opened instances, not persisted effects.
        """
        if self._state != "new":
            self._fail("MOUNT_LIFECYCLE", "Mount changes require restart")
        self._state = "opening"
        opened = {}
        try:
            custom = self._identities(custom)
            if set(custom).intersection(self._standard):
                self._fail("MOUNT_CONFIG", "Custom identity conflicts with standard")
            known = set(self._standard).union(custom)
            if type(bindings) is not dict:
                self._fail("MOUNT_CONFIG", "Invalid mount bindings")
            if not set(bindings).issubset(known):
                self._fail("MOUNT_CONFIG", "Undeclared mount identity")
            if not set(self._required).issubset(bindings):
                self._fail("MOUNT_REQUIRED", "Required mount is unbound")
            available = self._adapters.names()
            for identity, spec in bindings.items():
                if (type(spec) is not dict or set(spec) != {"adapter", "config"}
                        or type(spec["adapter"]) is not str
                        or type(spec["config"]) is not dict
                        or any(type(key) is not str for key in spec["config"])):
                    self._fail("MOUNT_CONFIG", "Invalid adapter binding")
                if spec["adapter"] not in available:
                    self._fail("MOUNT_ADAPTER", "Selected adapter unavailable")
            # All selected physical ownership claims are checked before
            # opening any factory (including SQLite journal initialization).
            claimed = set()
            for identity in sorted(bindings):
                spec = bindings[identity]
                keys = self._adapters.binding_keys(spec["adapter"], spec["config"])
                if claimed.intersection(keys):
                    self._fail("MOUNT_SHARED", "Physical adapter binding overlaps another mount")
                claimed.update(keys)
            for identity in sorted(bindings):
                spec = bindings[identity]
                instance = self._adapters.create_adapter(spec["adapter"], **spec["config"])
                if any(instance is entry[1] for entry in opened.values()):
                    self._fail("MOUNT_SHARED", "Adapter instance reused across mounts")
                opened[identity] = (spec["adapter"], instance)
            self._mounts = opened
            self._known = tuple(sorted(known))
            self._state = "active"
        except BaseException:
            self._state = "failed"
            self._close_entries(opened)
            raise

    def _active(self):
        if self._state != "active":
            self._fail("MOUNT_LIFECYCLE", "Mount registry is not active")

    def names(self):
        self._active()
        return tuple(sorted(self._mounts))

    def inventory(self):
        """Private metadata projection; no config or adapter objects."""
        self._active()
        return tuple((name, self._mounts[name][0])
                     for name in sorted(self._mounts))

    def _entry(self, identity):
        """Exact bound identity lookup; no prefix matching or fallback."""
        self._active()
        if not _identity(identity) or identity not in self._mounts:
            self._fail("MOUNT_UNKNOWN", "Mount is unbound")
        return self._mounts[identity]

    def adapter_type(self, identity):
        """Return the explicitly bound factory name for an exact mount.

        The factory identity is independent of its interface profiles.
        No inference from instance classes, address segments or config.
        """
        return self._entry(identity)[0]

    def interfaces(self, identity):
        """Return the bound factory's declared interface profiles.

        Metadata only: does not grant authorization or expose config.
        The adapter registry is sealed before any instance is opened.
        """
        return self._adapters.interfaces(self.adapter_type(identity))

    def resolve(self, identity):
        """Exact identity lookup, private to STATE/BOOT."""
        return self._entry(identity)[1]

    @staticmethod
    def _boundary(identity, address):
        return (address == identity or address.startswith(identity + ":")
                or (identity == "&" and address.startswith("&"))
                or (identity in ENTITY_NAMESPACES and address.startswith(identity + ".")))

    @staticmethod
    def _instance_key(key):
        # A dotted instance has one or two nonempty identity components.
        parts = key[1:].split(":", 1)[0].split(".")
        return (1 <= len(parts) <= 2 and all(parts)
                and all(all(c in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-"
                            for c in part) for part in parts))

    def _relative(self, identity, address):
        if address == identity:
            return ""
        if identity in ENTITY_NAMESPACES and address.startswith(identity + "."):
            key = address[len(identity):]
            if not self._instance_key(key):
                self._fail("MOUNT_ADDRESS", "Invalid dotted instance")
            return key
        key = address[len(identity) + (0 if identity == "&" else 1):]
        if not key:
            self._fail("MOUNT_ADDRESS", "Empty address after mount separator")
        # A colon-addressed first segment starting with a dot is escaped.
        # This leaves ordinary owner keys intact and makes the split injective.
        if identity in ENTITY_NAMESPACES and key.startswith("."):
            key = "." + key
        return key

    def address_for_key(self, identity, key):
        """Inverse of the mount split; None for shadowed or invalid keys."""
        self._entry(identity)
        if type(key) is not str:
            return None
        if not key:
            return identity
        if identity in ENTITY_NAMESPACES and key.startswith("."):
            if key.startswith(".."):
                address = identity + ":" + key[1:]
            elif self._instance_key(key):
                address = identity + key
            else:
                return None
        else:
            address = identity + ("" if identity == "&" else ":") + key
        if not _identity(address) or self.match_address(address) != identity:
            return None
        return address if self._relative(identity, address) == key else None

    def is_entity_namespace(self, address):
        return address in ENTITY_NAMESPACES

    def match_address(self, address):
        """Return longest declared mount identity, even when unbound.

        None denotes no declaration, not a failed adapter or missing
        binding. Private STATE can distinguish its basic symbol store
        from an explicit mount without catching or suppressing errors.
        """
        self._active()
        if not _identity(address):
            self._fail("MOUNT_ADDRESS", "Invalid logical address")
        selected = None
        for identity in self._known:
            if self._boundary(identity, address):
                if selected is None or len(identity) > len(selected):
                    selected = identity
        return selected

    def has_descendant_mount(self, address):
        """Detect declared nested boundaries, including unbound mounts."""
        self._active()
        if not _identity(address):
            self._fail("MOUNT_ADDRESS", "Invalid logical address")
        return any(identity != address and self._boundary(address, identity)
                   for identity in self._known)

    def resolve_address(self, address):
        """Return (mount identity, adapter instance, remaining address).

        Example: #mount:point:item selects #mount:point with remainder
        item. Its adapter config can bind a PostgreSQL host, port,
        database and table. Physical addressing belongs to the adapter.
        Exact and colon-boundary prefix matches, plus declared entity namespaces;
        the bare & root
        selects its extensionless routine key directly. Longest wins.
        An unbound more-specific mount never falls back to a parent.
        Preserve ordinary suffixes exactly; entity namespace keys retain the
        dot/colon distinction through the reversible leading-dot encoding. Only the exact mount
        identity denotes its root; an extra separator with no suffix is
        rejected to keep the address split reversible.
        """
        selected = self.match_address(address)
        if selected is None:
            self._fail("MOUNT_UNKNOWN", "No matching mount")
        instance = self.resolve(selected)
        return selected, instance, self._relative(selected, address)

    def resolve_typed(self, address, required_interface, required_adapter=None):
        """Resolve a logical address against explicit interface requirements.

        Return the same triple as resolve_address, only if the selected
        mount declares the required profile and, when specified, matches
        the required factory name exactly. Longest match is selected
        independently of the requirements; a mismatch never falls back.
        Private STATE/BOOT boundary: this is not an authorization check.
        """
        self._active()
        if (type(required_interface) is not str or not required_interface
                or (required_adapter is not None
                    and (type(required_adapter) is not str
                         or not required_adapter))):
            self._fail("MOUNT_REQUIREMENT", "Invalid adapter requirement")
        identity, instance, remainder = self.resolve_address(address)
        if (required_adapter is not None
                and self.adapter_type(identity) != required_adapter):
            self._fail("MOUNT_TYPE", "Mount adapter type mismatch")
        if required_interface not in self.interfaces(identity):
            self._fail("MOUNT_INTERFACE", "Required adapter interface unavailable")
        return identity, instance, remainder

    def _close_entries(self, entries):
        failed = False
        for identity in sorted(entries, reverse=True):
            try:
                entries[identity][1].close()
            except Exception:
                failed = True
        entries.clear()
        return failed

    def close(self):
        if self._state == "closed":
            return
        if self._state == "opening":
            self._fail("MOUNT_LIFECYCLE", "Mount composition in progress")
        self._state = "closed"
        if self._close_entries(self._mounts):
            self._fail("MOUNT_CLOSE", "Mount cleanup failed")
