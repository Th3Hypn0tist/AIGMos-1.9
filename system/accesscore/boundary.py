# deps: ["HC.CS", "HC.STATE"]
# libs: ["ERROR", "LOGGING"]
# target: MP
"""Selected AccessCore composition for the shared HC.CS dispatcher.

UNLOCKED, synchronous single-threaded execution only. The trusted owner
registers only handlers with guarded capabilities; no raw STATE or
adapter handles may be captured by user-reachable handlers. No listener,
TER identity propagation or runtime activation is implemented here.
"""

from system.cs.dispatcher import Dispatcher


class _Registry:
    def __init__(self, boundary, registry):
        self._boundary = boundary
        self._registry = registry

    def resolve(self, name):
        # Deny before exposing registry metadata or invoking redactors.
        if not self._boundary._command_allowed(name):
            return self._denied, None
        return self._registry.resolve(name)

    def _denied(self, arguments, context):
        self._boundary._errors.fail("AC_DENIED", "Access denied",
                                    "AC", cs=context)


class AccessBoundary:
    """Trusted selected composition; uses the original Dispatcher unchanged.

    The credential is opaque and private, never an identity asserted in
    command arguments, a handler context, or a log record. The AC identity
    provider verifies it against IAM on each decision. No nested execution
    or background/concurrent use until explicit actor propagation exists.
    """

    def __init__(self, access, errors):
        self._access = access
        self._errors = errors
        self._active = False
        self._credential = None
        self._dispatcher = None
        self._registry = None

    def bind(self, registry, logging):
        if self._dispatcher is not None:
            raise ValueError("Access boundary already bound")
        # A sealed registry is mandatory; resolve checks that invariant.
        registry.resolve("")
        self._registry = registry
        self._dispatcher = Dispatcher(_Registry(self, registry),
                                      self._errors, logging)

    def execute(self, line, credential=None):
        if self._dispatcher is None or self._active:
            self._errors.fail("AC_CONTEXT", "Execution context unavailable", "AC")
        self._active = True
        self._credential = credential
        try:
            return self._dispatcher.execute(line)
        finally:
            self._credential = None
            self._active = False

    def _command_allowed(self, name):
        try:
            return (self._active and self._credential is not None
                    and self._access.command(self._credential, name) == "allow")
        except Exception:
            return False

    def visible_commands(self, credential):
        """Trusted help/tool projection; not a grant or raw registry view."""
        if self._registry is None or credential is None:
            return ()
        result = []
        for name in self._registry.names():
            try:
                if self._access.command(credential, name) == "allow":
                    result.append(name)
            except Exception:
                pass
        return tuple(result)

    def _resource_allowed(self, action, resource):
        try:
            return (self._active and self._credential is not None
                    and self._access.decide(self._credential, action,
                                            resource) == "allow")
        except Exception:
            return False

    def guarded_state(self, state, canonical_resource):
        """Return a scoped storage capability, never raw STATE.

        canonical_resource(mount_id, adapter_key) must provide the owning
        structure's authoritative logical resource identity, including
        any backend aliases. No default string-prefix hierarchy or
        fallback to the submitted address. Only selected stable routes
        and adapters whose key semantics are known may use this facade.
        """
        return _GuardedState(self, state, canonical_resource)


class _GuardedState:
    def __init__(self, boundary, state, canonical_resource):
        if not callable(canonical_resource):
            raise ValueError("Canonical resource resolver required")
        self._boundary = boundary
        self._state = state
        self._canonical = canonical_resource

    def _allowed(self, action, address, profile):
        if not self._boundary._active:
            return False
        try:
            mount, key = self._state.resource_identity(address, profile)
            resource = self._canonical(mount, key)
            return self._boundary._resource_allowed(action, resource)
        except Exception:
            return False

    def _require(self, action, address, profile):
        if not self._allowed(action, address, profile):
            self._boundary._errors.fail("AC_DENIED", "Access denied", "AC")

    def get_entry(self, address):
        self._require("read", address, "storage")
        return self._state.get_entry(address)

    def set(self, address, value):
        self._require("write", address, "storage")
        self._state.set(address, value)

    def delete(self, address):
        # Delete authorization semantics remain unresolved.
        self._boundary._errors.fail("AC_DENIED", "Access denied", "AC")

    def list_entries(self, address):
        self._require("read", address, "navigation")
        result = self._state.list_entries(address)
        # Re-resolve every child: nested mounts may change the authority.
        return [item for item in result
                if self._allowed("read", address + ":" + item, "navigation")]
