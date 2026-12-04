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
                 structural_check, ancestor_checks=()):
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
        self._policy = _validate(policy)

    def snapshot(self):
        return _copy(self._policy)

    def replace_policy(self, policy):
        """Trusted provisioning only, no command/user access to this API."""
        self._policy = _validate(policy)

    def _local_identity(self, subject):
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
