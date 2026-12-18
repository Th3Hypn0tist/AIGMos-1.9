# deps: ["HC.STATE", "HC.STATE.MEM", "HC.STATE.FILE", "HC.INPUT"]
# libs: ["unittest", "tempfile", "os", "json"]
# target: CP

import json
import os
import tempfile
import unittest

from system.core.input import InputGate
from system.core.state.api import StateEngine
from system.core.state.file import FileAdapter, FileSaveError
from system.core.state.memory import MemAdapter
from system.core.state.symbols import validate_symbol


class TestMemory(unittest.TestCase):
    def test_defensive_copy(self):
        mem = MemAdapter()
        value = {"a": [1]}
        mem.set("$a:k", value)
        value["a"].append(2)
        got = mem.get("$a:k")
        got["a"].append(3)
        self.assertEqual(mem.get("$a:k"), {"a": [1]})

    def test_missing_and_null(self):
        mem = MemAdapter()
        self.assertIsNone(mem.get("$a:k"))
        self.assertFalse(mem.contains("$a:k"))
        mem.set("$a:k", None)
        self.assertTrue(mem.contains("$a:k"))
        mem.delete("$a:k")
        self.assertFalse(mem.contains("$a:k"))

    def test_invalid_write_preserves_old(self):
        mem = MemAdapter()
        mem.set("$a:k", 7)
        for value in (object(), {1: "not a string key"}):
            with self.assertRaises(TypeError):
                mem.set("$a:k", value)
            self.assertEqual(mem.get("$a:k"), 7)

    def test_cyclic_write(self):
        mem = MemAdapter()
        data = []
        data.append(data)
        with self.assertRaises(ValueError):
            mem.set("$a:k", data)
        self.assertFalse(mem.contains("$a:k"))

    def test_opaque_binary(self):
        mem = MemAdapter()
        mem.set("$a:k", b"sample")
        self.assertEqual(mem.get("$a:k"), b"sample")


class TestState(unittest.TestCase):
    def test_volatile_default(self):
        state = StateEngine()
        state.write_state("$demo:value", "ERROR", "HC.CS")
        self.assertEqual(state.read_state("$demo:value"), "ERROR")
        self.assertFalse(StateEngine().contains("$demo:value"))

    def test_writer_metadata_and_deletion(self):
        state = StateEngine()
        state.write_state("$foo:bar", None, "HC.CS")
        first = state.read_record("$foo:bar")
        self.assertTrue(first["exists"])
        self.assertIsNone(first["value"])
        self.assertEqual(first["writer"], "HC.CS")
        state.delete_state("$foo:bar", "HC.CS")
        last = state.read_record("$foo:bar")
        self.assertFalse(last["exists"])
        self.assertGreater(last["write_id"], first["write_id"])

    def test_failed_write_does_not_increment(self):
        state = StateEngine()
        state.write_state("$foo:bar", 1, "HC.CS")
        first = state.read_record("$foo:bar")
        with self.assertRaises(TypeError):
            state.write_state("$foo:bar", object(), "HC.CS")
        self.assertEqual(state.read_record("$foo:bar"), first)

    def test_invalid_symbol_raises(self):
        for bad in ("", "$", "$a:", "$a::b", "$a:b c", "$a:b\u00a0", " $a:b", "$a/b"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                validate_symbol(bad)

    def test_dot_named_root(self):
        state = StateEngine()
        state.write_state("$SYSTEM.boot:mode", "x", "HC.CS")
        self.assertTrue(state.contains("$SYSTEM.boot:mode"))
        self.assertFalse(state.contains("$SYSTEM:boot:mode"))

    def test_unselected_structure(self):
        state = StateEngine()
        with self.assertRaises(ValueError):
            state.write_state("#data:x", 1, "HC.CS")
        with self.assertRaises(ValueError):
            state.read_state("#data:x")

    def test_bound_route_longest_and_boundary(self):
        a, b = MemAdapter(), MemAdapter()
        state = StateEngine({"$device": a, "$device:config": b})
        state.write_state("$device:x", 1, "HC.CS")
        state.write_state("$device:config:x", 2, "HC.CS")
        state.write_state("$device2:x", 3, "HC.CS")
        state.write_state("$device.other:x", 4, "HC.CS")
        self.assertEqual(a.get("$device:x"), 1)
        self.assertEqual(b.get("$device:config:x"), 2)
        self.assertFalse(a.contains("$device2:x"))
        self.assertFalse(a.contains("$device.other:x"))
        self.assertEqual(state.list_symbols(), ["$device.other:x", "$device2:x", "$device:config:x", "$device:x"])

    def test_mount_selection_frozen(self):
        routes = {"$dev": MemAdapter()}
        state = StateEngine(routes)
        old = routes["$dev"]
        routes["$dev"] = MemAdapter()
        state.write_state("$dev:k", 1, "HC.CS")
        self.assertEqual(old.get("$dev:k"), 1)

    def test_unbound_adapter_fails(self):
        with self.assertRaises(TypeError):
            StateEngine({"$dev": None})

    def test_read_only_ter_binding(self):
        state = StateEngine()
        state.write_state("$demo:x", 5, "HC.CS")
        read = state._ter_read_port()
        self.assertEqual(read("$demo:x")["value"], 5)
        self.assertFalse(hasattr(read, "write_state"))

    def test_missing_writer_fails(self):
        state = StateEngine()
        with self.assertRaises(ValueError):
            state.write_state("$demo:x", 1, "")
        self.assertFalse(state.contains("$demo:x"))


class TestInput(unittest.TestCase):
    def test_input_only_relative_write(self):
        state = StateEngine()
        port = InputGate(state._write_input_mem)
        port.write("sensor:temperature", 22.1)
        self.assertEqual(state.read_record("$I:sensor:temperature")["writer"], "HC.INPUT")
        self.assertEqual(state.read_state("$I:sensor:temperature"), 22.1)
        self.assertFalse(hasattr(port, "read_state"))
        self.assertFalse(hasattr(port, "dispatch"))

    def test_input_reject_escape(self):
        state = StateEngine()
        port = InputGate(state._write_input_mem)
        for bad in ("$SYSTEM:boot", "#I:a", "../bad", "x:", "x::y", "x y"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                port.write(bad, 1)
        self.assertEqual(state.list_symbols(), [])

    def test_input_reject_structured_mode(self):
        state = StateEngine()
        with self.assertRaises(ValueError):
            InputGate(state._write_input_mem, root="#I")

    def test_input_internal_defense(self):
        state = StateEngine()
        with self.assertRaises(ValueError):
            state._write_input_mem("$OTHER:x", 1)
        with self.assertRaises(ValueError):
            state._write_input_mem("$I", 1)
        self.assertEqual(state.list_symbols(), [])

    def test_input_cannot_write_external_route(self):
        remote = MemAdapter()
        state = StateEngine({"$I": remote})
        port = InputGate(state._write_input_mem)
        with self.assertRaises(ValueError):
            port.write("x", 1)
        self.assertEqual(remote.list_symbols(), [])


class TestFile(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.temp.name, "data.json")
        self.file = FileAdapter({"owner": self.path})

    def tearDown(self):
        self.temp.cleanup()

    def test_explicit_file_roundtrip(self):
        self.assertEqual(self.file.load_json("owner"), (False, None))
        self.file.save_json_atomic("owner", {"a": [1, None]})
        self.assertEqual(self.file.load_json("owner"), (True, {"a": [1, None]}))
        self.file.save_json_atomic("owner", None)
        self.assertEqual(self.file.load_json("owner"), (True, None))

    def test_no_mem_persistence(self):
        state = StateEngine()
        port = InputGate(state._write_input_mem)
        port.write("new", 1)
        state.write_state("$demo:k", 2, "HC.CS")
        self.assertFalse(os.path.exists(self.path))

    def test_existing_invalid_fails(self):
        with open(self.path, "w") as stream:
            stream.write("{")
        with self.assertRaises(ValueError):
            self.file.load_json("owner")

    def test_failed_replace_preserves_file_and_mem(self):
        self.file.save_json_atomic("owner", {"old": 1})
        state = StateEngine()
        state.write_state("$demo:k", "new", "HC.CS")
        def broken_replace(src, dst):
            raise OSError("replacement failed")
        failed = FileAdapter({"owner": self.path}, replace=broken_replace)
        with self.assertRaises(OSError):
            failed.save_json_atomic("owner", {"new": 2})
        self.assertEqual(self.file.load_json("owner"), (True, {"old": 1}))
        self.assertEqual(state.read_state("$demo:k"), "new")
        self.assertFalse(os.path.exists(self.path + ".tmp"))

    def test_invalid_json_preserves_file(self):
        self.file.save_json_atomic("owner", {"old": 1})
        for bad in (float("nan"), b"raw", {1: "bad"}):
            with self.subTest(bad=bad), self.assertRaises((ValueError, TypeError)):
                self.file.save_json_atomic("owner", bad)
        self.assertEqual(self.file.load_json("owner"), (True, {"old": 1}))

    def test_stale_temp_is_not_deleted(self):
        with open(self.path + ".tmp", "w") as stream:
            stream.write("other owner")
        with self.assertRaises(FileExistsError):
            self.file.save_json_atomic("owner", {})
        with open(self.path + ".tmp", "r") as stream:
            self.assertEqual(stream.read(), "other owner")

    def test_unbound_document(self):
        with self.assertRaises(ValueError):
            self.file.load_json("../config")
        with self.assertRaises(ValueError):
            self.file.save_json_atomic(self.path, {})

    def test_missing_atomic_capability(self):
        self.file._replace = None
        with self.assertRaises(RuntimeError):
            self.file.save_json_atomic("owner", {})
        self.assertFalse(os.path.exists(self.path))

    def test_verify_candidate_before_replace(self):
        self.file.save_json_atomic("owner", {"old": 1})
        class BrokenRoundTrip(FileAdapter):
            def _load_path(self, path):
                if path.endswith(".tmp"):
                    raise ValueError("invalid candidate")
                return super()._load_path(path)
        failed = BrokenRoundTrip({"owner": self.path})
        with self.assertRaises(ValueError):
            failed.save_json_atomic("owner", {"new": 2})
        self.assertEqual(self.file.load_json("owner"), (True, {"old": 1}))

    def test_cleanup_error_preserves_operation_error(self):
        from unittest.mock import patch
        def broken_replace(src, dst):
            raise OSError("replace failed")
        failed = FileAdapter({"owner": self.path}, replace=broken_replace)
        with patch("system.core.state.file.os.remove", side_effect=OSError("cleanup failed")):
            with self.assertRaises(FileSaveError) as caught:
                failed.save_json_atomic("owner", {"new": 2})
        self.assertEqual(str(caught.exception.operation_error), "replace failed")
        self.assertEqual(str(caught.exception.cleanup_error), "cleanup failed")


if __name__ == "__main__":
    unittest.main()
