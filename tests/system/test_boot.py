# deps: ["BOOT", "HC.CS", "MEM", "FILE", "SQLITE"]
# libs: ["ERROR"]
# target: CP
"""Native BOOT and command integration tests, isolated local directories."""
import json
import os
import tempfile
from system.boot import Boot
from system.hc.cs.command_registry import CommandRegistry
from system.lib.contracts.errors import Error, ErrorSystem
from system.library.adapters.mem import create_adapter as mem
from system.library.adapters.file import create_adapter as file
from system.library.adapters.sqlite import create_adapter as sqlite, sqlite_binding_keys
from system.library.commands.basic import register


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def rejects(operation, code):
    try:
        operation()
    except Error as error:
        check(error.record["code"] == code, "Unexpected error: " + error.record["code"])
        return
    raise AssertionError("Expected failure")


def fixture(root, backend="sqlite", target="CP", explicit=False,
            script=None, factories=None, dependency_ok=True, restore=None,
            diagnostics=None):
    if factories is None:
        factories = {"mem": (mem, ("storage", "navigation")),
                     "file": (file, ("storage", "navigation")),
                     "sqlite": (sqlite, ("storage", "navigation"), sqlite_binding_keys)}
    config = {"state": {"bindings": {
        "$MEM": {"adapter": backend, "config": (
            {"path": os.path.join(root, "basic.db")} if backend == "sqlite"
            else {"root": root, "directory": "data",
                  "documents": {"$I:sensor:data": "input.json",
                                "$SYSTEM.boot:ready": "boot.json",
                                "&jobs": "jobs.json",
                                "&jobs:0": "jobs_index_symbol.json",
                                "&single": "single.json"}}
            if backend == "file" else {})}},
        "structured": False},
        "event": {"capacity": 4}, "runner": {"capacity": 4}}
    if diagnostics is not None:
        config.update(diagnostics)
    if explicit:
        config["state"]["backend"] = backend
    if restore is None:
        restore = lambda state, components: ({}, {}, {})
    return Boot(target, root, ("$MEM",), (), "$MEM", factories,
                lambda registry, state, ter, expose: register(
                    registry, ErrorSystem(), state, ter, expose),
                restore, lambda root, components: dependency_ok,
                reader=lambda path: json.dumps(config),
                script_reader=lambda root: script)


def test_boot_cp_default():
    with tempfile.TemporaryDirectory() as root:
        boot = fixture(root, script="set $SYSTEM.boot:ready true")
        try:
            boot.start()
            check(boot.execute("get $SYSTEM.boot:ready").cso() is True,
                  "Boot script did not execute")
            check(boot.execute("ls $SYSTEM.boot").cso() == ["ready"],
                  "Basic navigation failed")
        finally:
            boot.close()
        boot = fixture(root)
        try:
            boot.start()
            check(boot.execute("get $SYSTEM.boot:ready").cso() is True,
                  "Default CP storage did not persist")
        finally:
            boot.close()


def test_boot_mp_selection():
    # CP-hosted FILE adapter proves selection logic, not actual MP filesystem.
    with tempfile.TemporaryDirectory() as root:
        os.mkdir(os.path.join(root, "data"))
        boot = fixture(root, "file", "MP", script="set $SYSTEM.boot:ready true")
        try:
            boot.start()
            check(boot.execute("get $SYSTEM.boot:ready").cso() is True,
                  "MP target FILE selection failed")
        finally:
            boot.close()
        boot = fixture(root, "file", "MP")
        try:
            boot.start()
            check(boot.execute("get $SYSTEM.boot:ready").cso() is True,
                  "FILE target selection persistence failed")
        finally:
            boot.close()


def test_boot_mandatory_mem():
    with tempfile.TemporaryDirectory() as root:
        boot = fixture(root, factories={"sqlite": (sqlite, ("storage", "navigation"), sqlite_binding_keys)})
        rejects(boot.start, "BOOT_MEM")
        check(boot.status() == "failed", "Missing MEM did not fail boot")


def test_boot_pruned_file():
    with tempfile.TemporaryDirectory() as root:
        factories = {"mem": (mem, ("storage", "navigation"))}
        boot = fixture(root, "mem", "MP", True, factories=factories)
        try:
            boot.start()
            check(boot.execute("set $I:sensor:data 0").cso() == "OK", "Explicit MEM")
            check(boot.execute("get $I:sensor:data").cso() == 0, "MEM read")
        finally:
            boot.close()
        boot = fixture(root, "mem", "MP", factories=factories)
        rejects(boot.start, "BOOT_BACKEND")


def test_boot_fail_closed():
    with tempfile.TemporaryDirectory() as root:
        boot = fixture(root, dependency_ok=False)
        rejects(boot.start, "BOOT_DEPENDENCY")
        check(not os.path.exists(os.path.join(root, "basic.db")),
              "Dependency failure opened storage")
        rejects(lambda: boot.execute("ls $MEM"), "BOOT_LIFECYCLE")
        rejects(boot.start, "BOOT_LIFECYCLE")


def test_boot_script_failure():
    with tempfile.TemporaryDirectory() as root:
        boot = fixture(root, script="set $SYSTEM.boot:ready true\nunknown\nset $SYSTEM.boot:ready false")
        rejects(boot.start, "CS_UNKNOWN")
        check(boot.status() == "failed", "Failed script activated runtime")
        boot = fixture(root)
        try:
            boot.start()
            check(boot.execute("get $SYSTEM.boot:ready").cso() is True,
                  "Boot failure rolled back or continued script")
        finally:
            boot.close()


def test_basic_commands():
    with tempfile.TemporaryDirectory() as root:
        boot = fixture(root)
        try:
            boot.start()
            for literal, value in (("null", None), ("false", False), ("0", 0),
                                   ('"ERROR"', "ERROR"), ("[]", [])):
                check(not boot.execute("set $I:sensor:data " + literal).is_failure(),
                      "Set failed")
                result = boot.execute("get $I:sensor:data")
                check(not result.is_failure() and type(result.value) is type(value)
                      and result.value == value, "Typed payload changed")
            check(boot.execute("set $I:sensor:data broken").is_failure(), "Invalid JSON")
            check(boot.execute("get $I:sensor:data").value == [], "Invalid write changed value")
            check(boot.execute("ls $I:sensor").value == ["data"], "Navigation failed")
            check(boot.execute("cat $I:sensor:data").value == [], "cat typed read")
            boot.execute('set &sample.part ["get $I:sensor:data"]').require_success()
            check("sample.part" in boot.execute("ls &").require_success().value, "Logical routine root")
            check(boot.execute("ls &sample*").require_success().value == ["&sample.part"], "Prefix navigation")
            check(boot.execute("cat &sample.part").value == ["get $I:sensor:data"], "Routine cat")
            check(boot.execute("cat &missing").is_failure(), "Missing cat")
            check(boot.execute("ls >").value == [], "Headless EXPOSE inventory")
            # Both ls paths are reads through their respective owners.
            restricted = boot._cs.execute_restricted
            check(restricted("ls $I:sensor").require_success().value == ["data"],
                  "Restricted STATE navigation unavailable")
            check(restricted("ls >").require_success().value == [],
                  "Restricted EXPOSE inventory unavailable")
            denied = restricted("set $I:sensor:data 42")
            check(denied.is_failure() and denied.error.record["code"] == "CS_EFFECT",
                  "Read-only CS ceiling bypassed")
            check(boot.execute("get $I:sensor:data").value == [],
                  "Restricted command mutated STATE")
            check(not boot.execute("delete $I:sensor:data").is_failure(), "Delete failed")
            check(boot.execute("get $I:sensor:data").is_failure(), "Missing entry success")
        finally:
            boot.close()


def test_boot_ter():
    with tempfile.TemporaryDirectory() as root:
        def restore(state, components):
            state.set("$I:sensor:data", False)
            return ({"t": ("state.eq $I:sensor:data true", "e")},
                    {"e": "r"}, {"r": ["set $SYSTEM.boot:ready true"]})
        boot = fixture(root, script="run.start r", restore=restore)
        try:
            boot.start()
            check(not boot.execute("set $I:sensor:data true").is_failure(), "Input state")
            for _ in range(8):
                boot.step()
            check(boot.execute("get $SYSTEM.boot:ready").value is True, "TER via BOOT")
        finally:
            boot.close()



def test_basic_quoted_arguments():
    with tempfile.TemporaryDirectory() as root:
        boot = fixture(root, backend="mem", explicit=True)
        try:
            boot.start()
            check(not boot.execute('set $system.config:boot "ready now"').is_failure(),
                  "Raw JSON setter changed")
            check(boot.execute('get "$system.config:boot"').cso() == "ready now",
                  "Quoted KV address")
            check(boot.execute("ls '$system.config'").cso() == ["boot"],
                  "Quoted KV list")
            for line in ('delete "$system.config:boot" extra',
                         'delete "$system.config:boot', 'delete ""'):
                result = boot.execute(line)
                check(result.is_failure() and
                      result.error.record["code"] == "CS_ARGUMENT",
                      "Malformed command accepted")
            check(boot.execute("get $system.config:boot").cso() == "ready now",
                  "Malformed delete changed state")
            check(not boot.execute('delete "$system.config:boot"').is_failure(),
                  "Quoted delete failed")
            check(boot.execute("get $system.config:boot").is_failure(),
                  "Delete did not take effect")
        finally:
            boot.close()


def test_basic_assignment():
    with tempfile.TemporaryDirectory() as root:
        boot = fixture(root, backend="mem", explicit=True)
        try:
            boot.start()
            for line, expected in (
                ("$system:boot = value", "value"),
                ("$system:boot=a=b", "a=b"),
                ('$system:boot = "$other:key"', "$other:key"),
                ("$system:boot =", ""),
                ("$system:boot = 30", "30"),
            ):
                check(not boot.execute(line).is_failure(), "Assignment failed")
                check(boot.execute("get $system:boot").value == expected,
                      "Literal assignment changed")
            check(not boot.execute('set $system.config:source {"x":1}').is_failure(),
                  "Typed source setup")
            check(not boot.execute("$system:boot = $system.config:source").is_failure(),
                  "Reference copy")
            check(boot.execute("get $system:boot").value == {"x": 1}, "Typed copy")
            for line in ("$system:boot = $missing:key", "$system:boot = &routine",
                         "$system:boot = #unselected:value", "$system: = broken"):
                check(boot.execute(line).is_failure(), "Invalid reference accepted")
            check(boot.execute("get $system:boot").value == {"x": 1},
                  "Failed assignment changed destination")
            check(not boot.execute("set $system:boot 30").is_failure(), "JSON setter")
            check(boot.execute("get $system:boot").value == 30, "JSON type changed")
        finally:
            boot.close()


def test_basic_source_bindings():
    registry = CommandRegistry()
    names = register(registry, ErrorSystem(), object(), object(), None)
    registry.seal()
    expected = ("add", "cat", "cp", "delete", "dispatch", "event.emit", "get", "ls", "run", "run.flush",
                "run.start", "run.stop", "run.validate", "set", "state.eq")
    check(registry.names() == expected, "Basic command surface changed")
    for name in expected:
        check(registry.source_path(name) ==
              "/system/library/commands/" + ("run/__init__" if name == "run" else name.replace(".", "/")) + ".py",
              "Concrete command source missing")
    check(names == ("get", "ls", "state.eq"), "Predicate declaration changed")
    check(registry.effect("ls") == "read", "Navigation effect differs")
    check(registry.effect("set") == "write", "Set effect changed")
    check(registry.effect("add") == "write", "Append effect changed")
    check(registry.effect("state.eq") == "compute", "Compute effect changed")
    check(registry.effect("cp") == "write" and "state.copy" not in registry.names(), "Single copy command")
    check(registry.resolve("basic") is None, "Composition is executable")
    check(registry.effect("run") == "control", "Run effect changed")
    minimal = CommandRegistry()
    register(minimal, ErrorSystem(), object(), None, None)
    minimal.seal()
    check(minimal.names() == ("add", "cat", "cp", "delete", "get", "ls", "set", "state.eq"),
          "Pruned TER command registered")


def test_routine_validate():
    with tempfile.TemporaryDirectory() as root:
        boot = fixture(root, backend="mem", explicit=True)
        try:
            boot.start()
            for routine in (["set $changed true", "get $changed"],
                            ["get $changed", "set $changed true"]):
                boot.execute("set $draft " + json.dumps(routine)).require_success()
                result = boot.execute("run.validate $draft").require_success()
                check(result.value == 2, "Wrong routine step count")
                check(boot.execute("get $changed").is_failure(), "Validation executed a step")
                check(boot.execute("get $draft").value == routine, "Validation mutated draft")
            for routine, code in (([], "TER_ROUTINE"),
                                  (["unselected.command"], "TER_COMMAND"),
                                  (["ac.activate"], "TER_COMMAND"),
                                  (["get $x\nset $x true"], "TER_COMMAND"),
                                  ({"0": "get $x", "1": "get $y"}, "TER_ROUTINE"),
                                  ({"1": "get $x", "01": "get $y"}, "TER_ROUTINE")):
                boot.execute("set $draft " + json.dumps(routine)).require_success()
                result = boot.execute("run.validate $draft")
                check(result.is_failure() and result.error.record["code"] == code,
                      "Invalid routine accepted")
            check(boot.execute("run.validate &missing").is_failure(), "Missing draft accepted")
            check(boot.execute("run.validate $draft extra").is_failure(), "Extra operand accepted")
        finally:
            boot.close()


def test_run_once():
    with tempfile.TemporaryDirectory() as root:
        boot = fixture(root, backend="mem", explicit=True)
        try:
            boot.start()
            boot.execute('set &inner ["set $value 2", "get $value"]').require_success()
            boot.execute('set &outer ["set $value 1", "run &inner", "get $value"]').require_success()
            check(boot.execute("run &outer").cso() == 2, "Nested routine order")
            check(boot.execute("run get $value").cso() == 2, "Raw run")
            boot.execute('set $command "set $value 3"').require_success()
            boot.execute("run $command").require_success()
            check(boot.execute("get $value").cso() == 3, "Symbolic command")
            boot.execute('set &cycle ["run &cycle"]').require_success()
            check(boot.execute("run &cycle").is_failure(), "Routine cycle accepted")
            boot.execute('set &stop ["get $missing", "set $value 4"]').require_success()
            check(boot.execute("run &stop").is_failure(), "Routine error swallowed")
            check(boot.execute("get $value").cso() == 3, "Routine advanced on error")
        finally:
            boot.close()


def test_symbol_dispatch():
    # Selected structured mount, same BASIC and TER execution path.
    with tempfile.TemporaryDirectory() as root:
        config = {"state":{"backend":"mem","structured":True,"bindings":{
                     "$MEM":{"adapter":"mem","config":{}},
                     "#MAP":{"adapter":"mem","config":{}}}},
                  "event":{"capacity":4},"runner":{"capacity":4}}
        boot = Boot("CP", root, ("$MEM", "#MAP"), (), "$MEM",
                    {"mem": (mem, ("storage","navigation"))},
                    lambda registry,state,ter,expose: register(registry, ErrorSystem(), state, ter, expose),
                    lambda *args: ({},{},{}), lambda *args: True,
                    reader=lambda path: json.dumps(config), script_reader=lambda root: None)
        try:
            boot.start()
            boot.execute('set $selection "DIRECT"').require_success()
            boot.execute('set #MAP:actions {"DIRECT":"set $value 7","ROUTINE":"run &selected"}').require_success()
            boot.execute('set &selected ["set $value 9", "get $value"]').require_success()
            boot.execute("dispatch $selection #MAP:actions").require_success()
            check(boot.execute("get $value").value == 7, "Direct dispatch not executed")
            boot.execute('set $selection "ROUTINE"').require_success()
            check(boot.execute("dispatch $selection #MAP:actions").require_success().value == 9,
                  "Routine dispatch not executed")
            boot.execute('set $selection "UNMATCHED"').require_success()
            check(not boot.execute("dispatch $selection #MAP:actions").require_success().payload_present,
                  "Unmatched selection must be a successful NO-OP")
            check(boot.execute("get $value").value == 9, "Unmatched selection changed state")
            check(boot.execute("dispatch $selection #MAP:missing").is_failure(),
                  "Missing mapping admitted")
            check(boot._cs.execute_restricted("dispatch $selection #MAP:actions").is_failure(),
                  "Restricted CS admitted dispatch")
        finally:
            boot.close()


def test_state_copy():
    with tempfile.TemporaryDirectory() as root:
        boot = fixture(root, backend="mem", explicit=True)
        try:
            boot.start()
            for value in (None, False, 0, "text", ["get $x"], {"nested": [1, 2]}):
                boot.execute("set $source " + json.dumps(value)).require_success()
                boot.execute("cp $source $target").require_success()
                result = boot.execute("get $target").require_success().value
                check(type(result) is type(value) and result == value, "Typed copy changed data")
            boot.execute('set $source ["get $x"]').require_success()
            boot.execute("cp $source &draft").require_success()
            check(boot.execute("get &draft").value == ["get $x"], "Array copy failed")
            check(boot.execute("cp $absent &draft").is_failure(), "Missing source accepted")
            boot.execute("set $source 42").require_success()
            check(boot.execute("cp $source &draft").is_failure(), "Invalid list accepted")
            check(boot.execute("get &draft").value == ["get $x"], "Invalid copy mutated target")
            check(boot.execute("cp $source &draft extra").is_failure(), "Extra operand accepted")
        finally:
            boot.close()


def test_boot_diagnostic_config():
    with tempfile.TemporaryDirectory() as root:
        boot = fixture(root, backend="mem", explicit=True,
                       diagnostics={"errors": {"buffer": 1},
                                    "logging": {"mode": "cs", "buffer": 2}})
        try:
            boot.start()
            for line in ("unknown", "set $I:sample:data 4", "missing"):
                boot.execute(line)
            errors = boot.errors()
            logs = boot.logs()
            check(len(errors) == 1 and errors[0]["code"] == "CS_UNKNOWN",
                  "Independent Error Buffer capacity")
            check([row["command"] for row in logs] == ["set", "missing"],
                  "Independent Log Buffer capacity")
            check([row["status"] for row in logs] == ["OK", "ERROR"],
                  "Wrong log classification")
            check(logs[0]["parameters"] == "[REDACTED]", "Unsafe parameter capture")
            errors[0]["code"] = "changed"
            logs[0]["command"] = "changed"
            check(boot.errors()[0]["code"] == "CS_UNKNOWN"
                  and boot.logs()[0]["command"] == "set", "Diagnostic snapshot alias")
        finally:
            boot.close()


def test_boot_diagnostic_rejection():
    with tempfile.TemporaryDirectory() as root:
        for config in ({"errors": {"buffer": True}},
                       {"errors": {"buffer": -1}},
                       {"logging": {"buffer": 1.5}},
                       {"logging": {"mode": "debug"}},
                       {"logging": {"extra": True}},
                       {"errors": []}):
            boot = fixture(root, diagnostics=config)
            rejects(boot.start, "CONFIG_INVALID")
            check(boot.status() == "failed", "Invalid diagnostics activated BOOT")
        boot = fixture(root, diagnostics={"logging": {"mode": "ac"}})
        rejects(boot.start, "BOOT_LOG_CONFIG")
        check(not os.path.exists(os.path.join(root, "basic.db")),
              "Rejected diagnostic config opened storage")
        check(len(boot.errors()) == 1 and not boot.logs(),
              "Early non-CS error fabricated trace")


def test_ordered_list_storage():
    with tempfile.TemporaryDirectory() as root:
        os.mkdir(os.path.join(root, "data"))
        for backend in ("mem", "file"):
            boot = fixture(root, backend, explicit=True)
            try:
                boot.start()
                check(boot.execute("get &jobs").is_failure(), "Missing list found")
                check(boot.execute("set &jobs []").cso() == "OK", "Empty list creation")
                check(boot.execute("get &jobs").value == [], "Empty list lost")
                check(boot.execute('set &jobs ["record a",null,false,0]').cso() == "OK",
                      "List storage failed")
                expected = ["record a", None, False, 0]
                value = boot.execute("get &jobs").value
                check(value == expected, "Order or typed values changed")
                value.append("alias")
                check(boot.execute("get &jobs").value == expected, "Storage alias")
                for invalid in ("null", "false", "{}", '"text"'):
                    check(boot.execute("set &jobs " + invalid).is_failure(),
                          "Non-array list value accepted")
                    check(boot.execute("get &jobs").value == expected,
                          "Invalid update changed list")
                call = boot.execute
                check(call("get &jobs --index 1").require_success().payload_present
                      and call("get &jobs --index 1").value is None, "Null array entry lost")
                check(call("cat &jobs --index 2").value is False, "Indexed cat differs from get")
                check(call("get &jobs --index 3").value == 0, "Zero array entry lost")
                call('set &jobs:0 ["separate symbol"]').require_success()
                call('set &jobs --index 0 {"message":"typed value"}').require_success()
                call("add &jobs --json [1,2]").require_success()
                call("add &jobs --json false").require_success()
                call("delete &jobs --index 1").require_success()
                expected = [{"message": "typed value"}, False, 0, [1, 2], False]
                check(call("get &jobs").value == expected, "Native index compaction or typed append")
                check(call("get &jobs:0").value == ["separate symbol"], "Index aliases another symbol")
                for command in ("get &jobs --index -1", "get &jobs --index 01",
                                "get &jobs --index 5", "set &jobs --index 5 1",
                                "delete &jobs --index 5", "set &jobs --index 0 not-json",
                                "delete &missing --index 0", "get $jobs --index 0",
                                "add $jobs --json 1"):
                    check(call(command).is_failure(), "Invalid ordered-array operation admitted: " + command)
                    check(call("get &jobs").value == expected, "Rejected index operation mutated array")
                call("set &single [null]").require_success()
                call("delete &single --index 0").require_success()
                check(call("get &single").value == [], "Element deletion removed array symbol")
            finally:
                boot.close()
            boot = fixture(root, backend, explicit=True)
            try:
                boot.start()
                result = boot.execute("get &jobs")
                if backend == "file":
                    check(result.value == expected, "Explicit FILE list did not persist")
                    check(boot.execute("delete &jobs").cso() == "OK", "List deletion failed")
                    check(boot.execute("get &jobs").is_failure(), "Deleted list remains")
                else:
                    check(result.is_failure(), "MEM list survived restart")
            finally:
                boot.close()


def test_literal_append():
    with tempfile.TemporaryDirectory() as root:
        os.mkdir(os.path.join(root, "data"))
        for backend in ("mem", "file"):
            boot = fixture(root, backend, explicit=True)
            try:
                boot.start()
                for line in ('add &jobs "set $pump 1"', 'add &jobs "$literal"',
                             'add &jobs ""', 'add &jobs 30'):
                    check(boot.execute(line).cso() == "OK", "Append failed")
                expected = ["set $pump 1", "$literal", "", "30"]
                check(boot.execute("get &jobs").value == expected,
                      "Literal append changed values or order")
                for line in ("add &jobs", "add &jobs extra arguments",
                             "add !trigger value", "add &jobs: value"):
                    check(boot.execute(line).is_failure(), "Malformed append accepted")
                check(boot.execute("get &jobs").value == expected,
                      "Rejected append mutated list")
                check(boot.execute('set $SYSTEM.boot:ready {"10":"ten","2":"two"}').cso() == "OK",
                      "Numeric object setup")
                check(boot.execute('add $SYSTEM.boot:ready next').cso() == "OK",
                      "Numeric append failed")
                check(boot.execute("get $SYSTEM.boot:ready").value ==
                      {"10": "ten", "2": "two", "11": "next"}, "Numeric append order")
                for raw, expected_value in (("null", None), ('{"bad":1}', {"bad": 1}),
                                            ("[]", [])):
                    boot.execute("set $SYSTEM.boot:ready " + raw).require_success()
                    check(boot.execute("add $SYSTEM.boot:ready x").is_failure(),
                          "Invalid object accepted")
                    check(boot.execute("get $SYSTEM.boot:ready").value == expected_value,
                          "Rejected object append mutated state")
            finally:
                boot.close()
            if backend == "file":
                boot = fixture(root, backend, explicit=True)
                try:
                    boot.start()
                    check(boot.execute("get &jobs").value ==
                          ["set $pump 1", "$literal", "", "30"], "Append not persisted")
                finally:
                    boot.close()


BOOT_CASES = (
    ("BOOT.cp_default", test_boot_cp_default),
    ("BOOT.mp_selection", test_boot_mp_selection),
    ("BOOT.mandatory_mem", test_boot_mandatory_mem),
    ("BOOT.pruned_file", test_boot_pruned_file),
    ("BOOT.fail_closed", test_boot_fail_closed),
    ("BOOT.script_failure", test_boot_script_failure),
    ("BOOT.basic_commands", test_basic_commands),
    ("BOOT.basic_quoted_arguments", test_basic_quoted_arguments),
    ("BOOT.basic_assignment", test_basic_assignment),
    ("BOOT.basic_source_bindings", test_basic_source_bindings),
    ("BOOT.symbol_dispatch", test_symbol_dispatch),
    ("BOOT.ter", test_boot_ter),
    ("BOOT.routine_validate", test_routine_validate),
    ("BOOT.state_copy", test_state_copy),
    ("BOOT.run_once", test_run_once),
    ("BOOT.ordered_list_storage", test_ordered_list_storage),
    ("BOOT.literal_append", test_literal_append),
    ("BOOT.diagnostic_config", test_boot_diagnostic_config),
    ("BOOT.diagnostic_rejection", test_boot_diagnostic_rejection),
)
