# deps: []
# libs: []
# target: MP
"""AccessCore positive allowlist, instance-local authorization.

UNLOCKED runtime ABI. Local IAM supplies authenticated identity and current
local group IDs. The owning structure supplies canonical lineage; AccessCore
does not invent hierarchy or resolve resources. Ancestor checks are trusted
instance-aware ceilings, never a source of local grants.
"""


def _id(value):
    return (type(value) is str and bool(value)
            and not any(c.isspace() or c in "\x00*" for c in value))


def _copy(value):
    if type(value) is dict:
        return {key: _copy(item) for key, item in value.items()}
    if type(value) is list:
        return [_copy(item) for item in value]
    return value


def _validate(policy):
    if type(policy) is not dict or set(policy) != {"commands", "resources"}:
        raise ValueError("Invalid AC policy")
    for kind in ("commands", "resources"):
        surface = policy[kind]
        if type(surface) is not dict:
            raise ValueError("Invalid AC surface")
        for target, actions in surface.items():
            if not _id(target) or type(actions) is not dict or not actions:
                raise ValueError("Invalid AC target")
            for action, grants in actions.items():
                if not _id(action) or (kind == "commands" and action != "execute"):
                    raise ValueError("Invalid AC action")
                if (type(grants) is not dict or not grants
                        or not set(grants).issubset({"user", "group", "all"})):
                    raise ValueError("Invalid AC principals")
                for principal, values in grants.items():
                    if principal == "all":
                        if values is not True:
                            raise ValueError("Invalid AC all grant")
                    elif (type(values) is not list or not values
                          or not all(_id(item) for item in values)
                          or len(set(values)) != len(values)):
                        raise ValueError("Invalid AC principal IDs")
    return _copy(policy)


class AccessCore:
    def __init__(self, instance_id, policy, identity, lineage,
                 structural_check, ancestor_checks=(), resource_actions=None,
                 persist=None):
        """All providers are trusted local composition bindings.

        identity(subject) -> (local_user_id, local_group_ids) or None.
        It must verify a live local authentication context, not trust
        a caller-provided identity or group list.
        lineage(resource) -> canonical path tuple, root to resource inclusive.
        structural_check(instance_id, subject, action, resource, context)
        and each ancestor check return exact 'allow' or 'deny'.
        """
        if not _id(instance_id) or not all(callable(fn) for fn in
                (identity, lineage, structural_check)):
            raise ValueError("Invalid AC composition")
        self._instance = instance_id
        self._identity = identity
        self._lineage = lineage
        self._structural = structural_check
        self._ancestors = tuple(ancestor_checks)
        if not all(callable(fn) for fn in self._ancestors):
            raise ValueError("Invalid ancestor authority")
        if resource_actions is not None and not callable(resource_actions):
            raise ValueError("Invalid resource declaration provider")
        if persist is not None and (not callable(persist) or resource_actions is None):
            raise ValueError("Persistent policy requires declaration provider")
        self._resource_actions = resource_actions
        self._persist = persist
        self._commands = None
        self._failed = False
        self._policy = _validate(policy)

    def bind_commands(self, registry):
        """Trusted composition binds the actual sealed CS registry once."""
        if self._commands is not None:
            raise ValueError("Command surface already bound")
        registry.resolve("")
        self._commands = registry

    def _declared(self, kind, target, action):
        if kind == "commands":
            return (action == "execute" and self._commands is not None
                    and self._commands.resolve(target) is not None)
        if kind == "resources":
            return (self._resource_actions is not None
                    and self._resource_actions(target, action) is True)
        return False

    def change_grant(self, kind, target, action, principal, value, grant,
                     principal_exists):
        """Private mutation for independently authorized management only.

        No parent mutations until counterpart synchronization is available.
        Revocation removes an exact grant, not an inherited permission.
        """
        if (self._failed or self._persist is None or self._ancestors
                or type(grant) is not bool or not _id(target) or not _id(action)
                or principal not in ("all", "user", "group")
                or (principal == "all" and value is not None)
                or (principal != "all" and not _id(value))):
            raise ValueError("Policy mutation unavailable")
        if kind not in ("commands", "resources"):
            raise ValueError("Invalid grant kind")
        if grant and (not self._declared(kind, target, action)
                      or principal_exists(principal, value) is not True):
            raise ValueError("Undeclared capability or principal")
        candidate = self.snapshot()
        surface = candidate[kind]
        if grant:
            grants = surface.setdefault(target, {}).setdefault(action, {})
            if principal == "all":
                if grants.get("all") is True:
                    return
                grants["all"] = True
            else:
                values = grants.setdefault(principal, [])
                if value in values:
                    return
                values.append(value)
                values.sort()
        else:
            actions = surface.get(target, {})
            grants = actions.get(action, {})
            if principal == "all":
                if grants.pop("all", None) is None:
                    raise ValueError("Exact grant absent")
            else:
                values = grants.get(principal, [])
                if value not in values:
                    raise ValueError("Exact grant absent")
                values.remove(value)
                if not values:
                    del grants[principal]
            if not grants:
                del actions[action]
            if not actions:
                del surface[target]
        candidate = _validate(candidate)
        # A writer may have committed even if it reports failure.
        self._failed = True
        if self._persist(_copy(candidate)) is not True:
            raise RuntimeError("Policy persistence failed")
        self._policy = candidate
        self._failed = False

    def snapshot(self):
        return _copy(self._policy)

    def replace_policy(self, policy):
        """Trusted provisioning only, no command/user access to this API."""
        if self._persist is not None or self._failed:
            raise ValueError("Persistent policy requires governed mutation")
        self._policy = _validate(policy)

    def _local_identity(self, subject):
        if self._failed:
            return None
        result = self._identity(subject)
        if type(result) not in (tuple, list) or len(result) != 2:
            return None
        user, groups = result
        if (not _id(user) or type(groups) not in (tuple, list)
                or not all(_id(group) for group in groups)):
            return None
        return user, set(groups)

    def _decide(self, kind, subject, action, target, context):
        if not _id(target) or not _id(action) or type(context) is not dict:
            return "deny"
        try:
            if kind == "commands" and (self._commands is not None or self._persist is not None):
                if not self._declared(kind, target, action):
                    return "deny"
            if kind == "resources" and self._resource_actions is not None:
                if not self._declared(kind, target, action):
                    return "deny"
            local = self._local_identity(subject)
            if local is None:
                return "deny"
            user, groups = local
            if self._structural(self._instance, user, action, target, context) != "allow":
                return "deny"
            if kind == "commands":
                if action != "execute":
                    return "deny"
                paths = (target,)
            else:
                paths = self._lineage(target)
                if (type(paths) not in (tuple, list) or not paths
                        or paths[-1] != target or not all(_id(p) for p in paths)
                        or len(set(paths)) != len(paths)):
                    return "deny"
            allowed = False
            for path in paths:
                if kind == "resources" and self._resource_actions is not None:
                    if not self._declared(kind, path, action):
                        continue
                grant = self._policy[kind].get(path, {}).get(action, {})
                if (grant.get("all") is True or user in grant.get("user", ())
                        or any(group in groups for group in grant.get("group", ()))):
                    allowed = True
                    break
            if not allowed:
                return "deny"
            for ceiling in self._ancestors:
                if ceiling(self._instance, user, action, target, context) != "allow":
                    return "deny"
            return "allow"
        except Exception:
            return "deny"

    def command(self, subject, name):
        return self._decide("commands", subject, "execute", name, {})

    def decide(self, subject, action, resource, context=None):
        return self._decide("resources", subject, action, resource,
                            {} if context is None else context)
