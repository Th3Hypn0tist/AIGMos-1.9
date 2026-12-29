# deps: ["BOOT", "HC.STATE", "DWH", "AC", "MEM"]
# libs: ["ERROR"]
# target: CP
"""Native local DWH admission and actual CS/AC integration."""
import json
from system.boot import Boot
from system.cm.dwh.state import DWHState
from system.cm.accesscore.boundary import AccessBoundary
from system.cm.accesscore.engine import AccessCore
from system.lib.contracts.errors import Error
from system.library.adapters.mem import MemAdapter, create_adapter
from system.library.commands.basic import register


class Tracked(MemAdapter):
    def __init__(self):
        super().__init__()
        self.calls = []

    def get_entry(self, key):
        self.calls.append(("read", key))
        return super().get_entry(key)

    def set(self, key, value):
        self.calls.append(("write", key))
        return super().set(key, value)

    def probe(self):
        return True


def fixture(ac=False, selected=True):
    mounts = ("$MEM", "#PSQL:index:chats", "#PSQL:knowledge:chats",
              "#PSQL:index:chats:private", "#PSQL:index:chats:unbound")
    index, knowledge, private, unbound = mounts[1:]
    config = {"state": {"bindings": {
        "$MEM": {"adapter": "mem", "config": {}},
        index: {"adapter": "tracked", "config": {}},
        knowledge: {"adapter": "tracked", "config": {}},
        private: {"adapter": "tracked", "config": {}}},
        "backend": "mem", "structured": True},
        "event": {"capacity": 4}, "runner": {"capacity": 4}}
    if ac:
        config["ac"] = {"enabled": True}
    instances = []
    authority = []
    rows = {
        ("$MEM", "$value"): ("$value", ("storage",), ("read", "write")),
        (index, ""): ("#IDX", ("navigation",), ("read",)),
        (index, "0001"): ("#IDX:0001", ("storage", "navigation"), ("read",)),
        (index, "0002"): ("#IDX:0002", ("storage", "navigation"), ("read",)),
        (knowledge, ""): ("#KNOW", ("navigation",), ("read",)),
        (knowledge, "0001"): ("#KNOW:0001", ("storage", "navigation"), ("read", "write")),
        (private, ""): ("#PRIVATE", ("navigation",), ("read",)),
    }

    def factory():
        instance = Tracked()
        instances.append(instance)
        return instance

    def state_setup(root, components, state, errors):
        return DWHState(state, lambda mount, key: rows.get((mount, key)), errors)

    def access_setup(root, components, state, errors):
        policy = {"commands": {name: {"execute": {"all": True}}
                   for name in ("get", "set", "ls", "delete")},
                  "resources": {name: {"read": {"all": True}, "write": {"all": True}}
                   for name in ("#IDX", "#IDX:0001", "#KNOW", "#KNOW:0001", "$value",
                                "#PRIVATE:secret", "#IDX:unknown")}}
        engine = AccessCore("local", policy,
            lambda token: ("u", ()) if token == "valid" else None,
            lambda resource: (resource,), lambda *args: "allow")
        authority.append(engine)
        boundary = AccessBoundary(engine, errors)
        return boundary, boundary.guarded_state(state, state.canonical_resource)

    def restore(state, components):
        state.set(index + ":0001", False)
        state.set(index + ":0002", 2)
        state.set(index + ":unknown", "not declared")
        state.set(knowledge + ":0001", 0)
        state.set(private + ":secret", "private")
        return {}, {}, {}

    def contextual(registry, state, ter, expose, root, components, errors, execute, authorize):
        return register(registry, errors, state, ter, expose)

    boot = Boot("CP", ".", mounts, (), "$MEM",
                {"mem": (create_adapter, ("storage", "navigation")),
                 "tracked": (factory, ("storage", "navigation", "probe"))},
                None, restore, lambda *args: True,
                reader=lambda path: json.dumps(config), script_reader=lambda root: None,
                contextual_command_setup=contextual,
                state_setup=state_setup if selected else None,
                adapter_interfaces={"probe": ("probe",)},
                access_setup=access_setup if ac else None)
    boot.start()
    return boot, instances, authority, rows


def test_exact_admission():
    boot, instances, _, rows = fixture()
    try:
        index = "#PSQL:index:chats"
        knowledge = "#PSQL:knowledge:chats"
        assert boot.execute("get " + index + ":0001").value is False
        assert boot.execute("get " + knowledge + ":0001").value == 0
        assert boot.execute("set " + index + ":0001 9").error.record["code"] == "DWH_DENIED"
        assert boot.execute("get " + index + ":unknown").error.record["code"] == "DWH_DENIED"
        assert boot.execute("get " + index + ":private:secret").error.record["code"] == "DWH_DENIED"
        assert boot.execute("get " + index + ":unbound:0001").error.record["code"] == "MOUNT_UNKNOWN"
        # Logical navigation includes separately mounted, exactly declared
        # children, but not undeclared entries or unbound mounts.
        assert boot.execute("ls " + index).value == ["0001", "0002", "private"]
        assert boot.execute("ls " + index + " --typed").value == [
            {"name": "0001", "leaf": True, "branch": False},
            {"name": "0002", "leaf": True, "branch": False},
            {"name": "private", "leaf": None, "branch": None},
        ]
        assert boot.execute("ls " + index + ":private").value == []
        private_key = (index + ":private", "")
        private_row = rows.pop(private_key)
        assert boot.execute("ls " + index).value == ["0001", "0002"]
        assert boot.execute("ls " + index + ":private").error.record["code"] == "DWH_DENIED"
        rows[private_key] = private_row
        assert boot.execute("delete " + knowledge + ":0001").error.record["code"] == "DWH_DENIED"
        boot.execute("set " + knowledge + ":0001 null").require_success()
        assert boot.execute("get " + knowledge + ":0001").value is None
        assert boot.execute("get " + index + ":0001").value is False
        assert all(("read", "unknown") not in instance.calls
                   and ("read", "secret") not in instance.calls for instance in instances)
    finally:
        boot.close()


def test_ac_intersection():
    boot, instances, authority, rows = fixture(ac=True)
    try:
        index = "#PSQL:index:chats"
        knowledge = "#PSQL:knowledge:chats"
        assert boot.execute("get " + index + ":0001").is_failure()
        assert boot.execute("get " + index + ":0001", "valid").value is False
        assert boot.execute("get " + index + ":0002", "valid").is_failure()
        assert boot.execute("ls " + index, "valid").value == ["0001"]
        assert boot.execute("ls " + index + " --typed", "valid").value == [
            {"name": "0001", "leaf": True, "branch": False}
        ]
        # A grant cannot create a path or override a declared read-only resource.
        assert boot.execute("get " + index + ":unknown", "valid").is_failure()
        assert boot.execute("get " + index + ":private:secret", "valid").is_failure()
        assert boot.execute("set " + index + ":0001 9", "valid").is_failure()
        assert boot.execute("get " + index + ":0001", "valid").value is False
        assert boot.execute("set " + knowledge + ":0001 7", "valid").cso() == "OK"
        policy = authority[0].snapshot()
        policy["resources"].pop("#KNOW:0001")
        authority[0].replace_policy(policy)
        assert boot.execute("get " + knowledge + ":0001", "valid").is_failure()
        assert all(("read", "unknown") not in instance.calls
                   and ("read", "secret") not in instance.calls for instance in instances)
    finally:
        boot.close()


def test_provider_failure():
    boot, instances, _, rows = fixture()
    try:
        key = ("#PSQL:index:chats", "0001")
        for invalid in (None, ("#IDX:0001", ("bad",), ("read",)),
                        ("#IDX:0001", ("storage",), ("invalid",)),
                        ("*wildcard", ("storage",), ("read",))):
            rows[key] = invalid
            assert boot.execute("get #PSQL:index:chats:0001").error.record["code"] == "DWH_DENIED"
        assert all(("read", "0001") not in instance.calls for instance in instances)
        rows[key] = ("#IDX:0001", ("navigation",), ("read",))
        assert boot.execute("get #PSQL:index:chats:0001").error.record["code"] == "DWH_DENIED"
        assert boot.execute("ls #PSQL:index:chats --typed").value[0] == {
            "name": "0001", "leaf": None, "branch": None
        }
    finally:
        boot.close()


def test_unselected_and_basic():
    for selected in (True, False):
        boot, _, _, _ = fixture(selected=selected)
        try:
            boot.execute("set $value 0").require_success()
            assert boot.execute("get $value").value == 0
            result = boot.execute("get #PSQL:index:chats:unknown")
            if selected:
                assert result.is_failure()
            else:
                assert result.value == "not declared"
        finally:
            boot.close()


DWH_CASES = (("DWH.exact_admission", test_exact_admission),
             ("DWH.ac_intersection", test_ac_intersection),
             ("DWH.provider_failure", test_provider_failure),
             ("DWH.unselected_and_basic", test_unselected_and_basic))
