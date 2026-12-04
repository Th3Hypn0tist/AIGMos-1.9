# deps: ["FILE"]
# libs: []
# target: CP
"""Native Linux FILE adapter cases. All writes use isolated temp directories."""

import json
import os
import tempfile
from unittest.mock import patch

from system.library.adapters.file import FileAdapter


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def expect_error(operation, expected):
    try:
        operation()
    except expected:
        return
    raise AssertionError("Expected failure was not raised")


def fixture(root):
    os.mkdir(os.path.join(root, "data"))
    return FileAdapter(root, "data", {"triggers": "triggers.json",
                                      "events": "events.json"})


def test_presence():
    with tempfile.TemporaryDirectory() as root:
        adapter = fixture(root)
        try:
            check(adapter.get_entry("triggers") == (False, None),
                  "Missing document not distinguished")
            check(adapter.list_symbols() == [], "Unexpected initial document")
            for value in (None, False, 0, "", [], {}, {"a": [1, "ä"]}):
                adapter.set("triggers", value)
                present, stored = adapter.get_entry("triggers")
                check(present and type(stored) is type(value) and stored == value,
                      "Stored JSON value changed")
            adapter.set("events", [])
            check(adapter.list_symbols() == ["events", "triggers"],
                  "Non-deterministic document listing")
        finally:
            adapter.close()


def test_reopen_delete():
    with tempfile.TemporaryDirectory() as root:
        adapter = fixture(root)
        try:
            adapter.set("triggers", {"enabled": True})
        finally:
            adapter.close()
        adapter = FileAdapter(root, "data", {"triggers": "triggers.json"})
        try:
            check(adapter.get_entry("triggers") == (True, {"enabled": True}),
                  "Document did not survive close")
            adapter.delete("triggers")
            adapter.delete("triggers")
            check(adapter.get_entry("triggers") == (False, None),
                  "Deleted document remains")
        finally:
            adapter.close()


def test_plain_json():
    with tempfile.TemporaryDirectory() as root:
        adapter = fixture(root)
        try:
            expected = {"trigger": {"enabled": True}}
            adapter.set("triggers", expected)
            with open(os.path.join(root, "data", "triggers.json"),
                      encoding="utf-8") as stream:
                check(json.load(stream) == expected, "Unexpected document wrapper")
            check(sorted(os.listdir(os.path.join(root, "data"))) ==
                  ["triggers.json"], "Temporary document leaked")
        finally:
            adapter.close()


def test_invalid_existing():
    with tempfile.TemporaryDirectory() as root:
        adapter = fixture(root)
        try:
            filename = os.path.join(root, "data", "triggers.json")
            for raw in ('{', '{"a":1,"a":2}', 'NaN', 'Infinity', '1e999'):
                with open(filename, "w", encoding="utf-8") as stream:
                    stream.write(raw)
                expect_error(lambda: adapter.get_entry("triggers"), ValueError)
                with open(filename, encoding="utf-8") as stream:
                    check(stream.read() == raw, "Read changed invalid document")
        finally:
            adapter.close()


def test_invalid_save():
    with tempfile.TemporaryDirectory() as root:
        adapter = fixture(root)
        try:
            adapter.set("triggers", {"old": 1})
            cycle = []
            cycle.append(cycle)
            for value in (object(), cycle, {1: "x"}, float("nan"), float("inf")):
                expect_error(lambda: adapter.set("triggers", value), ValueError)
                check(adapter.get_entry("triggers") == (True, {"old": 1}),
                      "Invalid write replaced prior document")
            check(os.listdir(os.path.join(root, "data")) == ["triggers.json"],
                  "Failed validation leaked temporary document")
        finally:
            adapter.close()


def test_replace_failure():
    with tempfile.TemporaryDirectory() as root:
        adapter = fixture(root)
        try:
            adapter.set("triggers", {"old": 1})
            with patch("system.library.adapters.file.os.replace",
                       side_effect=OSError("Injected replacement failure")):
                expect_error(lambda: adapter.set("triggers", {"new": 2}), OSError)
            check(adapter.get_entry("triggers") == (True, {"old": 1}),
                  "Failed replacement lost old document")
            check(os.listdir(os.path.join(root, "data")) == ["triggers.json"],
                  "Failed replacement leaked temporary document")
        finally:
            adapter.close()


def test_bindings():
    with tempfile.TemporaryDirectory() as root:
        adapter = fixture(root)
        try:
            for name in ("../config.json", "/etc/passwd", "unbound"):
                expect_error(lambda: adapter.get_entry(name), ValueError)
                expect_error(lambda: adapter.set(name, 1), ValueError)
                expect_error(lambda: adapter.delete(name), ValueError)
            for directory in ("config", "config.json", "..", "/tmp", "a/b"):
                expect_error(lambda: FileAdapter(root, directory,
                                                 {"x": "x.json"}), ValueError)
            for name in ("../x.json", "/x.json", "config.json", "x.txt"):
                expect_error(lambda: FileAdapter(root, "data", {"x": name}),
                             ValueError)
            expect_error(lambda: FileAdapter(root, "data",
                                             {"x": "x.json", "y": "x.json"}),
                         ValueError)
        finally:
            adapter.close()


def test_links():
    with tempfile.TemporaryDirectory() as root:
        adapter = fixture(root)
        try:
            protected = os.path.join(root, "config.json")
            entry = os.path.join(root, "data", "triggers.json")
            with open(protected, "w", encoding="utf-8") as stream:
                stream.write('{"protected":true}')
            for link in (os.symlink, os.link):
                link(protected, entry)
                try:
                    expect_error(lambda: adapter.get_entry("triggers"), ValueError)
                    expect_error(lambda: adapter.set("triggers", {}), ValueError)
                    expect_error(lambda: adapter.delete("triggers"), ValueError)
                    with open(protected, encoding="utf-8") as stream:
                        check(json.load(stream) == {"protected": True},
                              "Protected file changed")
                finally:
                    os.unlink(entry)
            os.symlink(os.path.join(root, "data"), os.path.join(root, "alias"))
            expect_error(lambda: FileAdapter(root, "alias", {"x": "x.json"}),
                         OSError)
        finally:
            adapter.close()


def test_close():
    with tempfile.TemporaryDirectory() as root:
        adapter = fixture(root)
        adapter.close()
        adapter.close()
        for operation in (lambda: adapter.get_entry("triggers"),
                          lambda: adapter.set("triggers", 1),
                          lambda: adapter.delete("triggers"),
                          adapter.list_symbols):
            expect_error(operation, RuntimeError)


FILE_CASES = (
    ("FILE.presence", test_presence),
    ("FILE.reopen_delete", test_reopen_delete),
    ("FILE.plain_json", test_plain_json),
    ("FILE.invalid_existing", test_invalid_existing),
    ("FILE.invalid_save", test_invalid_save),
    ("FILE.replace_failure", test_replace_failure),
    ("FILE.bindings", test_bindings),
    ("FILE.links", test_links),
    ("FILE.close", test_close),
)


def test_navigation():
    with tempfile.TemporaryDirectory() as root:
        os.mkdir(os.path.join(root, "data"))
        adapter = FileAdapter(root, "data", {
            "cgpt:chats:0001": "one.json",
            "cgpt:chats:0002": "two.json",
            "cgpt:messages:1": "three.json",
            "cgpt2:chats:1": "four.json",
        })
        try:
            check(adapter.list_entries("") == [], "Empty storage listed")
            for key in ("cgpt:chats:0001", "cgpt:chats:0002",
                        "cgpt:messages:1", "cgpt2:chats:1"):
                adapter.set(key, 1)
            check(adapter.list_entries("") == ["cgpt", "cgpt2"],
                  "Wrong root children")
            check(adapter.list_entries("cgpt") == ["chats", "messages"],
                  "Wrong scope children")
            check(adapter.list_entries("cgpt:chats") == ["0001", "0002"],
                  "Wrong entity listing")
            check(adapter.list_entries("cgpt:chats:0001") == [],
                  "Leaf has children")
            check(adapter.list_entries("missing") == [], "Unknown scope listed")
            adapter.delete("cgpt:chats:0001")
            check(adapter.list_entries("cgpt:chats") == ["0002"],
                  "Deleted entry remains")
            for bad in (None, "cgpt:", ":cgpt", "cgpt::chats", "x y", "x\x00"):
                expect_error(lambda: adapter.list_entries(bad), ValueError)
        finally:
            adapter.close()
        expect_error(lambda: adapter.list_entries(""), RuntimeError)


FILE_CASES += (("FILE.navigation", test_navigation),)
