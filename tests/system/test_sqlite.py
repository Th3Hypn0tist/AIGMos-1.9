# deps: ["SQLITE"]
# libs: []
# target: CP
"""Native SQLite regression cases. All database writes use temporary fixtures."""

import os
import sqlite3
import tempfile

from system.library.adapters.sqlite import SQLiteAdapter


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def expect_error(operation, expected):
    try:
        operation()
    except expected:
        return
    raise AssertionError("Expected failure was not raised")


def test_presence():
    with tempfile.TemporaryDirectory() as root:
        adapter = SQLiteAdapter(os.path.join(root, "state.db"))
        try:
            check(adapter.get_entry("key") == (False, None), "Missing entry")
            for value in (None, False, 0, "", [], {}, {"a": [1, "ä"]}):
                adapter.set("key", value)
                present, stored = adapter.get_entry("key")
                check(present and type(stored) is type(value) and stored == value,
                      "Stored JSON value changed")
        finally:
            adapter.close()


def test_reopen_delete():
    with tempfile.TemporaryDirectory() as root:
        path = os.path.join(root, "state.db")
        adapter = SQLiteAdapter(path)
        try:
            adapter.set("b", 2)
            adapter.set("a", None)
        finally:
            adapter.close()
        adapter = SQLiteAdapter(path)
        try:
            check(adapter.list_symbols() == ["a", "b"], "Wrong symbol list")
            check(adapter.get_entry("a") == (True, None), "Persisted null lost")
            adapter.delete("a")
            adapter.delete("a")
            check(adapter.get_entry("a") == (False, None), "Deletion failed")
        finally:
            adapter.close()
        adapter = SQLiteAdapter(path)
        try:
            check(adapter.list_symbols() == ["b"], "Deletion not persisted")
        finally:
            adapter.close()


def test_isolation():
    with tempfile.TemporaryDirectory() as root:
        first = SQLiteAdapter(os.path.join(root, "first.db"))
        try:
            second = SQLiteAdapter(os.path.join(root, "second.db"))
            try:
                original = {"nested": [1]}
                first.set("key", original)
                original["nested"][0] = 2
                present, value = first.get_entry("key")
                check(present and value == {"nested": [1]}, "Write alias leaked")
                value["nested"][0] = 3
                check(first.get_entry("key") == (True, {"nested": [1]}),
                      "Read alias leaked")
                check(second.get_entry("key") == (False, None),
                      "Distinct databases share entries")
            finally:
                second.close()
        finally:
            first.close()


def test_invalid_save():
    with tempfile.TemporaryDirectory() as root:
        adapter = SQLiteAdapter(os.path.join(root, "state.db"))
        try:
            adapter.set("key", 7)
            cycle = []
            cycle.append(cycle)
            for value in (object(), cycle, {1: "x"}, float("nan"), float("inf")):
                expect_error(lambda: adapter.set("key", value), ValueError)
                check(adapter.get_entry("key") == (True, 7),
                      "Invalid write changed existing value")
        finally:
            adapter.close()


def test_sql_literals():
    with tempfile.TemporaryDirectory() as root:
        adapter = SQLiteAdapter(os.path.join(root, "state.db"))
        try:
            name = "x'; DROP TABLE kv; --"
            adapter.set("ordinary", 1)
            adapter.set(name, {"value": "'quoted'"})
            check(adapter.get_entry(name) == (True, {"value": "'quoted'"}),
                  "SQL literal not preserved")
            adapter.delete(name)
            check(adapter.list_symbols() == ["ordinary"],
                  "Literal affected unrelated data")
        finally:
            adapter.close()


def test_transaction_failure():
    with tempfile.TemporaryDirectory() as root:
        path = os.path.join(root, "state.db")
        adapter = SQLiteAdapter(path)
        try:
            adapter.set("key", 7)
            conn = sqlite3.connect(path)
            try:
                with conn:
                    conn.execute(
                        "CREATE TRIGGER reject_update BEFORE UPDATE ON kv "
                        "BEGIN SELECT RAISE(ABORT, 'fixture rejection'); END"
                    )
            finally:
                conn.close()
            expect_error(lambda: adapter.set("key", 8), sqlite3.IntegrityError)
            check(adapter.get_entry("key") == (True, 7), "Failed update lost value")
            adapter.set("other", 9)
            check(adapter.get_entry("other") == (True, 9),
                  "Connection unusable after failed transaction")
        finally:
            adapter.close()


def test_invalid_existing():
    with tempfile.TemporaryDirectory() as root:
        path = os.path.join(root, "state.db")
        adapter = SQLiteAdapter(path)
        try:
            conn = sqlite3.connect(path)
            try:
                with conn:
                    conn.executemany("INSERT INTO kv(symbol, value) VALUES(?, ?)",
                                     [(str(i), raw) for i, raw in enumerate(
                                         ("{", '{"a":1,"a":2}', "NaN", "1e999"))])
            finally:
                conn.close()
            for i in range(4):
                expect_error(lambda: adapter.get_entry(str(i)), ValueError)
        finally:
            adapter.close()


def test_schema():
    with tempfile.TemporaryDirectory() as root:
        path = os.path.join(root, "legacy.db")
        conn = sqlite3.connect(path)
        try:
            with conn:
                conn.execute("CREATE TABLE kv(symbol TEXT PRIMARY KEY, value TEXT NOT NULL)")
                conn.execute("INSERT INTO kv VALUES(?, ?)", ("key", "42"))
        finally:
            conn.close()
        adapter = SQLiteAdapter(path)
        try:
            check(adapter.get_entry("key") == (True, 42), "Legacy layout rejected")
        finally:
            adapter.close()
        path = os.path.join(root, "bad.db")
        conn = sqlite3.connect(path)
        try:
            with conn:
                conn.execute("CREATE TABLE kv(wrong TEXT)")
                conn.execute("INSERT INTO kv VALUES('keep')")
        finally:
            conn.close()
        expect_error(lambda: SQLiteAdapter(path), ValueError)
        conn = sqlite3.connect(path)
        try:
            check(conn.execute("SELECT wrong FROM kv").fetchall() == [("keep",)],
                  "Incompatible schema changed")
        finally:
            conn.close()


def test_paths_close():
    with tempfile.TemporaryDirectory() as root:
        for path in ("", ":memory:", "file:invalid", os.path.join(root, "missing", "db")):
            expect_error(lambda: SQLiteAdapter(path), ValueError)
        adapter = SQLiteAdapter(os.path.join(root, "state.db"))
        for key in ("", None, "x\x00"):
            expect_error(lambda: adapter.get_entry(key), ValueError)
            expect_error(lambda: adapter.set(key, 1), ValueError)
            expect_error(lambda: adapter.delete(key), ValueError)
        adapter.close()
        adapter.close()
        for operation in (lambda: adapter.get_entry("key"),
                          lambda: adapter.set("key", 1),
                          lambda: adapter.delete("key"), adapter.list_symbols):
            expect_error(operation, RuntimeError)


SQLITE_CASES = (
    ("SQLITE.presence", test_presence),
    ("SQLITE.reopen_delete", test_reopen_delete),
    ("SQLITE.isolation", test_isolation),
    ("SQLITE.invalid_save", test_invalid_save),
    ("SQLITE.sql_literals", test_sql_literals),
    ("SQLITE.transaction_failure", test_transaction_failure),
    ("SQLITE.invalid_existing", test_invalid_existing),
    ("SQLITE.schema", test_schema),
    ("SQLITE.paths_close", test_paths_close),
)


def test_navigation():
    with tempfile.TemporaryDirectory() as root:
        adapter = SQLiteAdapter(os.path.join(root, "state.db"))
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


SQLITE_CASES += (("SQLITE.navigation", test_navigation),)


def test_atomic_tree_rollback():
    with tempfile.TemporaryDirectory() as root:
        path = os.path.join(root, "state.db")
        adapter = SQLiteAdapter(path)
        try:
            adapter.set("scope:old", 1)
            adapter.set("scope2:keep", 2)
            with sqlite3.connect(path) as connection:
                connection.execute("CREATE TRIGGER reject_bad BEFORE INSERT ON kv "
                                   "WHEN NEW.symbol = 'scope:bad' "
                                   "BEGIN SELECT RAISE(ABORT, 'fixture'); END")
            # Explicit trusted fixture admission; production STATE supplies its own.
            admitted = []
            def admit(removed, written):
                admitted.append((removed, written))
            expect_error(lambda: adapter.replace_tree(
                "scope", {"scope:new": 3, "scope:bad": 4}, admit), sqlite3.IntegrityError)
            check(admitted == [(("scope:old",), ("scope:bad", "scope:new"))],
                  "Rollback did not admit the complete affected set")
            check(adapter.get_entry("scope:old") == (True, 1), "Delete not rolled back")
            check(adapter.get_entry("scope:new") == (False, None), "Partial insert")
            adapter.replace_tree("scope", {"scope:entry.json": "{}"}, admit)
            check(admitted[-1] == (("scope:old",), ("scope:entry.json",)),
                  "Successful replacement did not admit the complete affected set")
            check(adapter.get_entry("scope:old") == (False, None), "Stale file")
            check(adapter.get_entry("scope2:keep") == (True, 2), "Sibling deleted")
        finally:
            adapter.close()
        reopened = SQLiteAdapter(path)
        try:
            check(reopened.get_entry("scope:entry.json") == (True, "{}"), "Tree not durable")
        finally:
            reopened.close()


SQLITE_CASES += (("SQLITE.atomic_tree_rollback", test_atomic_tree_rollback),)
