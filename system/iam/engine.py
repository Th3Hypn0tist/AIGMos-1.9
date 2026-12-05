# deps: []
# libs: []
# target: MP
"""Local IAM identity and membership registry, not a credential verifier.

Trusted authentication provider verifies an opaque session on each lookup.
Parent identity IDs and group IDs never enter AccessCore. Parent callbacks
are identity-authority interfaces, not caller-supplied claims.
UNLOCKED, synchronous single-writer development ABI.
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


class IAM:
    def __init__(self, data, verify_session, persist, parent=None):
        """verify_session(credential) -> authenticated LOCAL user ID or None.
        persist(snapshot) must return True only on committed success.
        parent, if present, is a trusted bound identity authority:
          bind_or_create(local_id, proof) -> verified parent user ID
          memberships(parent_id) -> current parent group ID list or None
          group_exists(parent_group_id) -> bool
        """
        if not callable(verify_session) or not callable(persist):
            raise ValueError("Invalid IAM composition")
        self._verify = verify_session
        self._persist = persist
        self._parent = parent
        self._data = self._validate(data)
        self._failed = False

    def _validate(self, data):
        if type(data) is not dict or set(data) != {"users", "groups"}:
            raise ValueError("Invalid IAM registry")
        users, groups = data["users"], data["groups"]
        if type(users) is not dict or type(groups) is not dict:
            raise ValueError("Invalid IAM registry")
        parent_ids = set()
        for gid, group in groups.items():
            if not _id(gid) or type(group) is not dict:
                raise ValueError("Invalid group")
            if self._parent is None:
                if group:
                    raise ValueError("Unexpected group binding")
            elif set(group) != {"parent_id"} or not _id(group["parent_id"]):
                raise ValueError("Invalid parent group binding")
            elif group["parent_id"] in parent_ids:
                raise ValueError("Duplicate parent group binding")
            else:
                parent_ids.add(group["parent_id"])
        parent_ids = set()
        for uid, user in users.items():
            if not _id(uid) or type(user) is not dict:
                raise ValueError("Invalid user")
            if self._parent is None:
                if set(user) != {"groups"} or type(user["groups"]) is not list:
                    raise ValueError("Invalid local memberships")
                if (not all(_id(g) and g in groups for g in user["groups"])
                        or len(set(user["groups"])) != len(user["groups"])):
                    raise ValueError("Unknown or duplicate group")
            elif set(user) != {"parent_id"} or not _id(user["parent_id"]):
                raise ValueError("Invalid parent user binding")
            elif user["parent_id"] in parent_ids:
                raise ValueError("Duplicate parent user binding")
            else:
                parent_ids.add(user["parent_id"])
        return _copy(data)

    def snapshot(self):
        return _copy(self._data)

    def _require_available(self):
        if self._failed:
            raise RuntimeError("IAM persistence uncertain; restart required")

    def _commit(self, data):
        self._require_available()
        candidate = self._validate(data)
        self._failed = True
        if self._persist(_copy(candidate)) is not True:
            raise RuntimeError("IAM persistence failed")
        self._data = candidate
        self._failed = False

    def create_user(self, uid, proof=None):
        self._require_available()
        if not _id(uid) or uid in self._data["users"]:
            raise ValueError("Invalid or existing user")
        candidate = self.snapshot()
        if self._parent is None:
            candidate["users"][uid] = {"groups": []}
        else:
            parent_id = self._parent.bind_or_create(uid, proof)
            if not _id(parent_id):
                raise ValueError("Parent binding failed")
            candidate["users"][uid] = {"parent_id": parent_id}
        self._commit(candidate)

    def create_group(self, gid, parent_id=None):
        self._require_available()
        if not _id(gid) or gid in self._data["groups"]:
            raise ValueError("Invalid or existing group")
        candidate = self.snapshot()
        if self._parent is None:
            if parent_id is not None:
                raise ValueError("Parent unavailable")
            candidate["groups"][gid] = {}
        else:
            if not _id(parent_id) or self._parent.group_exists(parent_id) is not True:
                raise ValueError("Parent group unavailable")
            candidate["groups"][gid] = {"parent_id": parent_id}
        self._commit(candidate)

    def set_memberships(self, uid, groups):
        self._require_available()
        if self._parent is not None:
            raise ValueError("Memberships owned by parent")
        candidate = self.snapshot()
        if uid not in candidate["users"]:
            raise ValueError("Unknown user")
        candidate["users"][uid]["groups"] = groups
        self._commit(candidate)

    def delete_group(self, gid):
        self._require_available()
        if self._parent is not None:
            raise ValueError("Groups owned by parent")
        candidate = self.snapshot()
        del candidate["groups"][gid]
        for user in candidate["users"].values():
            if gid in user["groups"]:
                user["groups"].remove(gid)
        self._commit(candidate)

    def remove_user(self, uid):
        self._require_available()
        candidate = self.snapshot()
        del candidate["users"][uid]
        self._commit(candidate)

    def has_principal(self, kind, value):
        if self._failed:
            return False
        if kind == "user":
            return _id(value) and value in self._data["users"]
        if kind == "group":
            return _id(value) and value in self._data["groups"]
        return kind == "all" and value is None

    def local_for_parent(self, parent_id):
        """Exact existing identity binding; never create or infer a user."""
        self._require_available()
        if self._parent is None or not _id(parent_id):
            return None
        for uid, user in self._data["users"].items():
            if user["parent_id"] == parent_id:
                return uid
        return None

    def resolve(self, credential):
        try:
            self._require_available()
            uid = self._verify(credential)
            if not _id(uid) or uid not in self._data["users"]:
                return None
            user = self._data["users"][uid]
            if self._parent is None:
                return uid, tuple(user["groups"])
            groups = self._parent.memberships(user["parent_id"])
            if type(groups) not in (tuple, list) or not all(_id(g) for g in groups):
                return None
            result = []
            for local_id, binding in self._data["groups"].items():
                parent_id = binding["parent_id"]
                if parent_id in groups and self._parent.group_exists(parent_id) is True:
                    result.append(local_id)
            return uid, tuple(sorted(result))
        except Exception:
            return None
