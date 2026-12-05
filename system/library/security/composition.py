# deps: ["IAM", "AC", "HC.CS"]
# libs: ["ERROR", "PRIVATE_STORE"]
# target: CP
"""Explicit selected security composition; UNLOCKED development ABI.

Separate private persistence from the general mount registry. All
identity, structural, lineage and mutation providers are trusted build
inputs. Parent HTTP session verification uses the existing IAM client,
never username, tier, token text or remote ID as a local identity.
"""
from system.cm.iam.engine import IAM
from system.cm.accesscore.engine import AccessCore
from system.cm.accesscore.boundary import AccessBoundary
from system.lib.private_store import PrivateStore
from system.library.commands.security import register


class SecurityComposition:
    def __init__(self, instance_id, open_private, canonical_resource,
                 lineage, structural_check, resource_actions,
                 verify_local=None, parent_client=None, parent_authority=None,
                 ancestor_checks=(), management_authority=None):
        if not all(callable(fn) for fn in (open_private, canonical_resource,
                                          lineage, structural_check, resource_actions)):
            raise ValueError("Explicit security composition required")
        if parent_client is None:
            if not callable(verify_local) or parent_authority is not None:
                raise ValueError("Explicit local session provider required")
        elif (verify_local is not None or parent_authority is None
              or not callable(getattr(parent_client, "me", None))
              or not all(callable(getattr(parent_authority, name, None))
                         for name in ("memberships", "group_exists", "bind_or_create"))):
            raise ValueError("Complete parent identity authority required")
        if management_authority is not None and not callable(management_authority):
            raise ValueError("Invalid management authority")
        self._instance = instance_id
        self._open = open_private
        self._canonical = canonical_resource
        self._lineage = lineage
        self._structural = structural_check
        self._actions = resource_actions
        self._local = verify_local
        self._client = parent_client
        self._parent = parent_authority
        self._ceilings = tuple(ancestor_checks)
        self._authority = management_authority
        self._adapter = None
        self._iam = self._ac = self._boundary = None
        self._used = False
        self._registered = False

    def __call__(self, root, components, state, errors):
        if self._used:
            raise ValueError("Security composition requires fresh BOOT")
        self._used = True
        try:
            self._adapter = self._open()
            iam_store = PrivateStore(self._adapter, "iam", self._instance)
            ac_store = PrivateStore(self._adapter, "ac", self._instance)
            self._iam = IAM(iam_store.load(), self._verify, iam_store.save,
                            self._parent)
            self._ac = AccessCore(self._instance, ac_store.load(),
                                  self._iam.resolve, self._lineage,
                                  self._structural, self._ceilings,
                                  self._actions, ac_store.save)
            # Reject persisted grants to retired/unknown principals at boot.
            # Exact command declarations are checked by AC on every use.
            for surface in self._ac.snapshot().values():
                for actions in surface.values():
                    for grants in actions.values():
                        for kind in ("user", "group"):
                            if any(not self._iam.has_principal(kind, uid)
                                   for uid in grants.get(kind, ())):
                                raise ValueError("Unknown persisted principal")
            self._boundary = AccessBoundary(self._ac, errors)
            return self._boundary, self._boundary.guarded_state(state, self._canonical)
        except Exception:
            self.close()
            errors.fail("SECURITY_STORE", "Security composition unavailable", "AC")

    def _verify(self, credential):
        if self._iam is None or self._adapter is None or credential is None:
            return None
        try:
            if self._client is None:
                return self._local(credential)
            identity = self._client.me(credential)
            if type(identity) is not dict:
                return None
            return self._iam.local_for_parent(identity.get("parent_id"))
        except Exception:
            return None

    def register_management(self, registry, errors):
        """Trusted command setup only. No management commands by default."""
        if self._boundary is None or self._registered:
            raise ValueError("Management registration unavailable")
        self._registered = True
        if self._authority is not None:
            register(registry, errors, self._boundary, self._ac,
                     self._iam, self._authority)

    def close(self):
        adapter, self._adapter = self._adapter, None
        self._iam = self._ac = self._boundary = None
        if adapter is not None:
            adapter.close()
