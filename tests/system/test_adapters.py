# deps: ["MEM"]
# libs: ["ERROR", "ADAPTER_REGISTRY", "MOUNT_REGISTRY"]
# target: CP
"""Native adapter, mount and MEM tests; isolated fixtures, no persistent data."""

from system.lib.adapter_registry import AdapterRegistry
from system.lib.mount_registry import MountRegistry
from system.library.adapters.mem import MemAdapter, create_adapter
from system.lib.contracts.errors import Error, ErrorSystem


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def expect_error(function, expected):
    try:
        function()
    except expected as error:
        return error
    raise AssertionError("Expected failure was not raised")


def test_registry_lifecycle():
    errors = ErrorSystem()
    registry = AdapterRegistry(errors)
    registry.register("mem", create_adapter)
    check(registry.names() == ("mem",), "Wrong registered names")
    check(expect_error(lambda: registry.create_adapter("mem"), Error)
          .record["code"] == "ADAPTER_UNSEALED", "Unsealed creation allowed")
    check(expect_error(lambda: registry.register("mem", create_adapter), Error)
          .record["code"] == "ADAPTER_DUPLICATE", "Duplicate registration allowed")
    registry.seal()
    check(expect_error(lambda: registry.register("other", create_adapter), Error)
          .record["code"] == "ADAPTER_SEALED", "Sealed registration allowed")
    check(expect_error(lambda: registry.create_adapter("missing"), Error)
          .record["code"] == "ADAPTER_UNKNOWN", "Unknown adapter accepted")


def test_registry_instances():
    registry = AdapterRegistry(ErrorSystem())
    registry.register("mem", create_adapter)
    registry.seal()
    first = registry.create_adapter("mem")
    second = registry.create_adapter("mem")
    first.set("item", 1)
    check(first is not second and second.get_entry("item") == (False, None),
          "Adapter instances share storage")
    first.close()
    second.close()


def test_registry_invalid_factory():
    errors = ErrorSystem()
    registry = AdapterRegistry(errors)

    def broken():
        raise ValueError("secret-marker")

    registry.register("broken", broken)
    registry.register("invalid", lambda: object())
    registry.seal()
    error = expect_error(lambda: registry.create_adapter("broken"), Error)
    check(error.record["code"] == "ADAPTER_CREATE", "Wrong factory error")
    check("secret-marker" not in str(error.record), "Factory details leaked")
    check(expect_error(lambda: registry.create_adapter("invalid"), Error)
          .record["code"] == "ADAPTER_INTERFACE", "Invalid interface accepted")


def test_mem_presence():
    mem = MemAdapter()
    check(mem.get_entry("key") == (False, None), "Missing entry")
    for value in (None, False, 0, "", [], {}):
        mem.set("key", value)
        present, result = mem.get_entry("key")
        check(present and type(result) is type(value) and result == value,
              "Stored value changed")
    mem.close()


def test_mem_isolation():
    mem = MemAdapter()
    original = {"nested": [{"value": 1}]}
    mem.set("key", original)
    original["nested"][0]["value"] = 2
    present, read = mem.get_entry("key")
    check(present and read["nested"][0]["value"] == 1, "Write alias leaked")
    read["nested"][0]["value"] = 3
    check(mem.get_entry("key")[1]["nested"][0]["value"] == 1, "Read alias leaked")
    mem.close()


def test_mem_atomic_rejection():
    mem = MemAdapter()
    mem.set("key", 7)
    cycle = []
    cycle.append(cycle)
    for value in (object(), cycle, {1: "x"}, float("nan"), float("inf")):
        expect_error(lambda: mem.set("key", value), ValueError)
        check(mem.get_entry("key") == (True, 7), "Invalid write changed value")
    mem.close()


def test_mem_delete_list():
    mem = MemAdapter()
    mem.set("b", 2)
    mem.set("a", 1)
    check(mem.list_symbols() == ["a", "b"], "Non-deterministic symbol order")
    mem.delete("a")
    mem.delete("a")
    check(mem.list_symbols() == ["b"], "Delete failed")
    check(mem.get_entry("a") == (False, None), "Deleted item remains")
    mem.close()


def test_mem_close():
    mem = MemAdapter()
    mem.set("item", 1)
    mem.close()
    mem.close()
    for operation in (lambda: mem.get_entry("item"), lambda: mem.set("item", 2),
                      lambda: mem.delete("item"), mem.list_symbols):
        expect_error(operation, RuntimeError)
    check(MemAdapter().get_entry("item") == (False, None), "MEM survived restart")


ADAPTER_CASES = (
    ("ADAPTER.registry_lifecycle", test_registry_lifecycle),
    ("ADAPTER.registry_instances", test_registry_instances),
    ("ADAPTER.invalid_factory", test_registry_invalid_factory),
)

MEM_CASES = (
    ("MEM.presence", test_mem_presence),
    ("MEM.isolation", test_mem_isolation),
    ("MEM.atomic_rejection", test_mem_atomic_rejection),
    ("MEM.delete_list", test_mem_delete_list),
    ("MEM.close", test_mem_close),
)


def mount_fixture(standard=("#KE:index", "#KE:knowledge"), required=()):
    errors = ErrorSystem()
    adapters = AdapterRegistry(errors)
    adapters.register("mem", create_adapter)
    adapters.seal()
    return MountRegistry(errors, adapters, standard, required)


def mem_binding():
    return {"adapter": "mem", "config": {}}


def test_mount_resolution():
    mounts = mount_fixture()
    mounts.configure({
        "#KE:index": mem_binding(),
        "#KE:knowledge": mem_binding(),
        "#KE:index:cgpt": mem_binding(),
    }, custom=("#KE:index:cgpt",))
    try:
        index = mounts.resolve("#KE:index")
        knowledge = mounts.resolve("#KE:knowledge")
        cgpt = mounts.resolve("#KE:index:cgpt")
        check(index is not knowledge and index is not cgpt
              and cgpt is not knowledge, "Mount instances shared")
        check(mounts.resolve_address("#KE:index") == ("#KE:index", index, ""),
              "Exact mount address changed")
        check(mounts.resolve_address("#KE:index:cgpt:chats:12345")
              == ("#KE:index:cgpt", cgpt, "chats:12345"),
              "Longest prefix or remaining address incorrect")
        check(mounts.resolve_address("#KE:index:cgpt2:chats:12345")
              == ("#KE:index", index, "cgpt2:chats:12345"),
              "Prefix matched without segment boundary")
        check(mounts.resolve_address("#KE:knowledge:topics:19192")
              == ("#KE:knowledge", knowledge, "topics:19192"),
              "Entity address remainder changed")
        check(expect_error(lambda: mounts.resolve_address("#KE:index2"), Error)
              .record["code"] == "MOUNT_UNKNOWN", "Partial mount match accepted")
    finally:
        mounts.close()


def test_mount_no_fallback():
    mounts = mount_fixture(("#KE:index", "#KE:index:cgpt"))
    mounts.configure({"#KE:index": mem_binding()})
    try:
        check(expect_error(lambda: mounts.resolve_address(
              "#KE:index:cgpt:chats:12345"), Error)
              .record["code"] == "MOUNT_UNKNOWN",
              "Unbound child mount fell back to parent")
        check(expect_error(lambda: mounts.resolve_address(""), Error)
              .record["code"] == "MOUNT_ADDRESS", "Empty address accepted")
    finally:
        mounts.close()


def test_mount_isolation_inventory():
    mounts = mount_fixture()
    mounts.configure({"#KE:knowledge": mem_binding(),
                      "#KE:index": mem_binding()})
    try:
        check(mounts.names() == ("#KE:index", "#KE:knowledge"),
              "Incorrect mount inventory")
        check(mounts.inventory() == (("#KE:index", "mem"),
                                     ("#KE:knowledge", "mem")),
              "Inventory exposed unexpected data")
        left = mounts.resolve("#KE:index")
        right = mounts.resolve("#KE:knowledge")
        left.set("cgpt:chats:12345", {"title": "source"})
        check(right.get_entry("cgpt:chats:12345") == (False, None),
              "Data leaked across mounts")
    finally:
        mounts.close()


def test_mount_config_rejection():
    fixtures = (
        (mount_fixture(required=("#KE:index",)), {}, (), "MOUNT_REQUIRED"),
        (mount_fixture(), {"#UNDECLARED": mem_binding()}, (), "MOUNT_CONFIG"),
        (mount_fixture(), {}, ("#KE:index",), "MOUNT_CONFIG"),
        (mount_fixture(), {"#KE:index": {"adapter": "missing", "config": {}}},
         (), "MOUNT_ADAPTER"),
        (mount_fixture(), {"#KE:index": {"adapter": "mem", "config": None}},
         (), "MOUNT_CONFIG"),
    )
    for mounts, bindings, custom, code in fixtures:
        try:
            check(expect_error(lambda: mounts.configure(bindings, custom), Error)
                  .record["code"] == code, "Wrong mount configuration error")
            check(expect_error(mounts.names, Error).record["code"]
                  == "MOUNT_LIFECYCLE", "Failed mount registry active")
        finally:
            mounts.close()


def test_mount_cleanup_on_failure():
    errors = ErrorSystem()
    adapters = AdapterRegistry(errors)
    opened = []

    def tracked():
        instance = MemAdapter()
        opened.append(instance)
        return instance

    def broken():
        raise ValueError("private connection detail")

    adapters.register("tracked", tracked)
    adapters.register("broken", broken)
    adapters.seal()
    mounts = MountRegistry(errors, adapters, ("#A", "#B"))
    try:
        check(expect_error(lambda: mounts.configure({
            "#A": {"adapter": "tracked", "config": {}},
            "#B": {"adapter": "broken", "config": {}},
        }), Error).record["code"] == "ADAPTER_CREATE",
              "Factory failure not propagated")
        check(len(opened) == 1, "Unexpected number of opened mounts")
        expect_error(opened[0].list_symbols, RuntimeError)
    finally:
        mounts.close()


def test_mount_shared_instance_rejected():
    errors = ErrorSystem()
    adapters = AdapterRegistry(errors)
    shared = MemAdapter()
    adapters.register("shared", lambda: shared)
    adapters.seal()
    mounts = MountRegistry(errors, adapters, ("#A", "#B"))
    try:
        check(expect_error(lambda: mounts.configure({
            "#A": {"adapter": "shared", "config": {}},
            "#B": {"adapter": "shared", "config": {}},
        }), Error).record["code"] == "MOUNT_SHARED",
              "Shared mount instance accepted")
        expect_error(shared.list_symbols, RuntimeError)
    finally:
        mounts.close()


def test_mount_lifecycle():
    mounts = mount_fixture()
    check(expect_error(mounts.names, Error).record["code"]
          == "MOUNT_LIFECYCLE", "Unconfigured mount registry active")
    mounts.configure({"#KE:index": mem_binding()})
    instance = mounts.resolve("#KE:index")
    try:
        check(expect_error(lambda: mounts.configure({}), Error).record["code"]
              == "MOUNT_LIFECYCLE", "Live mount reconfiguration accepted")
        check(mounts.resolve("#KE:index") is instance,
              "Rejected configuration changed active mount")
    finally:
        mounts.close()
    mounts.close()
    expect_error(instance.list_symbols, RuntimeError)
    check(expect_error(lambda: mounts.resolve_address("#KE:index"), Error)
          .record["code"] == "MOUNT_LIFECYCLE", "Closed registry resolved mount")


ADAPTER_CASES += (
    ("MOUNT.resolution", test_mount_resolution),
    ("MOUNT.no_fallback", test_mount_no_fallback),
    ("MOUNT.isolation_inventory", test_mount_isolation_inventory),
    ("MOUNT.config_rejection", test_mount_config_rejection),
    ("MOUNT.cleanup_on_failure", test_mount_cleanup_on_failure),
    ("MOUNT.shared_instance_rejected", test_mount_shared_instance_rejected),
    ("MOUNT.lifecycle", test_mount_lifecycle),
)
