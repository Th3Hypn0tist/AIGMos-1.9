# deps: ["HC.STATE", "HC.INPUT", "HC.TER", "HC.CS", "HC.EXPOSE", "MEM", "SQLITE"]
# libs: ["ERROR", "LOGGING", "ADAPTER_REGISTRY", "MOUNT_REGISTRY"]
# target: CP
"""Native cooperative HardCore integration cases; isolated local fixtures."""

import os
import tempfile
from system.hc.state.engine import State
from system.hc.input.engine import Input
from system.hc.ter.engine import TER
from system.hc.expose.engine import Expose
from system.scheduler import Scheduler
from system.hc.cs.command_registry import CommandRegistry
from system.hc.cs.dispatcher import Dispatcher
from system.hc.cs.outcome import PendingOutcome, success
from system.hc.cs.parser import parse_line
from system.lib.adapter_registry import AdapterRegistry
from system.lib.mount_registry import MountRegistry
from system.lib.contracts.errors import Error, ErrorSystem
from system.lib.contracts.logging import LogSystem
from system.library.adapters.mem import create_adapter as mem_factory
from system.library.adapters.sqlite import create_adapter as sqlite_factory, sqlite_binding_keys


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def rejects(operation, code):
    try:
        operation()
    except Error as error:
        check(error.record["code"] == code, "Unexpected error code")
        return
    raise AssertionError("Expected failure")


def fixture(path=None, structured=True):
    errors = ErrorSystem()
    adapters = AdapterRegistry(errors)
    adapters.register("mem", mem_factory, interfaces=("storage", "navigation"))
    adapters.register("sqlite", sqlite_factory, interfaces=("storage", "navigation"),
                      binding_keys=sqlite_binding_keys)
    adapters.seal()
    mounts = MountRegistry(errors, adapters,
                           ("$MEM", "#KE:index", "#I", "#I:other", "#UNBOUND"))
    mounts.configure({
        "$MEM": {"adapter": "sqlite" if path else "mem",
                 "config": {"path": path} if path else {}},
        "#KE:index": {"adapter": "mem", "config": {}},
        "#I": {"adapter": "mem", "config": {}},
        "#I:other": {"adapter": "mem", "config": {}},
    })
    return errors, mounts, State(errors, mounts, "$MEM", structured)


def test_state_routes():
    _, mounts, state = fixture()
    try:
        check(state.get_entry("$SYSTEM.boot:ready") == (False, None), "Missing")
        state.set("$SYSTEM.boot:ready", None)
        check(state.get_entry("$SYSTEM.boot:ready") == (True, None), "Null lost")
        state.set("#KE:index:cgpt:chats:0001", {"x": 1})
        check(state.list_entries("#KE:index:cgpt:chats") == ["0001"], "Listing")
        check(mounts.resolve("$MEM").get_entry("cgpt:chats:0001") == (False, None),
              "Cross-store write")
        rejects(lambda: state.set("#UNBOUND:x", 1), "MOUNT_UNKNOWN")
        rejects(lambda: state.set("#UNKNOWN:x", 1), "MOUNT_UNKNOWN")
        rejects(lambda: state.set("#KE:index", 1), "STATE_ADDRESS")
        state.delete("$SYSTEM.boot:ready")
        check(state.get_entry("$SYSTEM.boot:ready") == (False, None), "Delete")
    finally:
        mounts.close()


def test_state_basic_symbol_aliases():
    with tempfile.TemporaryDirectory() as root:
        for path in (None, os.path.join(root, "basic.db")):
            _, mounts, state = fixture(path)
            try:
                state.set("&routine", ["record original"])
                state.set("$scalar", 42)
                state.set("$MEM:plain", "relative")
                check(state.resource_identity("&routine", "storage") == ("$MEM", "&routine"),
                      "Basic routine identity changed")
                alias = "$MEM:&routine"
                for operation in (lambda: state.get_entry(alias),
                                  lambda: state.set(alias, {"bypass": True}),
                                  lambda: state.delete(alias),
                                  lambda: state.list_entries(alias),
                                  lambda: state.resource_identity(alias, "storage"),
                                  lambda: state.resource_identity(alias, "navigation")):
                    rejects(operation, "STATE_ADDRESS")
                rejects(lambda: state.set("&routine", 1), "STATE_LIST")
                rejects(lambda: state.get_entry("$MEM:$scalar"), "STATE_ADDRESS")
                check(state.get_entry("&routine") == (True, ["record original"]),
                      "Alternate address changed routine")
                check(state.get_entry("$scalar") == (True, 42), "Scalar lost")
                check(state.get_entry("$MEM:plain") == (True, "relative"),
                      "Explicit ordinary mount entry lost")
                check(state.list_entries("$MEM") == ["plain"], "Physical keys exposed")
                check(state.list_entries("&") == ["routine"], "Routine root hidden")
                check(state.list_entries("$") == ["MEM", "scalar"], "Scalar root hidden")
                check(state.list_references("$MEM") == ["$MEM:plain"],
                      "Alternate reference exposed")
                check(state.list_references("&") == ["&routine"], "Routine reference lost")
                check(state.list_references("$") == ["$MEM:plain", "$scalar"],
                      "Scalar reference lost or duplicated")
            finally:
                mounts.close()


def test_state_sqlite():
    with tempfile.TemporaryDirectory() as root:
        path = os.path.join(root, "basic.db")
        _, mounts, state = fixture(path)
        try:
            state.set("$SYSTEM.boot:ready", False)
        finally:
            mounts.close()
        _, mounts, state = fixture(path)
        try:
            check(state.get_entry("$SYSTEM.boot:ready") == (True, False),
                  "Basic SQLite persistence failed")
        finally:
            mounts.close()


def test_state_minimal():
    _, mounts, state = fixture(structured=False)
    try:
        state.set("$I:sensor:data", 3)
        check(state.get_entry("$I:sensor:data") == (True, 3), "Minimal STATE")
        rejects(lambda: state.get_entry("#KE:index:x"), "STATE_STRUCTURE")
        rejects(lambda: state.input_writer("#I"), "STATE_STRUCTURE")
    finally:
        mounts.close()


def test_input_gateway():
    errors, mounts, state = fixture()
    try:
        inputs = Input(errors, state.input_writer("#I"))
        inputs.register("sensor", lambda: ("data", 42))
        inputs.register("other")
        inputs.seal()
        check(inputs.step(), "Input sample not written")
        check(state.get_entry("#I:sensor:data") == (True, 42), "Input value")
        rejects(lambda: inputs.push("other", "data", 1), "STATE_INPUT")
        rejects(lambda: inputs.push("sensor", "#KE:index:x", 1), "STATE_INPUT")
        rejects(lambda: inputs.push("unknown", "data", 1), "INPUT_SOURCE")
        rejects(lambda: inputs.register("late"), "INPUT_SEALED")
    finally:
        mounts.close()


def ter_fixture():
    errors = ErrorSystem()
    observed = []
    flag = [False]
    registry = CommandRegistry()

    def record(args, ctx):
        observed.append(args)
        return success()

    def fail(args, ctx):
        errors.fail("FIXTURE_FAIL", "Fixture failure", "TEST")

    registry.register("record", record)
    registry.register("predicate", lambda args, ctx: success(flag[0]))
    registry.register("fail", fail)
    registry.seal()
    cs = Dispatcher(registry, errors, LogSystem())

    def validate(command, read_only):
        try:
            name, _ = parse_line(command)
        except ValueError:
            return False
        return registry.resolve(name) is not None and (
            not read_only or name == "predicate")

    ter = TER(errors, cs.execute, 2, 2, validate)
    ter.reload({"t": ("predicate", "e")}, {"e": "r"}, {"r": ["record a", "record b"]})
    return ter, flag, observed


def test_ter_chain():
    ter, flag, observed = ter_fixture()
    ter.start("r")
    ter.trigger_step()
    check(not ter.events, "False trigger fired")
    flag[0] = True
    ter.trigger_step()
    ter.trigger_step()
    check(len(ter.events) == 1, "Trigger did not fire once")
    ter.event_step()
    ter.runner_step()
    ter.runner_step()
    check(observed == ["a", "b"], "Routine order")


def test_ter_capacity():
    ter, _, observed = ter_fixture()
    ter.start("r")
    ter.emit("e")
    ter.emit("e")
    rejects(lambda: ter.emit("e"), "TER_EVENT_FULL")
    check(len(ter.events) == 2, "Event overflow dropped work")
    ter.event_step()
    ter.event_step()
    ter.emit("e")
    rejects(ter.event_step, "TER_RUNNER_FULL")
    check(len(ter.runners["r"]["queue"]) == 2, "Runner overflow dropped work")
    for _ in range(4):
        ter.runner_step()
    check(observed == ["a", "b", "a", "b"], "FIFO order")


def test_ter_reload():
    ter, flag, observed = ter_fixture()
    ter.start("r")
    ter.emit("e")
    flag[0] = True
    ter.reload({"t": ("predicate", "e")}, {"e": "r"}, {"r": ["record new"]})
    ter.trigger_step()
    check(len(ter.events) == 1, "Reload caused accidental trigger")
    rejects(lambda: ter.reload({}, {"bad": "missing"}, {}), "TER_REFERENCE")
    ter.emit("e")
    ter.event_step()
    ter.event_step()
    for _ in range(3):
        ter.runner_step()
    check(observed == ["a", "b", "new"], "Snapshot not preserved")


def test_ter_stop_failure():
    ter, _, observed = ter_fixture()
    rejects(lambda: ter.admit("r", ("record rejected",)), "TER_STOPPED")
    ter.start("r")
    ter.admit("r", ("record first", "record cancelled"))
    ter.admit("r", ("record retained",))
    ter.runner_step()
    ter.stop("r")
    ter.runner_step()
    ter.start("r")
    ter.runner_step()
    check(observed == ["first", "retained"], "Stop did not retain queue")
    ter.admit("r", ("fail", "record forbidden"))
    ter.admit("r", ("record later",))
    rejects(ter.runner_step, "FIXTURE_FAIL")
    ter.runner_step()
    check(observed == ["first", "retained", "later"], "Failure blocked queue")
    ter.admit("r", ("record flushed",))
    ter.stop("r", flush=True)
    ter.start("r")
    ter.runner_step()
    check(observed == ["first", "retained", "later"], "Flush failed")


def test_ter_round_robin():
    ter, _, observed = ter_fixture()
    ter.reload({}, {"a": "a", "b": "b"},
               {"a": ["record a1", "record a2"], "b": ["record b"]})
    ter.start("a")
    ter.start("b")
    ter.emit("a")
    ter.emit("b")
    ter.event_step()
    ter.event_step()
    for _ in range(6):
        ter.runner_step()
    check(observed == ["a1", "b", "a2"], "Runner fairness")


class Binding:
    def __init__(self, fail=False):
        self.open = False
        self.fail = fail

    def start(self):
        self.open = True
        if self.fail:
            raise ValueError("fixture")

    def endpoint(self):
        return "fixture:1234" if self.open else None

    def close(self):
        self.open = False


def test_expose_lifecycle():
    expose = Expose(ErrorSystem())
    binding = Binding()
    expose.register(">serial", binding)
    check(expose.inventory() == ((">serial", False, None),), "Inactive endpoint")
    expose.start()
    check(expose.inventory() == ((">serial", True, "fixture:1234"),),
          "Actual endpoint not listed")
    expose.close()
    check(not binding.open, "Binding leaked")
    check(expose.inventory() == ((">serial", False, None),), "Closed endpoint")


def test_expose_rollback():
    expose = Expose(ErrorSystem())
    first, second = Binding(), Binding(True)
    expose.register(">a", first)
    expose.register(">b", second)
    try:
        expose.start()
    except (ValueError, Error):
        pass
    else:
        raise AssertionError("Invalid binding accepted")
    check(not first.open and not second.open, "Partial startup leaked")


def test_expose_order():
    events = []
    class TracedBinding:
        def __init__(self, name):
            self.name = name
        def start(self):
            events.append(("start", self.name))
        def endpoint(self):
            return self.name
        def close(self):
            events.append(("close", self.name))
        def step(self):
            events.append(("step", self.name))
    expose = Expose(ErrorSystem())
    for name in (">a", ">b", ">c"):
        expose.register(name, TracedBinding(name))
    rejects(lambda: expose.configure_order([">a", ">a"]), "EXPOSE_CONFIG")
    rejects(lambda: expose.configure_order([">unknown"]), "EXPOSE_CONFIG")
    expose.configure_order([">c", ">a"])
    expose.start()
    for step in expose.poll_steps():
        step()
    check(expose.inventory() == ((">a", True, ">a"), (">b", False, None),
                                 (">c", True, ">c")), "Selection inventory")
    expose.close()
    check(events == [("start", ">c"), ("start", ">a"),
                     ("step", ">c"), ("step", ">a"),
                     ("close", ">a"), ("close", ">c")], "Configured order ignored")


def test_scheduler():
    errors = ErrorSystem()
    seen = []

    def fail():
        errors.fail("FIXTURE_FAIL", "Fixture failure", "TEST")

    scheduler = Scheduler((lambda: seen.append(1), fail, lambda: seen.append(2)))
    scheduler.step()
    check(isinstance(scheduler.step(), Error), "Failure swallowed")
    scheduler.step()
    scheduler.step()
    check(seen == [1, 2, 1], "Scheduler fairness")


def test_atomic_tree():
    errors = ErrorSystem()
    adapters = AdapterRegistry(errors)
    adapters.register_interface("atomic_tree", ("replace_tree",))
    adapters.register("mem", mem_factory,
                      interfaces=("storage", "navigation", "atomic_tree"))
    adapters.seal()
    mounts = MountRegistry(errors, adapters, ("$MEM", "#A", "#A:nested", "#B"))
    mounts.configure({name: {"adapter": "mem", "config": {}}
                      for name in ("$MEM", "#A", "#B")})
    state = State(errors, mounts, "$MEM", True)
    try:
        state.set("#A:scope:old", 1)
        state.set("#A:scope2:keep", 2)
        # A physical parent-store row behind an unbound mount is not visible.
        mounts.resolve("#A").set("nested:secret", 3)
        check(state.list_entries("#A") == ["scope", "scope2"],
              "Navigation exposed shadowed unbound mount")
        check("#A:nested:secret" not in state.list_references("#A"),
              "Wildcard exposed shadowed unbound mount")
        rejects(lambda: state.get_entry("#A:nested:secret"), "MOUNT_UNKNOWN")
        state.replace_tree("#A:scope", {"entry.json": "{}", "d:file.py": "pass"})
        check(state.list_entries("#A:scope") == ["d", "entry.json"], "Tree replacement")
        check(state.get_entry("#A:scope2:keep") == (True, 2), "Sibling deleted")
        rejects(lambda: state.replace_tree("#A", {"x": "y"}), "STATE_TREE")
        rejects(lambda: state.replace_tree("#A:scope", {"a": 1, "a:b": 2}), "STATE_TREE")
        rejects(lambda: state.replace_tree("#A:scope", {"bad": object()}), "STATE_ADAPTER")
        check(state.get_entry("#A:scope:entry.json") == (True, "{}"), "Failure changed tree")
        state.replace_tree("#B", {"root.json": "[]"})
        check(state.list_entries("#B") == ["root.json"], "Mount root replacement")
    finally:
        mounts.close()


def test_atomic_tree_shapes():
    with tempfile.TemporaryDirectory() as root:
        for name, factory, config in (
                ("mem", mem_factory, {}),
                ("sqlite", sqlite_factory, {"path": os.path.join(root, "tree.db")})):
            errors = ErrorSystem()
            adapters = AdapterRegistry(errors)
            adapters.register_interface("atomic_tree", ("replace_tree",))
            adapters.register("mem", mem_factory,
                              interfaces=("storage", "navigation", "atomic_tree"))
            if name == "sqlite":
                adapters.register(name, factory,
                                  interfaces=("storage", "navigation", "atomic_tree"),
                                  binding_keys=sqlite_binding_keys)
            adapters.seal()
            mounts = MountRegistry(errors, adapters, ("$MEM", "#A"))
            mounts.configure({"$MEM": {"adapter": "mem", "config": {}},
                              "#A": {"adapter": name, "config": config}})
            state = State(errors, mounts, "$MEM", True)
            try:
                state.set("#A:scope", False)
                state.set("#A:scope:old", 1)
                state.set("#A:scope2:keep", 2)
                seen = []

                def deny(action, address):
                    seen.append((action, address))
                    if address == "#A:scope:old":
                        errors.fail("TEST_DENIED", "Denied", "TEST")

                rejects(lambda: state.replace_tree("#A:scope", {"": None}, deny),
                        "TEST_DENIED")
                check(state.get_entry("#A:scope") == (True, False)
                      and state.get_entry("#A:scope:old") == (True, 1),
                      "Denied mutation changed tree")
                check(seen == [("delete", "#A:scope:old")], "Incorrect affected set")
                state.replace_tree("#A:scope", {"": None})
                check(state.get_entry("#A:scope") == (True, None)
                      and state.get_entry("#A:scope:old") == (False, None),
                      "Exact null replacement")
                for value in ({}, []):
                    state.replace_tree("#A:scope", {"": value})
                    check(state.get_entry("#A:scope") == (True, value),
                          "Empty exact value lost")
                state.replace_tree("#A:scope", {})
                check(state.get_entry("#A:scope") == (False, None)
                      and state.get_entry("#A:scope2:keep") == (True, 2),
                      "Clear crossed scope")
                rejects(lambda: state.replace_tree("#A", {"": None}), "STATE_TREE")
                state.replace_tree("#A", {})
                check(state.list_entries("#A") == [], "Mount clear")
            finally:
                mounts.close()


def test_state_symbol_structure():
    _, mounts, state = fixture()
    try:
        # Preserve current exact owner keys, including Unicode; lexical
        # reference recognition does not decide adapter storage semantics.
        for address in ("$SYSTEM.boot:ready", "#KE:index:chats:0001",
                        "#KE:index:aiheet:ääkköset", "#KE:index:uuid:abc-def"):
            state.set(address, False)
            check(state.get_entry(address) == (True, False), "Owner key changed")
        for address in ("$", "#", "$x:", "$x::y", "$x y", "$x\x00y",
                        "$x:$y", "#KE:index::x", "&", "&a::b", "?value", ">port"):
            rejects(lambda: state.set(address, 1), "STATE_ADDRESS")
        check(state.get_entry("#KE:index:chats:0001") == (True, False),
              "Rejected address changed valid data")
    finally:
        mounts.close()


def test_state_entity_namespaces():
    with tempfile.TemporaryDirectory() as root:
        errors = ErrorSystem()
        adapters = AdapterRegistry(errors)
        adapters.register_interface("atomic_tree", ("replace_tree",))
        adapters.register("mem", mem_factory,
                          interfaces=("storage", "navigation", "atomic_tree"))
        adapters.register("sqlite", sqlite_factory,
                          interfaces=("storage", "navigation", "atomic_tree"),
                          binding_keys=sqlite_binding_keys)
        adapters.seal()
        mounts = MountRegistry(errors, adapters,
                               ("$MEM", "#BOT", "#BOT:locked", "#MM", "#MM2"))
        mounts.configure({
            "$MEM": {"adapter": "mem", "config": {}},
            "#BOT": {"adapter": "mem", "config": {}},
            "#MM": {"adapter": "sqlite", "config": {"path": os.path.join(root, "mm.db")}},
        })
        state = State(errors, mounts, "$MEM", True)
        try:
            addresses = ("#BOT:jeeves", "#BOT:.jeeves", "#BOT.jeeves",
                         "#BOT.iam.jeeves:chat", "#MM.jeeves:operations",
                         "#MM.iam.jeeves:operations")
            for number, address in enumerate(addresses):
                state.set(address, number)
                mount, key = state.resource_identity(address, "storage")
                check(mounts.address_for_key(mount, key) == address, "Inverse changed address")
            for number, address in enumerate(addresses):
                check(state.get_entry(address) == (True, number), "Entity address collision")
            check(state.list_entries("#") == ["BOT", "BOT.iam.jeeves", "BOT.jeeves",
                                              "MM", "MM.iam.jeeves", "MM.jeeves"],
                  "Dotted namespace root projection")
            check(state.list_entries("#BOT") == [".jeeves", "jeeves"],
                  "Colon and dotted navigation conflated")
            check(state.list_entries("#BOT.iam.jeeves") == ["chat"], "Instance navigation")
            check(state.list_references("#MM.") == sorted(addresses[4:]),
                  "Instance wildcard projection")
            rejects(lambda: state.set("#BOT..jeeves", 1), "MOUNT_ADDRESS")
            rejects(lambda: state.set("#BOT:locked:x", 1), "MOUNT_UNKNOWN")
            rejects(lambda: state.set("#MM2.jeeves:x", 1), "MOUNT_UNKNOWN")
            rejects(lambda: state.replace_tree("#MM", {"x": 1}), "STATE_TREE")
            state.replace_tree("#MM.jeeves", {"operations": {"save": "ok"}})
            check(state.get_entry("#MM.iam.jeeves:operations") == (True, 5),
                  "Tree replacement crossed instance boundary")
        finally:
            mounts.close()


def test_sqlite_mount_aliases():
    with tempfile.TemporaryDirectory() as root:
        path = os.path.join(root, "shared.db")
        def attempt(first, second, should_fail):
            errors = ErrorSystem()
            adapters = AdapterRegistry(errors)
            adapters.register("sqlite", sqlite_factory, binding_keys=sqlite_binding_keys)
            adapters.seal()
            mounts = MountRegistry(errors, adapters, ("#A", "#B"))
            bindings = {name: {"adapter": "sqlite", "config": {"path": value}}
                        for name, value in (("#A", first), ("#B", second))}
            try:
                if should_fail:
                    rejects(lambda: mounts.configure(bindings), "MOUNT_SHARED")
                else:
                    mounts.configure(bindings)
                    mounts.resolve("#A").set("item", 1)
                    check(mounts.resolve("#B").get_entry("item") == (False, None),
                          "Independent physical stores collided")
            finally:
                mounts.close()

        attempt(path, os.path.join(root, ".", "shared.db"), True)
        check(not os.path.exists(path), "Alias admission opened a database")
        instance = sqlite_factory(path)
        instance.close()
        hard = os.path.join(root, "hard.db")
        os.link(path, hard)
        attempt(path, hard, True)
        symbolic = os.path.join(root, "link.db")
        os.symlink(path, symbolic)
        attempt(path, symbolic, True)
        attempt(path, os.path.join(root, "other.db"), False)


def test_state_typed_navigation():
    _, mounts, state = fixture()
    try:
        state.set("#KE:index:null", None)
        state.set("#KE:index:empty", {})
        state.set("#KE:index:mixed", [])
        state.set("#KE:index:mixed:child", 1)
        state.set("#KE:index:branch:leaf", False)
        check(state.list_nodes("#KE:index") == [
            {"name": "branch", "leaf": False, "branch": True},
            {"name": "empty", "leaf": True, "branch": False},
            {"name": "mixed", "leaf": True, "branch": True},
            {"name": "null", "leaf": True, "branch": False},
        ], "Structured navigation inferred shape from stored values")
        check(state.list_entries("#KE") == ["index"], "Virtual parent missing")
        check(state.list_nodes("#KE") == [
            {"name": "index", "leaf": False, "branch": True}
        ], "Virtual parent type")
        rejects(lambda: state.get_entry("#KE"), "MOUNT_UNKNOWN")
        rejects(lambda: state.list_nodes("#UNBOUND"), "MOUNT_UNKNOWN")
    finally:
        mounts.close()


STATE_CASES = (
    ("HC.STATE.routes", test_state_routes),
    ("HC.STATE.basic_symbol_aliases", test_state_basic_symbol_aliases),
    ("HC.STATE.entity_namespaces", test_state_entity_namespaces),
    ("HC.STATE.symbol_structure", test_state_symbol_structure),
    ("HC.STATE.typed_navigation", test_state_typed_navigation),
    ("HC.STATE.atomic_tree", test_atomic_tree),
    ("HC.STATE.atomic_tree_shapes", test_atomic_tree_shapes),
    ("HC.STATE.sqlite", test_state_sqlite),
    ("HC.STATE.sqlite_mount_aliases", test_sqlite_mount_aliases),
    ("HC.STATE.minimal", test_state_minimal),
)

INPUT_CASES = (
    ("HC.INPUT.gateway", test_input_gateway),
)

def test_ter_symbol_names():
    ter, flag, observed = ter_fixture()
    ter.reload({"zone:alarm.fire": ("predicate", "zone:dispatch")},
               {"zone:dispatch": "zone:runner.1"},
               {"zone:runner.1": ["record valid"]})
    ter.start("zone:runner.1")
    previous = ter.definitions
    for root, names in (
        ("!", ("", "!a", "a::b", "a:", ".a", "a.", "zone:state", "pulse", "a b")),
        ("@", ("@a", "a::b", ".a", "a.", "a/b")),
        ("%", ("%a", "a::b", "a b", "a/b")),
    ):
        for name in names:
            candidate = ({name: ("predicate", "e")}, {"e": "r"}, {"r": ["record x"]}) if root == "!" else (
                {}, {name: "r"}, {"r": ["record x"]}) if root == "@" else (
                {}, {}, {name: ["record x"]})
            rejects(lambda: ter.reload(*candidate), "TER_DEFINITION")
            check(ter.definitions is previous, "Rejected reload replaced definitions")
    flag[0] = True
    ter.trigger_step()
    ter.event_step()
    # Reload keeps the stopped fixture runner as well as the new runner.
    # Exercise a complete round-robin cycle, not an assumed first slot.
    check(len(ter.runners["zone:runner.1"]["queue"]) == 1,
          "Valid event was not admitted after rejection")
    for _ in range(len(ter.runners)):
        ter.runner_step()
    check(observed == ["valid"], "Valid definition lost after rejection")


def test_ter_routine_snapshot():
    ter, _, observed = ter_fixture()
    ter.start("r")
    source = ["record first", "record second"]
    ter.admit("r", source)
    source[0] = "record changed"
    runner = ter.runners["r"]
    for bad, code in (("record string", "TER_ROUTINE"),
                      ([], "TER_ROUTINE"),
                      ({"x": "record x"}, "TER_ROUTINE"),
                      ({"1": "record x", "2": "record y"}, "TER_ROUTINE"),
                      ({"1": "record x", "01": "record y"}, "TER_ROUTINE"),
                      (["unknown"], "TER_COMMAND"),
                      ([None], "TER_COMMAND")):
        rejects(lambda: ter.admit("r", bad), code)
        check(len(runner["queue"]) == 1, "Invalid routine entered queue")
    ter.admit("r", ["record one", "record two", "record ten"])
    for _ in range(5):
        ter.runner_step()
    check(observed == ["first", "second", "one", "two", "ten"],
          "Array order or admission snapshot changed")
    previous = ter.definitions
    rejects(lambda: ter.reload({}, {"e": "r"}, {"r": {"0": "record invalid"}}),
            "TER_ROUTINE")
    check(ter.definitions is previous, "Rejected map replaced active definitions")
    ter.reload({}, {"e": "r"}, {"r": ["record new2", "record new10"]})
    ter.emit("e")
    ter.reload({}, {"e": "r"}, {"r": ["record replacement"]})
    ter.event_step()
    for _ in range(2):
        ter.runner_step()
    check(observed[-2:] == ["new2", "new10"], "Enqueued event lost its snapshot")


def deferred_ter_fixture():
    errors = ErrorSystem()
    observed = []
    held = []
    authority = [True]

    def execute(command):
        if command == "hold":
            slot = {"terminal": None, "allow_cancel": True, "cancel_calls": 0}
            held.append(slot)

            def cancel():
                slot["cancel_calls"] += 1
                return slot["allow_cancel"]

            return PendingOutcome({"status": "pending"}, lambda: slot["terminal"], cancel)
        if command == "run &child":
            return ter.run_once("&child", lambda ref: (True, ["hold", "child tail"]))
        observed.append(command)
        return success()

    class Context:
        def current(self):
            return "actor"

        def trigger(self, name):
            return "actor"

        def authorize(self, actor, kind, name):
            return authority[0]

        def execute(self, actor, command):
            return execute(command)

        def authorize_read(self, actor, root, name):
            return authority[0]

    ter = TER(errors, execute, 4, 4, lambda command, read_only: True,
              execution_context=Context(), validate_reserved_command=lambda line: True)
    ter.reload({}, {"e": "r"}, {"r": ["hold", "runner tail"]})
    return ter, observed, held, authority


def test_ter_stop_drain():
    ter, observed, held, _ = deferred_ter_fixture()
    ter.start("r")
    ter.emit("e")
    ter.event_step()
    ter.admit("r", ["retained"])
    ter.runner_step()
    runner = ter.runners["r"]
    pending = runner["pending"]
    job = runner["job"]
    ter.stop("r")
    check(not runner["started"] and runner["job"] is job
          and runner["pending"] is pending, "Stop discarded live receipt")
    ter.stop("r")
    check(held[0]["cancel_calls"] == 1, "Repeated stop reissued cancellation")
    ter.runner_step()
    ter.start("r")
    ter.runner_step()
    check(not observed and runner["job"] is job, "Restart overtook drain")
    held[0]["terminal"] = success()
    ter.runner_step()
    check(not observed and runner["job"] is None, "Drain executed a routine tail")
    ter.runner_step()
    check(observed == ["retained"], "Stop lost retained queue")

    ter.admit("r", ["hold", "forbidden tail"])
    ter.admit("r", ["flushed"])
    ter.runner_step()
    held[1]["allow_cancel"] = False
    rejects(lambda: ter.stop("r", flush=True), "TER_INFLIGHT")
    check(runner["started"] and runner["pending"] is not None
          and len(runner["queue"]) == 1, "Refused stop mutated runner")
    held[1]["allow_cancel"] = True
    ter.stop("r", flush=True)
    check(not runner["queue"] and runner["pending"] is not None,
          "Flush discarded active receipt or retained queued work")
    held[1]["terminal"] = success()
    ter.runner_step()
    check(runner["job"] is None and not runner["started"], "Stopped runner did not drain")
    ter.start("r")
    ter.runner_step()
    check(observed == ["retained"], "Flushed or cancelled work executed")


def test_ter_revoked_drain():
    ter, observed, held, authority = deferred_ter_fixture()
    ter.start("r")
    ter.emit("e")
    ter.event_step()
    ter.admit("r", ["later"])
    ter.runner_step()
    held[0]["allow_cancel"] = False
    authority[0] = False
    rejects(ter.runner_step, "TER_INFLIGHT")
    check(ter.runners["r"]["pending"] is not None, "Refused fence lost receipt")
    authority[0] = True
    ter.runner_step()
    check(held[0]["cancel_calls"] == 1 and not observed, "Failed work retried")
    held[0]["terminal"] = success()
    ter.runner_step()
    ter.runner_step()
    check(observed == ["later"], "Failed routine resumed after authority restoration")


def test_ter_nested_once_drain():
    ter, observed, held, _ = deferred_ter_fixture()
    parent = ter.run_once("&parent", lambda ref: (True, ["run &child", "parent tail"]))
    check(isinstance(parent, PendingOutcome), "Outer routine did not defer")
    check(parent.cancel() is True and parent.cancel() is True,
          "Nested cancellation did not fence")
    check(held[0]["cancel_calls"] == 1 and parent.poll() is None,
          "Nested cancel was treated as terminal")
    check(sum("once" in row for row in ter.runners.values()) == 2,
          "Nested drain lost scheduler slots")
    for _ in range(6):
        ter.runner_step()
    check(parent.poll() is None and not observed,
          "Nested drain executed an uncommitted continuation")
    held[0]["terminal"] = success()
    for _ in range(12):
        ter.runner_step()
    result = parent.poll()
    check(result is not None and result.is_failure()
          and result.error.record["code"] == "TER_CANCELLED", "Missing terminal cancellation")
    check(parent.cancel() is False and not observed, "Cancelled routine resumed")
    check(not any("once" in row for row in ter.runners.values()), "Nested receipt leaked")


def test_ter_resource_reservation():
    ter, observed, held, authority = deferred_ter_fixture()
    ter.reload({}, {"e": "r", "other": "r"}, {"r": ["hold", "runner tail"]})
    ter.start("r")
    target = ("#BOT", ".tenant.bot:data")
    input_slot = ("#REST", "first")
    other_input = ("#REST", "second")
    other_target = ("#BOT", ".tenant.other:data")
    writes = []

    def publish():
        writes.append("write")
        return success()

    # Two distinct operations cannot race on either the target or input.
    check(ter.emit_reserved("e", (target, input_slot), publish), "First admission failed")
    check(ter.emit_reserved("other", (target, other_input), publish) is False,
          "Shared target was not reserved")
    check(ter.emit_reserved("other", (other_target, input_slot), publish) is False,
          "Shared input was not reserved")
    authority[0] = False
    rejects(lambda: ter.emit_reserved("other", (target, other_input), publish), "TER_AUTHORITY")
    authority[0] = True
    check(writes == ["write"] and len(ter.events) == 1, "Rejected admission wrote input")
    check(ter.emit_reserved("other", (other_target, other_input), publish),
          "Distinct resource admission blocked")
    ter.event_step()
    ter.event_step()
    ter.runner_step()
    check(len(held) == 1, "Reserved event did not reach runner")
    ter.stop("r", flush=True)
    check(ter.emit_reserved("e", (target, input_slot), publish) is False,
          "Cancellation fence released active resources")
    ter.start("r")
    check(ter.emit_reserved("other", (other_target, other_input), publish),
          "Flushed job leaked resources")
    ter.event_step()
    ter.runner_step()
    check(len(held) == 1, "New reserved job overtook draining receipt")
    held[0]["terminal"] = success()
    ter.runner_step()
    check(ter.emit_reserved("e", (target, input_slot), publish),
          "Terminal drain did not release resources")
    ter.event_step()
    ter.runner_step()
    held[1]["terminal"] = success()
    ter.runner_step()
    ter.runner_step()
    check(observed == ["runner tail"], "Cancelled routine resumed or successful tail lost")
    ter.runner_step()
    held[2]["terminal"] = success()
    ter.runner_step()
    ter.runner_step()
    check(observed == ["runner tail", "runner tail"] and not ter._reservations,
          "Completed routines leaked reservation")


def test_ter_reserved_failure_release():
    ter, observed, _, authority = deferred_ter_fixture()
    ter.start("r")
    resources = (("#BOT", ".bot:data"), ("#REST", "input"))
    def failing_write():
        ter.fail("FIXTURE_WRITE")
    rejects(lambda: ter.emit_reserved("e", resources, failing_write), "FIXTURE_WRITE")
    check(not ter.events and not ter._reservations, "Failed write leaked admission")
    check(ter.emit_reserved("e", resources, success), "Retry after failed write blocked")
    ter.stop("r")
    rejects(ter.event_step, "TER_STOPPED")
    check(not ter._reservations, "Stopped handoff leaked reservation")
    ter.start("r")
    check(ter.emit_reserved("e", resources, success), "Retry after stopped handoff blocked")
    authority[0] = False
    rejects(ter.event_step, "TER_AUTHORITY")
    check(not ter._reservations, "Revoked handoff leaked reservation")
    authority[0] = True
    ter.reload({}, {"e": "r"}, {"r": ["old"]})
    check(ter.emit_reserved("e", resources, success), "Snapshot admission failed")
    ter.reload({}, {"e": "r"}, {"r": ["new"]})
    ter.event_step()
    ter.runner_step()
    check(observed == ["old"] and not ter._reservations, "Reload changed admitted snapshot")


def test_ter_receipt_lifecycle():
    ter, observed, held, authority = deferred_ter_fixture()
    ter.reload({}, {"e": "demo:r", "other": "demox:r"},
               {"demo:r": ["hold", "tail"], "demox:r": ["other"]})
    ter.start("demo:r")
    ter.start("demox:r")
    first, second, third = ("1"*32, "2"*32, "3"*32)
    a, b, c = (("#A", "a"), ("#A", "b"), ("#A", "c"))

    def rows():
        return {row["id"]: row for row in ter.receipts("%demo")}

    check(ter.emit_reserved("e", (a,), success, receipt=first), "Receipt admission")
    check(ter.emit_reserved("e", (b,), success, receipt=second), "Second receipt admission")
    check(ter.emit_reserved("other", (c,), success, receipt=third), "Sibling receipt admission")
    check(set(rows()) == {first, second} and rows()[first]["status"] == "pending",
          "Receipt scope or pending state")
    rejects(lambda: ter.emit_reserved("e", (c,), success, receipt=first), "TER_RECEIPT_EXISTS")
    authority[0] = False
    check(not rows(), "Denied runner read disclosed receipt")
    authority[0] = True
    ter.event_step()
    ter.event_step()
    ter.event_step()
    ter.runner_step()
    check(len(held) == 1, "Deferred command missing")
    ter.stop("demo:r", flush=True)
    check(rows()[first]["status"] == "pending" and rows()[second]["status"] == "cancelled",
          "Fence or flushed receipt incorrectly projected")
    held[0]["terminal"] = success()
    for _ in range(len(ter.runners)):
        ter.runner_step()
    check(rows()[first]["status"] == "cancelled"
          and ter.receipts("%demox")[0]["status"] == "ok", "Drain or independent completion missing")
    ter.start("demo:r")
    ter.reload({}, {"e": "demo:r", "other": "demox:r"},
               {"demo:r": ["tail"], "demox:r": ["other"]})
    failed = "4"*32
    check(ter.emit_reserved("e", (a,), success, receipt=failed), "Failure fixture admission")
    ter.stop("demo:r")
    rejects(ter.event_step, "TER_STOPPED")
    check(rows()[failed]["status"] == "error" and rows()[failed]["code"] == "TER_STOPPED",
          "Handoff failure receipt missing")
    ter.start("demo:r")
    # Terminal history is bounded; current pending jobs cannot be evicted.
    live = "5"*32
    check(ter.emit_reserved("e", (a,), success, receipt=live), "Live receipt admission")
    ter.event_step()
    ter.stop("demo:r")  # queued work is retained, no active job.
    for index in range(10, 22):
        identity = format(index, "032x")
        check(ter.emit_reserved("other", (c,), success, receipt=identity), "Retention fixture admission")
        ter.event_step()
        # Reload retains old runner slots for admitted snapshots. A full
        # scheduler round visits each slot, including stopped runners.
        for _ in range(len(ter.runners)):
            ter.runner_step()
        check(any(row["id"] == identity and row["status"] == "ok"
                  for row in ter.receipts("%demox")) and c not in ter._reservations,
              "Retention fixture did not complete and release its resource")
    check(rows()[live]["status"] == "pending" and not rows().get(first)
          and len(ter._terminal_receipts) <= ter.event_capacity + ter.runner_capacity,
          "Terminal retention evicted live work or exceeded capacity")
    ter.start("demo:r")
    for _ in range(len(ter.runners)):
        ter.runner_step()
    check(rows()[live]["status"] == "ok" and not ter._reservations, "Retained receipt did not complete")


def test_ter_shared_mutation_admission():
    errors = ErrorSystem()
    adapters = AdapterRegistry(errors)
    adapters.register_interface("atomic_tree", ("replace_tree",))
    adapters.register("mem", mem_factory,
                      interfaces=("storage", "navigation", "atomic_tree"))
    adapters.seal()
    mounts = MountRegistry(errors, adapters, ("$MEM", "#A", "#I"))
    mounts.configure({name: {"adapter": "mem", "config": {}}
                      for name in ("$MEM", "#A", "#I")})
    state = State(errors, mounts, "$MEM", True)
    slots = []

    def execute(line):
        if line == "nested":
            return ter.run_once("&child", state.get_entry)
        if line == "hold":
            slot = {"done": False}
            slots.append(slot)
            def poll():
                if not slot["done"]:
                    return None
                state.set("#A:scope:held", 7)
                return success()
            return PendingOutcome({"status": "pending"}, poll, lambda: True)
        if line == "invalid":
            state.set("$outside", 99)
        else:
            state.set("#A:scope:held", 8)
        return success()

    ter = TER(errors, execute, 4, 4, lambda line, readonly: True,
              validate_reserved_command=lambda line: line != "unselected")
    state.bind_mutation_admission(ter.admit_mutation)
    try:
        state.set("&child", ["hold", "finish"])
        state.set("#A:scope:held", 1)
        state.set("#A:scope:other", 2)
        state.set("#I:receipt", 0)
        target = state.resource_identity("#A:scope:held", "storage")
        input_slot = state.resource_identity("#I:receipt", "storage")
        resources = (input_slot, target)
        ter.reload({}, {"e": "r"}, {"r": ["nested"]})
        ter.start("r")
        writer = state.input_writer("#I")

        def publish():
            writer("receipt", 1)
            return success()

        check(ter.emit_reserved("e", resources, publish), "Owner publication denied")
        for mutation in (lambda: state.set("#A:scope:held", 9),
                         lambda: state.delete("#A:scope:held"),
                         lambda: writer("receipt", 2),
                         lambda: state.replace_tree("#A:scope", {"other": 3})):
            rejects(mutation, "TER_RESOURCE_BUSY")
        check(state.get_entry("#A:scope:held") == (True, 1)
              and state.get_entry("#A:scope:other") == (True, 2),
              "Conflicting tree or exact mutation changed STATE")
        state.set("$outside", 4)
        ter.event_step()
        ter.runner_step()
        check(len(slots) == 1, "Nested deferred routine not admitted")
        rejects(lambda: writer("receipt", 3), "TER_RESOURCE_BUSY")
        slots[0]["done"] = True
        for _ in range(8):
            ter.runner_step()
        check(state.get_entry("#A:scope:held") == (True, 8)
              and not ter._reservations, "Nested completion lost lease or leaked it")
        writer("receipt", 4)
        state.set("#A:scope:held", 5)

        ter.reload({}, {"e": "r"}, {"r": ["invalid"]})
        check(ter.emit_reserved("e", resources, publish, receipt="f"*32), "Second admission failed")
        ter.event_step()
        rejects(ter.runner_step, "TER_RESOURCE_SCOPE")
        check(ter.receipts("%r") == [{"id":"f"*32,"runner":"%r","status":"error","code":"TER_RESOURCE_SCOPE"}],
              "Runner failure did not produce the actual error receipt")
        check(state.get_entry("$outside") == (True, 4)
              and not ter._reservations, "Out-of-scope write or leaked lease")
        state.set("$outside", 6)

        writer("receipt", 6)
        ter.reload({}, {"e": "r"}, {"r": ["unselected"]})
        rejects(lambda: ter.emit_reserved("e", resources, publish), "TER_RESOURCE_EFFECT")
        check(not ter.events and not ter._reservations, "Rejected command admitted")
        check(state.get_entry("#I:receipt") == (True, 6), "Rejected selection published input")
    finally:
        mounts.close()


TER_CASES = (
    ("HC.TER.chain", test_ter_chain),
    ("HC.TER.symbol_names", test_ter_symbol_names),
    ("HC.TER.routine_snapshot", test_ter_routine_snapshot),
    ("HC.TER.capacity", test_ter_capacity),
    ("HC.TER.reload", test_ter_reload),
    ("HC.TER.stop_failure", test_ter_stop_failure),
    ("HC.TER.stop_drain", test_ter_stop_drain),
    ("HC.TER.revoked_drain", test_ter_revoked_drain),
    ("HC.TER.nested_once_drain", test_ter_nested_once_drain),
    ("HC.TER.resource_reservation", test_ter_resource_reservation),
    ("HC.TER.receipt_lifecycle", test_ter_receipt_lifecycle),
    ("HC.TER.shared_mutation_admission", test_ter_shared_mutation_admission),
    ("HC.TER.reserved_failure_release", test_ter_reserved_failure_release),
    ("HC.TER.round_robin", test_ter_round_robin),
)

def test_expose_runtime_control():
    expose = Expose(ErrorSystem(), lambda: "2026-12-07 10:00:00 UTC")
    seen = []
    binding = Binding()
    binding.step = lambda: seen.append("step")
    expose.register(">static:80", binding)
    expose.configure_order([])
    steps = expose.poll_steps()
    expose.start()
    steps[0]()
    check(not seen and expose.report()[0]["status"] == "STOPPED", "Unselected boot")
    expose.start_service(">static:80")
    steps[0]()
    check(seen == ["step"] and expose.report()[0]["started_at"],
          "Live service slot or timestamp lost")
    expose.stop_service(">static:80")
    steps[0]()
    check(seen == ["step"] and expose.report()[0]["status"] == "STOPPED",
          "Stopped service polled")
    expose.start_service(">static:80")
    expose.close()
    check(not binding.open, "Dynamically started service leaked")


def test_expose_dependency_closure():
    expose = Expose(ErrorSystem())
    seen = []

    class Traced(Binding):
        def __init__(self, name, fail=False):
            super().__init__(fail)
            self.name = name

        def start(self):
            seen.append(("start", self.name))
            super().start()

        def close(self):
            seen.append(("close", self.name))
            super().close()

        def step(self):
            seen.append(("step", self.name))

        def prepare_share(self, visibility):
            seen.append(("share", self.name, visibility))

        def take_invitation(self):
            return "fixture invitation"

    for name in (">rest", ">studio", ">public", ">broken", ">aux", ">shared"):
        expose.register(name, Traced(name, name == ">broken"))
    rejects(lambda: expose.configure_dependencies({">studio": [">missing"]}), "EXPOSE_CONFIG")
    rejects(lambda: expose.configure_dependencies({">studio": [">rest"], ">rest": [">studio"]}),
            "EXPOSE_CONFIG")
    rejects(lambda: expose.configure_dependencies({">aux": [">aux"]}), "EXPOSE_CONFIG")
    graph = {">studio": [">rest"], ">public": [">rest"], ">shared": [">rest"],
             ">broken": [">rest", ">aux"]}
    expose.configure_dependencies(graph)
    graph[">studio"].clear()
    rejects(lambda: expose.configure_dependencies({}), "EXPOSE_CONFIG")
    expose.configure_order([">studio", ">public"])
    steps = expose.poll_steps()
    expose.start()
    check(seen == [("start", ">rest"), ("start", ">studio"), ("start", ">public")],
          "Prerequisites not started exactly once in order")
    for step in steps:
        step()
    check(seen[-3:] == [("step", ">rest"), ("step", ">studio"), ("step", ">public")],
          "Polling ignored dependency order")
    rejects(lambda: expose.stop_service(">rest"), "EXPOSE_DEPENDENCY")
    expose.stop_service(">studio")
    check(">rest" in expose.active and ">public" in expose.active, "Shared prerequisite stopped")
    try:
        expose.start_service(">broken")
    except ValueError:
        pass
    else:
        raise AssertionError("Failed dependent started")
    check(">rest" in expose.active and ">public" in expose.active
          and ">aux" not in expose.active and ">broken" not in expose.active,
          "Rollback closed an existing dependency or leaked a new binding")
    check(seen[-4:] == [("start", ">aux"), ("start", ">broken"),
                        ("close", ">broken"), ("close", ">aux")], "Rollback order wrong")
    expose.stop_service(">public")
    expose.stop_service(">rest")
    check(expose.start_shared_service(">shared", "lan") == "fixture invitation",
          "Shared startup failed")
    check(seen[-3:] == [("start", ">rest"), ("share", ">shared", "lan"), ("start", ">shared")],
          "Shared startup bypassed prerequisite closure")
    expose.stop_service(">shared")
    check(">rest" in expose.active, "Independent prerequisite was stopped")
    expose.close()


EXPOSE_CASES = (
    ("HC.EXPOSE.lifecycle", test_expose_lifecycle),
    ("HC.EXPOSE.rollback", test_expose_rollback),
    ("HC.EXPOSE.order", test_expose_order),
    ("HC.EXPOSE.runtime_control", test_expose_runtime_control),
    ("HC.EXPOSE.dependency_closure", test_expose_dependency_closure),
)

HC_CASES = STATE_CASES + INPUT_CASES + TER_CASES + EXPOSE_CASES + (
    ("HC.scheduler", test_scheduler),
)
