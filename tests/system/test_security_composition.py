# deps: ["BOOT", "HC.CS", "IAM", "AC", "MEM", "SQLITE"]
# libs: ["ERROR", "PRIVATE_STORE"]
# target: CP
"""Native security composition: private SQLite persistence and IAM bindings."""
import json
import os
import tempfile
from system.boot import Boot
from system.lib.private_store import PrivateStore
from system.library.adapters.mem import create_adapter as mem
from system.library.adapters.sqlite import create_adapter as sqlite
from system.library.security.composition import SecurityComposition
from system.library.commands.basic import register
from system.library.adapters.iam_http import IAMHTTPClient
from system.lib.contracts.errors import Error


def provision(path, parent=False):
    adapter = sqlite(path)
    try:
        users = ({"u": {"parent_id": "remote-u"}, "admin": {"parent_id": "remote-admin"}}
                 if parent else {"u": {"groups": []}, "admin": {"groups": []}})
        groups = {"g": {"parent_id": "remote-g"}} if parent else {"g": {}}
        PrivateStore(adapter, "iam", "local").provision({"users": users, "groups": groups})
        PrivateStore(adapter, "ac", "local").provision({
            "commands": {"get": {"execute": {"all": True}},
                         "ac.grant": {"execute": {"user": ["admin"]}},
                         "iam.memberships.set": {"execute": {"user": ["admin"]}}},
            "resources": {"$value": {"read": {"group": ["g"]}}}})
    finally:
        adapter.close()


def fixture(root, path, sessions, parent_client=None, parent_authority=None,
            management=True, instance="local"):
    config = {"state": {"backend": "mem", "bindings": {
                        "$MEM": {"adapter": "mem", "config": {}}}},
              "event": {"capacity": 4}, "runner": {"capacity": 4},
              "ac": {"enabled": True}}
    security = SecurityComposition(
        instance, lambda: sqlite(path), lambda mount, key: key,
        lambda resource: (resource,), lambda *args: "allow",
        lambda resource, action: resource == "$value" and action == "read",
        verify_local=sessions.get if parent_client is None else None,
        parent_client=parent_client, parent_authority=parent_authority,
        management_authority=(lambda actor, command, details:
            actor == "admin" and command == "iam.memberships.set"
            and details == ("u", ("g",))) if management else None)

    def commands(registry, state, ter, expose, root, components, errors, execute, authorize):
        names = register(registry, errors, state, ter, expose)
        security.register_management(registry, errors)
        return names

    def restore(state, components):
        state.set("$value", False)
        return {}, {}, {}

    return Boot("CP", root, ("$MEM",), (), "$MEM",
                {"mem": (mem, ("storage", "navigation"))}, None,
                restore, lambda *args: True,
                reader=lambda path: json.dumps(config), script_reader=lambda root: None,
                access_setup=security, contextual_command_setup=commands)


def test_persistence():
    with tempfile.TemporaryDirectory() as root:
        path = os.path.join(root, "security.sqlite")
        provision(path)
        sessions = {"session-u": "u", "session-admin": "admin"}
        boot = fixture(root, path, sessions)
        try:
            boot.start()
            assert boot.execute("get $value", "session-u").is_failure()
            assert boot.execute('iam.memberships.set u ["g"]', "session-u").is_failure()
            assert boot.execute("ac.grant resources $value read user admin", "session-admin").is_failure()
            boot.execute('iam.memberships.set u ["g"]', "session-admin").require_success()
            assert boot.execute("get $value", "session-u").value is False
            assert boot.execute("get iam", "session-u").is_failure()
            sessions.pop("session-u")
            assert boot.execute("get $value", "session-u").is_failure()
        finally:
            boot.close()
        sessions["session-new"] = "u"
        boot = fixture(root, path, sessions)
        try:
            boot.start()
            assert boot.execute("get $value", "session-new").value is False
            assert boot.execute("get $value", "session-u").is_failure()
        finally:
            boot.close()


def test_missing_store():
    with tempfile.TemporaryDirectory() as root:
        path = os.path.join(root, "security.sqlite")
        boot = fixture(root, path, {})
        try:
            boot.start()
        except Error as error:
            assert error.record["code"] == "SECURITY_STORE"
            assert boot.status() == "failed"
        else:
            raise AssertionError("Missing security records accepted")
        finally:
            boot.close()
        provision(path)
        boot = fixture(root, path, {}, instance="wrong")
        try:
            boot.start()
        except Error as error:
            assert error.record["code"] == "SECURITY_STORE"
        else:
            raise AssertionError("Wrong private store identity accepted")
        finally:
            boot.close()


def test_parent_binding():
    class Parent:
        def __init__(self):
            self.groups = ["remote-g"]

        def memberships(self, parent_id):
            return self.groups if parent_id == "remote-u" else []

        def group_exists(self, group_id):
            return group_id == "remote-g"

        def bind_or_create(self, *args):
            raise AssertionError("Session verification must not create identities")

    sessions = {"parent-token": "remote-u", "unknown-token": "unknown"}
    calls = []

    def transport(method, url, payload, token):
        calls.append((method, url))
        uid = sessions.get(token)
        return {"ok": uid is not None, "contract": "iam.light", "version": "1.1",
                "auth_level": "light", "user": {"id": uid, "status": "active",
                "username": "u", "verified": True, "tier": 999}}

    parent = Parent()
    client = IAMHTTPClient("ke", host="example.test", transport=transport)
    with tempfile.TemporaryDirectory() as root:
        path = os.path.join(root, "security.sqlite")
        provision(path, parent=True)
        boot = fixture(root, path, {}, client, parent, management=False)
        try:
            boot.start()
            assert boot.execute("get $value", "parent-token").value is False
            assert boot.execute("get $value", "unknown-token").is_failure()
            assert boot.execute("get $value", "remote-u").is_failure()
            parent.groups = []
            assert boot.execute("get $value", "parent-token").is_failure()
            parent.groups = ["remote-g"]
            assert boot.execute("get $value", "parent-token").value is False
            sessions.pop("parent-token")
            assert boot.execute("get $value", "parent-token").is_failure()
            assert all(method == "GET" and url == "https://example.test/iam/api/me.php?domain=ke"
                       for method, url in calls)
            assert calls
        finally:
            boot.close()


SECURITY_CASES = (("SECURITY.persistence", test_persistence),
                  ("SECURITY.missing_store", test_missing_store),
                  ("SECURITY.parent_binding", test_parent_binding))
