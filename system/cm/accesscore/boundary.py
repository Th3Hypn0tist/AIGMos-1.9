# deps: ["HC.CS", "HC.STATE"]
# libs: ["ERROR", "LOGGING", "SYMBOL_SYNTAX"]
# target: MP
"""Selected AccessCore composition for the shared HC.CS dispatcher.

UNLOCKED, synchronous single-threaded execution only. The trusted owner
registers only handlers with guarded capabilities; no raw STATE or
adapter handles may be captured by user-reachable handlers. Optional
volatile TER context and authenticated ingress. Activation is one-way.
"""

from system.hc.cs.dispatcher import Dispatcher
from system.hc.cs.outcome import success
from system.lib.contracts.symbol_syntax import child_reference


class _Registry:
    def __init__(self, boundary, registry):
        self._boundary = boundary
        self._registry = registry

    def resolve_execution(self, name, context):
        # Deny before exposing registry metadata, effects or redactors.
        if not self._boundary._command_allowed(name):
            self._boundary._errors.fail("AC_DENIED", "Access denied",
                                        "AC", cs=context)
        return self._registry.resolve_execution(name, context)


class AccessBoundary:
    """Trusted selected composition; uses the shared Dispatcher.

    The credential is opaque and private, never an identity asserted in
    command arguments, a handler context, or a log record. The AC identity
    provider verifies it against IAM on each decision. Nested CS is available only through a trusted invocation-scoped
    capability. No background/concurrent execution or actor substitution.
    """

    def __init__(self, access, errors):
        self._access = access
        self._errors = errors
        self._active = False
        self._local_surface = False
        self._frame = None
        self._depth = 0
        self._credential = None
        self._dispatcher = None
        self._registry = None
        self._enabled = True
        self._activation_prepared = False
        self._activation_failed = False
        self._persist = None

    def prepare_activation(self, registry, enabled, persist):
        """Trusted BOOT only; disabled mode is a local trusted composition.

        No exposed input can call the disabled-mode CS surface. An ambiguous
        persistence failure blocks further commands until a fresh BOOT.
        """
        if (self._activation_prepared or self._dispatcher is not None
                or type(enabled) is not bool
                or (not enabled and not callable(persist))):
            raise ValueError("Invalid activation composition")
        self._activation_prepared = True
        self._enabled = enabled
        self._persist = persist
        if not enabled:
            registry.register("ac.activate", self._activate, effect="control")

    def _activate(self, arguments, context):
        if (arguments or not self._active or self._depth != 1 or self._enabled
                or self._activation_failed or self._persist is None):
            self._errors.fail("AC_ACTIVATION", "Activation unavailable", "AC", cs=context)
        # Latch before invoking the writer: no return to disabled execution
        # after a possibly committed write, including a failed callback.
        self._activation_failed = True
        try:
            committed = self._persist() is True
        except Exception:
            committed = False
        if not committed:
            self._errors.fail("AC_ACTIVATION", "Activation persistence failed; restart required",
                              "AC", cs=context)
        self._enabled = True
        self._persist = None
        self._activation_failed = False
        return success()

    def bind(self, registry, logging):
        if self._dispatcher is not None:
            raise ValueError("Access boundary already bound")
        # A sealed registry is mandatory; resolve checks that invariant.
        registry.resolve("")
        if self._access is not None:
            self._access.bind_commands(registry)
        self._registry = registry
        self._errors.bind_actor_source(self._diagnostic_actor)
        self._dispatcher = Dispatcher(_Registry(self, registry),
                                      self._errors, logging)

    def _diagnostic_actor(self):
        """Local verified principal only; never credentials or group grants.

        A diagnostic snapshot is not authorization. All decisions still
        use the existing live IAM/AC path.
        """
        if (not self._active or not self._enabled or self._activation_failed
                or self._access is None or self._credential is None):
            return None
        try:
            local = self._access._local_identity(self._credential)
            return None if local is None else local[0]
        except Exception:
            return None

    def execute(self, line, credential=None):
        return self._execute(line, credential, False, local=True)

    def authenticated(self, credential):
        """Live IAM admission, not a command or resource grant."""
        if (not self._activation_prepared or not self._enabled
                or self._activation_failed or self._dispatcher is None
                or self._active or credential is None):
            return False
        try:
            return self._access._local_identity(credential) is not None
        except Exception:
            return False

    def execute_authenticated(self, line, credential, restricted=False):
        """Trusted Expose ingress; never enters disabled/superuser mode."""
        if not self.authenticated(credential):
            self._errors.fail("AC_DENIED", "Access denied", "AC")
        return self._execute(line, credential, restricted)

    def admit_authenticated(self, credential, admission):
        """Private BOOT reservation admission, using the ordinary AC frame.

        The trusted callback receives only the invocation-scoped executor.
        Check the fixed write and event command permissions before any BUSY
        disclosure. TER still independently authorizes the event and runner.
        """
        if not callable(admission) or not self.authenticated(credential):
            self._errors.fail("AC_DENIED", "Access denied", "AC")

        def admit():
            if not all(self._command_allowed(name) for name in ("set", "event.emit")):
                self._errors.fail("AC_DENIED", "Access denied", "AC")
            return admission(self.nested_executor())

        return self._with_frame(credential, False, admit)

    def _execute(self, line, credential, restricted, local=False):
        def execute():
            dispatch = (self._dispatcher.execute_restricted if restricted
                        else self._dispatcher.execute)
            return dispatch(line)

        return self._with_frame(credential, local, execute)

    def _with_frame(self, credential, local, invoke):
        if self._dispatcher is None or self._active:
            self._errors.fail("AC_CONTEXT", "Execution context unavailable", "AC")
        self._active = True
        self._local_surface = local
        self._frame = object()
        self._depth = 1
        self._credential = credential
        try:
            return invoke()
        finally:
            self._credential = None
            self._frame = None
            self._depth = 0
            self._active = False
            self._local_surface = False

    def management_actor(self, command):
        """Private selected handler boundary; never returns a credential.

        Command permission is necessary, not sufficient for management.
        Caller must separately authorize the exact proposed mutation.
        """
        if (not self._active or not self._enabled or self._depth != 1
                or not self._command_allowed(command)):
            self._errors.fail("AC_DENIED", "Management denied", "AC")
        try:
            local = self._access._local_identity(self._credential)
        except Exception:
            local = None
        if local is None:
            self._errors.fail("AC_DENIED", "Management denied", "AC")
        return local[0]

    def nested_executor(self, restricted=False):
        """Trusted handler capability for this synchronous invocation only.

        No credential parameter: every nested command uses the current
        authenticated context and the same dispatcher/registry checks.
        A saved capability expires when the originating invocation ends.
        """
        if not self._active or self._frame is None or self._activation_failed:
            self._errors.fail("AC_CONTEXT", "Execution context unavailable", "AC")
        frame = self._frame

        def execute(line):
            if (not self._active or self._frame is not frame
                    or self._activation_failed or self._depth >= 16):
                self._errors.fail("AC_CONTEXT", "Nested execution unavailable", "AC")
            self._depth += 1
            try:
                execute = (self._dispatcher.execute_restricted if restricted
                           else self._dispatcher.execute)
                return execute(line)
            finally:
                self._depth -= 1

        return execute

    def capture_deferred(self, command):
        """Trusted selected service only; opaque volatile actor binding.

        No new authority: capture is permitted only during an unrestricted
        active invocation. Every later use checks the original principal
        and command permission against live IAM/AC.
        """
        if (not self._active or not self._enabled or self._activation_failed
                or self.restricted() or not self._command_allowed(command)):
            self._errors.fail("AC_DENIED", "Deferred context denied", "AC")
        local = self._access._local_identity(self._credential)
        if local is None:
            self._errors.fail("AC_DENIED", "Deferred context denied", "AC")
        return _DeferredActor(self, self._credential, local[0], command)

    def current_identity(self):
        if not self._active or not self._enabled or self._activation_failed:
            self._errors.fail("AC_DENIED", "Identity unavailable", "AC")
        local = self._access._local_identity(self._credential)
        if local is None:
            self._errors.fail("AC_DENIED", "Identity unavailable", "AC")
        return local[0]

    def ter_context(self, trigger_credential, canonical_control):
        """Trusted composition only; selected active AC, never a CS command.

        Trigger credentials are explicitly provisioned by the caller.
        Control resource IDs come from the owning structure, not syntax.
        No durable session or authority is created by queue admission.
        """
        if not self._enabled or not self._activation_prepared:
            raise ValueError("TER requires active AC at boot")
        return _TERContext(self, trigger_credential, canonical_control)

    def _command_allowed(self, name):
        if not self._active or self._activation_failed:
            return False
        if name == "ac.activate":
            return not self._enabled and self._depth == 1
        if not self._enabled:
            return True
        try:
            return (self._active and self._credential is not None
                    and self._access.command(self._credential, name) == "allow")
        except Exception:
            return False

    def visible_commands(self, credential):
        """Trusted help/tool projection; not a grant or raw registry view."""
        if self._registry is None or self._activation_failed:
            return ()
        if not self._enabled:
            return self._registry.names()
        if credential is None:
            return ()
        result = []
        for name in self._registry.names():
            try:
                if name != "ac.activate" and self._access.command(credential, name) == "allow":
                    result.append(name)
            except Exception:
                pass
        return tuple(result)

    def restricted(self):
        return self._dispatcher is not None and self._dispatcher.restricted()

    def authorize_resource(self, action, resource):
        """Trusted, invocation-local check of an already resolved identity."""
        return self._resource_allowed(action, resource)

    def _resource_allowed(self, action, resource):
        if not self._active or self._activation_failed:
            return False
        if not self._enabled:
            return True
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

    def guarded_expose(self, owner, canonical_resource):
        """Selected AC-only facade. Canonical IDs come from trusted ownership."""
        if (not self._activation_prepared or not self._enabled
                or not callable(canonical_resource)):
            raise ValueError("Guarded Expose requires active AC and resource selection")
        return _GuardedExpose(self, owner, canonical_resource)


class _GuardedExpose:
    """No registration, binding, transport or lifecycle-owner access for CS."""
    def __init__(self, boundary, owner, canonical_resource):
        self._boundary = boundary
        self._owner = owner
        self._canonical = canonical_resource

    def _allowed(self, action, name):
        b = self._boundary
        # Expose management is direct local operator CS only: not remote
        # ingress, a nested expression, routine or deferred bot invocation.
        if (not b._active or not b._enabled or not b._local_surface
                or b._depth != 1 or b.restricted()
                or name not in self._owner.bindings):
            return False
        try:
            resource = self._canonical(name)
            return type(resource) is str and bool(resource) and b.authorize_resource(action, resource)
        except Exception:
            return False

    def _require(self, action, name):
        if not self._allowed(action, name):
            self._boundary._errors.fail("AC_DENIED", "Expose access denied", "AC")

    def start_service(self, name):
        self._require("start", name)
        for required in self._owner.start_closure(name):
            if required != name:
                self._require("start", required)
        self._owner.start_service(name)

    def stop_service(self, name):
        self._require("stop", name)
        self._owner.stop_service(name)

    def report(self):
        return [row for row in self._owner.report()
                if self._allowed("read", row["identity"])]

    def inventory(self):
        return tuple(row for row in self._owner.inventory()
                     if self._allowed("read", row[0]))


class _DeferredActor:
    """Private, nonserializable-by-contract service capability.

    The owning service discards it at terminal completion; no credential
    is returned to the caller. Only trusted service code may invoke it.
    """
    def __init__(self, boundary, credential, user, command):
        self._boundary = boundary
        self._credential = credential
        self.user = user
        self._command = command

    def valid(self):
        b = self._boundary
        try:
            if (not b._enabled or b._activation_failed or b._dispatcher is None
                    or self._credential is None):
                return False
            local = b._access._local_identity(self._credential)
            return (local is not None and local[0] == self.user
                    and b._access.command(self._credential, self._command) == "allow")
        except Exception:
            return False

    def command(self, name):
        return self.valid() and self._boundary._access.command(self._credential, name) == "allow"

    def authorize(self, action, resource):
        return self.valid() and self._boundary._access.decide(self._credential, action, resource) == "allow"

    def execute(self, line, restricted=False):
        if not self.valid() or self._boundary._active:
            self._boundary._errors.fail("AC_DENIED", "Deferred execution denied", "AC")
        return self._boundary.execute_authenticated(line, self._credential, restricted)

    def close(self):
        self._credential = None


class _TERContext:
    def __init__(self, boundary, trigger_credential, canonical_control):
        if not callable(trigger_credential) or not callable(canonical_control):
            raise ValueError("Explicit TER bindings required")
        self._boundary = boundary
        self._trigger = trigger_credential
        self._canonical = canonical_control

    def current(self):
        b = self._boundary
        if not b._active or not b._enabled or b._activation_failed or b._credential is None:
            b._errors.fail("AC_CONTEXT", "TER actor unavailable", "AC")
        return b._credential

    def trigger(self, name):
        b = self._boundary
        try:
            actor = self._trigger(name)
        except Exception:
            actor = None
        if actor is None or not b._enabled or b._activation_failed:
            b._errors.fail("AC_CONTEXT", "Trigger actor unavailable", "AC")
        return actor

    def authorize(self, actor, kind, name):
        b = self._boundary
        if actor is None or not b._enabled or b._activation_failed:
            return False
        try:
            resource = self._canonical(kind, name)
            return b._access.decide(actor, "write", resource) == "allow"
        except Exception:
            return False

    def authorize_read(self, actor, root, name):
        b = self._boundary
        if actor is None or not b._enabled or b._activation_failed:
            return False
        try:
            resource = self._canonical({"!": "trigger", "@": "event", "%": "runner"}[root], name)
            return b._access.decide(actor, "read", resource) == "allow"
        except Exception:
            return False

    def execute(self, actor, line):
        b = self._boundary
        if actor is None or not b._enabled or b._activation_failed:
            b._errors.fail("AC_CONTEXT", "TER actor unavailable", "AC")
        return b.execute(line, actor)


class _GuardedState:
    def __init__(self, boundary, state, canonical_resource):
        if not callable(canonical_resource):
            raise ValueError("Canonical resource resolver required")
        self._boundary = boundary
        self._state = state
        self._canonical = canonical_resource

    def _allowed(self, action, address, profile):
        if not self._boundary._active or self._boundary._activation_failed:
            return False
        if not self._boundary._enabled:
            return True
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

    def require_storage_write(self, address):
        """Private pre-admission check, exactly the ordinary write authority."""
        if self._boundary.restricted():
            self._boundary._errors.fail("CS_EFFECT", "Storage mutation not permitted", "AC")
        self._require("write", address, "storage")

    def set(self, address, value):
        self.require_storage_write(address)
        self._state.set(address, value)

    def delete(self, address):
        if self._boundary.restricted():
            self._boundary._errors.fail("CS_EFFECT", "Storage mutation not permitted", "AC")
        if (self._boundary._active and not self._boundary._enabled
                and not self._boundary._activation_failed):
            return self._state.delete(address)
        # Active delete authorization semantics remain unresolved.
        self._boundary._errors.fail("AC_DENIED", "Access denied", "AC")

    def replace_tree(self, address, entries):
        if self._boundary.restricted():
            self._boundary._errors.fail("CS_EFFECT", "Storage mutation not permitted", "AC")
        self._require("read", address, "navigation")

        def admit(action, ref):
            if action == "delete" and self._boundary._enabled:
                # Match ordinary delete: no active AC delete grant yet.
                self._boundary._errors.fail("AC_DENIED", "Access denied", "AC")
            self._require(action, ref, "storage")

        self._state.replace_tree(address, entries, admit)

    def _navigation_root(self, address):
        if address not in ("$", "#", "&"):
            self._require("read", address, "navigation")
        elif not self._boundary._active or self._boundary._activation_failed:
            self._boundary._errors.fail("AC_DENIED", "Access denied", "AC")

    def list_entries(self, address):
        self._navigation_root(address)
        result = self._state.list_entries(address)
        return [item for item in result
                if self._allowed("read", child_reference(address, item), "navigation")]

    def list_nodes(self, address):
        self._navigation_root(address)
        visible = []
        for row in self._state.list_nodes(address):
            ref = child_reference(address, row["name"])
            if not self._allowed("read", ref, "navigation"):
                continue
            leaf = row["leaf"] if self._allowed("read", ref, "storage") else None
            visible.append({"name": row["name"], "leaf": leaf,
                            "branch": row["branch"] if leaf is not None else None})
        return visible

    def list_references(self, prefix):
        if prefix not in ("$", "#", "&"):
            self._require("read", prefix, "navigation")
        elif not self._boundary._active or self._boundary._activation_failed:
            self._boundary._errors.fail("AC_DENIED", "Access denied", "AC")
        return [ref for ref in self._state.list_references(prefix)
                if self._allowed("read", ref, "storage")]

    def list_entries_complete(self, address):
        """Trusted whole-tree validators must not accept filtered children.

        Same resource decisions as ordinary navigation, but no partial
        result. Never disclose the name of a denied child.
        """
        self._require("read", address, "navigation")
        result = self._state.list_entries(address)
        for item in result:
            if not self._allowed("read", child_reference(address, item), "navigation"):
                self._boundary._errors.fail("AC_DENIED", "Access denied", "AC")
        return result
