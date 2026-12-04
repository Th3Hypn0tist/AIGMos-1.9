# deps: ["MEM"]
# libs: ["ERROR", "ADAPTER_REGISTRY"]
# target: CP
"""Native adapter and MEM tests; isolated fixtures, no persistent data."""

from system.lib.adapter_registry import AdapterRegistry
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
