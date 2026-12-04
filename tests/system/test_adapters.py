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


def interface_fixture():
    registry = AdapterRegistry(ErrorSystem())
    registry.register_interface("semantic", ("entity_get",))
    return registry


class SemanticFixture:
    """Test double for a non-storage adapter, not a CW implementation."""

    def __init__(self, value=None):
        self.value = value
        self.closed = False

    def list_entries(self, address):
        return [address]

    def entity_get(self, address):
        return self.value, address

    def close(self):
        self.closed = True


def test_interface_composition():
    registry = interface_fixture()
    registry.register("semantic", SemanticFixture,
                      interfaces=("semantic", "navigation"))
    registry.register("mem", create_adapter)
    registry.seal()
    check(registry.interface_names() == ("navigation", "semantic", "storage"),
          "Interface inventory incorrect")
    check(registry.interfaces("semantic") == ("navigation", "semantic"),
          "Profile combination incorrect")
    check(registry.interfaces("mem") == ("storage",),
          "Legacy default profile changed")
    instance = registry.create_adapter("semantic", value=42)
    try:
        check(instance.entity_get("cgpt:chats:12345") ==
              (42, "cgpt:chats:12345"), "Factory configuration changed")
        check(instance.list_entries("cgpt:chats") == ["cgpt:chats"],
              "Navigation interface unavailable")
        check(not hasattr(instance, "set"), "Unexpected storage interface")
    finally:
        instance.close()


def test_interface_declaration_rejection():
    registry = interface_fixture()
    for name, methods in (
        ("", ("read",)), ("UPPER", ("read",)), ("bad", ()),
        ("bad", "read"), ("bad", ("_private",)), ("bad", (None,)),
        ("bad", ("read", "read")),
    ):
        check(expect_error(lambda: registry.register_interface(name, methods),
                           Error).record["code"] == "ADAPTER_REGISTRATION",
              "Invalid interface declaration accepted")
    check(expect_error(lambda: registry.register_interface("storage", ("read",)),
                       Error).record["code"] == "ADAPTER_DUPLICATE",
          "Default storage profile overwritten")
    check(registry.interface_names() == ("navigation", "semantic", "storage"),
          "Rejected declaration changed inventory")


def test_interface_selection_rejection():
    registry = interface_fixture()
    for profiles in ((), "semantic", ("semantic", "semantic"), (None,)):
        check(expect_error(lambda: registry.register(
              "candidate", SemanticFixture, interfaces=profiles), Error)
              .record["code"] == "ADAPTER_REGISTRATION",
              "Invalid profile selection accepted")
    check(expect_error(lambda: registry.register(
          "candidate", SemanticFixture, interfaces=("missing",)), Error)
          .record["code"] == "ADAPTER_INTERFACE", "Unknown profile accepted")
    check(registry.names() == (), "Rejected selection registered factory")
    check(expect_error(lambda: registry.interfaces("missing"), Error)
          .record["code"] == "ADAPTER_UNKNOWN", "Unknown factory resolved")


def test_interface_seal_and_snapshot():
    registry = AdapterRegistry(ErrorSystem())
    methods = ["entity_get"]
    profiles = ["semantic"]
    registry.register_interface("semantic", methods)
    registry.register("semantic", SemanticFixture, interfaces=profiles)
    methods.append("nonexistent")
    profiles.append("storage")
    registry.seal()
    check(expect_error(lambda: registry.register_interface("later", ("read",)),
                       Error).record["code"] == "ADAPTER_SEALED",
          "Sealed interface inventory changed")
    check(registry.interfaces("semantic") == ("semantic",),
          "Caller mutated registered profile selection")
    instance = registry.create_adapter("semantic")
    instance.close()


def test_interface_no_capability_inference():
    registry = interface_fixture()
    registry.register("navigation_only", SemanticFixture,
                      interfaces=("navigation",))
    registry.seal()
    instance = registry.create_adapter("navigation_only")
    try:
        check(callable(instance.entity_get), "Fixture lacks extra method")
        check(registry.interfaces("navigation_only") == ("navigation",),
              "Undeclared profile inferred from methods")
    finally:
        instance.close()


def test_interface_instance_rejection():
    registry = interface_fixture()
    missing = SemanticFixture()
    missing.entity_get = None
    noncallable = SemanticFixture()
    noncallable.list_entries = 7

    class NoClose:
        def entity_get(self, address):
            return address

    registry.register("missing", lambda: missing,
                      interfaces=("semantic", "navigation"))
    registry.register("noncallable", lambda: noncallable,
                      interfaces=("navigation",))
    registry.register("no_close", NoClose, interfaces=("semantic",))
    registry.seal()
    for name in ("missing", "noncallable", "no_close"):
        check(expect_error(lambda: registry.create_adapter(name), Error)
              .record["code"] == "ADAPTER_INTERFACE",
              "Invalid instance accepted")
    check(missing.closed and noncallable.closed,
          "Rejected instance not closed")


def test_interface_lookup_failure():
    registry = interface_fixture()

    class BrokenLookup:
        def __init__(self):
            self.closed = False

        @property
        def entity_get(self):
            raise RuntimeError("private-interface-marker")

        def close(self):
            self.closed = True

    broken = BrokenLookup()
    registry.register("broken_lookup", lambda: broken,
                      interfaces=("semantic",))
    registry.seal()
    error = expect_error(lambda: registry.create_adapter("broken_lookup"), Error)
    check(error.record["code"] == "ADAPTER_INTERFACE",
          "Interface lookup failure not normalized")
    check("private-interface-marker" not in str(error.record),
          "Interface failure leaked details")
    check(broken.closed, "Failed interface lookup not cleaned up")


ADAPTER_CASES += (
    ("ADAPTER.interface_composition", test_interface_composition),
    ("ADAPTER.interface_declaration_rejection", test_interface_declaration_rejection),
    ("ADAPTER.interface_selection_rejection", test_interface_selection_rejection),
    ("ADAPTER.interface_seal_and_snapshot", test_interface_seal_and_snapshot),
    ("ADAPTER.interface_no_capability_inference", test_interface_no_capability_inference),
    ("ADAPTER.interface_instance_rejection", test_interface_instance_rejection),
    ("ADAPTER.interface_lookup_failure", test_interface_lookup_failure),
)


def typed_mount_fixture():
    errors = ErrorSystem()
    adapters = AdapterRegistry(errors)
    adapters.register_interface("semantic", ("entity_get",))
    adapters.register("semantic", SemanticFixture,
                      interfaces=("navigation", "semantic"))
    adapters.register("navigation_only", SemanticFixture,
                      interfaces=("navigation",))
    adapters.register("mem", create_adapter)
    adapters.seal()
    mounts = MountRegistry(errors, adapters, (
        "#KE:index", "#KE:knowledge", "#KE:index:private",
        "#KE:index:unbound", "#MEM"))
    mounts.configure({
        "#KE:index": {"adapter": "semantic", "config": {"value": "index"}},
        "#KE:knowledge": {"adapter": "semantic", "config": {"value": "knowledge"}},
        "#KE:index:private": {"adapter": "navigation_only", "config": {}},
        "#MEM": mem_binding(),
    })
    return mounts


def test_mount_type_metadata():
    mounts = typed_mount_fixture()
    try:
        check(mounts.adapter_type("#KE:index") == "semantic",
              "Wrong factory identity")
        check(mounts.interfaces("#KE:index") == ("navigation", "semantic"),
              "Wrong declared interface metadata")
        check(mounts.interfaces("#KE:index:private") == ("navigation",),
              "Extra methods inferred as declared profiles")
        check(mounts.interfaces("#MEM") == ("storage",),
              "Legacy storage profile changed")
        for identity in ("#KE:index:cgpt", "#KE:index:unbound", "#MISSING"):
            for lookup in (mounts.adapter_type, mounts.interfaces):
                check(expect_error(lambda: lookup(identity), Error)
                      .record["code"] == "MOUNT_UNKNOWN",
                      "Metadata lookup resolved a non-bound identity")
    finally:
        mounts.close()


def test_mount_typed_success():
    mounts = typed_mount_fixture()
    try:
        address = "#KE:index:cgpt:chats:12345"
        result = mounts.resolve_typed(address, "semantic", "semantic")
        check(result == mounts.resolve_address(address),
              "Typed resolution changed the address split")
        identity, instance, suffix = result
        check(identity == "#KE:index" and suffix == "cgpt:chats:12345",
              "Incorrect typed route")
        check(instance.entity_get(suffix) == ("index", suffix),
              "Wrong instance or resource address")
        other = mounts.resolve_typed("#KE:knowledge:topics:19192", "semantic")
        check(other[1] is not instance and other[1].entity_get(other[2])
              == ("knowledge", "topics:19192"), "Typed mounts crossed")
        check(mounts.resolve_typed("#MEM", "storage") ==
              ("#MEM", mounts.resolve("#MEM"), ""), "Storage route failed")
        check(mounts.resolve_typed("#KE:index:private", "navigation")[0]
              == "#KE:index:private", "Shared navigation profile failed")
    finally:
        mounts.close()


def test_mount_typed_no_fallback():
    mounts = typed_mount_fixture()
    try:
        cases = (
            ("#KE:index:private:item", "semantic", None, "MOUNT_INTERFACE"),
            ("#KE:index:private:item", "navigation", "semantic", "MOUNT_TYPE"),
            ("#KE:index:unbound:item", "semantic", None, "MOUNT_UNKNOWN"),
            ("#MEM:item", "semantic", None, "MOUNT_INTERFACE"),
            ("#KE:index:item", "navigation", "mem", "MOUNT_TYPE"),
            ("#MISSING:item", "semantic", None, "MOUNT_UNKNOWN"),
        )
        for address, profile, factory, code in cases:
            check(expect_error(lambda: mounts.resolve_typed(
                  address, profile, factory), Error).record["code"] == code,
                  "Typed mismatch resolved or fell back")
    finally:
        mounts.close()


def test_mount_typed_requirements():
    mounts = typed_mount_fixture()
    try:
        for profile, factory in ((None, None), ("", None), ([], None),
                                 ("semantic", ""), ("semantic", 7)):
            check(expect_error(lambda: mounts.resolve_typed(
                  "#KE:index", profile, factory), Error).record["code"]
                  == "MOUNT_REQUIREMENT", "Malformed requirement accepted")
        check(expect_error(lambda: mounts.resolve_typed(
              "#KE:index", "unregistered"), Error).record["code"]
              == "MOUNT_INTERFACE", "Unknown profile accepted")
    finally:
        mounts.close()
    for lookup in (mounts.adapter_type, mounts.interfaces):
        check(expect_error(lambda: lookup("#KE:index"), Error).record["code"]
              == "MOUNT_LIFECYCLE", "Closed registry exposed metadata")
    check(expect_error(lambda: mounts.resolve_typed("#KE:index", "semantic"),
                       Error).record["code"] == "MOUNT_LIFECYCLE",
          "Closed registry resolved typed route")


def test_mount_address_preservation():
    mounts = typed_mount_fixture()
    try:
        for suffix in ("", "cgpt", "cgpt:chats", "cgpt:archive:chats:000123",
                       "CGPT:Chats:AbC", "asiakkaat:Suomi:aiheet:ääkköset",
                       "opaque::segment", "opaque:segment:"):
            address = "#KE:index" + (":" + suffix if suffix else "")
            identity, instance, remainder = mounts.resolve_address(address)
            check(identity == "#KE:index" and remainder == suffix,
                  "Logical suffix normalized or truncated")
            check(identity + (":" + remainder if remainder else "") == address,
                  "Address split is not reversible")
            check(mounts.resolve_typed(address, "semantic")
                  == (identity, instance, remainder), "Typed split changed")
    finally:
        mounts.close()


def test_mount_empty_suffix_rejection():
    mounts = typed_mount_fixture()
    try:
        for address in ("#KE:index:", "#KE:index:private:", "#MEM:"):
            check(expect_error(lambda: mounts.resolve_address(address), Error)
                  .record["code"] == "MOUNT_ADDRESS",
                  "Empty suffix accepted as mount root")
        check(expect_error(lambda: mounts.resolve_typed(
              "#KE:index:", "semantic"), Error).record["code"]
              == "MOUNT_ADDRESS", "Typed resolution accepted empty suffix")
        check(mounts.resolve_address("#KE:index")[2] == "",
              "Exact mount root rejected")
    finally:
        mounts.close()


ADAPTER_CASES += (
    ("MOUNT.type_metadata", test_mount_type_metadata),
    ("MOUNT.typed_success", test_mount_typed_success),
    ("MOUNT.typed_no_fallback", test_mount_typed_no_fallback),
    ("MOUNT.typed_requirements", test_mount_typed_requirements),
    ("MOUNT.address_preservation", test_mount_address_preservation),
    ("MOUNT.empty_suffix_rejection", test_mount_empty_suffix_rejection),
)


def test_navigation_mem():
    adapter = MemAdapter()
    try:
        for key in ("cgpt:chats:0001", "cgpt:chats:0002",
                    "cgpt:messages:1", "cgpt2:chats:1", "root",
                    "opaque::key", "not addressable"):
            adapter.set(key, 1)
        check(adapter.list_entries("") == ["cgpt", "cgpt2", "root"],
              "Wrong root children")
        check(adapter.list_entries("cgpt") == ["chats", "messages"],
              "Wrong scope children")
        check(adapter.list_entries("cgpt:chats") == ["0001", "0002"],
              "Entity identities changed")
        check(adapter.list_entries("cgpt:chats:0001") == [],
              "Leaf has unexpected children")
        check(adapter.list_entries("unknown") == [], "Unknown scope listed")
        check(adapter.get_entry("opaque::key") == (True, 1),
              "Navigation changed storage semantics")
        for bad in (None, "cgpt:", ":cgpt", "cgpt::chats", "x y", "x\x00"):
            expect_error(lambda: adapter.list_entries(bad), ValueError)
    finally:
        adapter.close()
    expect_error(lambda: adapter.list_entries(""), RuntimeError)


def test_navigation_mount():
    errors = ErrorSystem()
    registry = AdapterRegistry(errors)
    registry.register("mem", create_adapter, interfaces=("storage", "navigation"))
    registry.seal()
    mounts = MountRegistry(errors, registry, ("#A", "#B"))
    mounts.configure({"#A": mem_binding(), "#B": mem_binding()})
    try:
        mounts.resolve("#A").set("cgpt:chats:0001", 1)
        identity, adapter, relative = mounts.resolve_typed(
            "#A:cgpt:chats", "navigation")
        check(identity == "#A" and adapter.list_entries(relative) == ["0001"],
              "Navigation routing failed")
        check(mounts.resolve("#B").list_entries("") == [],
              "Navigation crossed mounts")
    finally:
        mounts.close()


ADAPTER_CASES += (
    ("NAVIGATION.mount", test_navigation_mount),
)
MEM_CASES += (
    ("MEM.navigation", test_navigation_mem),
)
