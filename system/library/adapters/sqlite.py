# deps: []
# libs: []
# target: CP
"""Explicit SQLite STATE adapter. A19-058 / CLEAN-008.

UNLOCKED development ABI. One synchronous connection per instance.
The trusted composition selects the database path; no runtime path
selection, directory creation, external database driver or fallback.
The legacy kv(symbol, value) layout is retained.
"""

import json
import math
import os
import sqlite3
from pathlib import Path


def _validate(value, active=None):
    kind = type(value)
    if value is None or kind in (bool, int, str):
        return
    if kind is float:
        if not math.isfinite(value):
            raise ValueError("Non-finite storage value")
        return
    if kind not in (dict, list):
        raise ValueError("Unsupported storage value")
    if active is None:
        active = set()
    marker = id(value)
    if marker in active:
        raise ValueError("Cyclic storage value")
    active.add(marker)
    try:
        if kind is list:
            for item in value:
                _validate(item, active)
        else:
            for key, item in value.items():
                if type(key) is not str:
                    raise ValueError("Storage object keys must be strings")
                _validate(item, active)
    finally:
        active.remove(marker)


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError("Non-finite JSON value")


def sqlite_binding_keys(path):
    """Side-effect-free physical ownership of the configured database file.

    A canonical path catches not-yet-created files; device/inode catches
    existing hard links. The deployment owns stable path configuration.
    """
    if (type(path) is not str or not path or "\x00" in path
            or path == ":memory:" or path.startswith("file:")):
        raise ValueError("Explicit persistent SQLite path required")
    canonical = os.path.realpath(os.path.abspath(path))
    keys = [("local-file-path", canonical)]
    try:
        info = os.stat(canonical)
    except FileNotFoundError:
        pass
    else:
        keys.append(("local-file-inode", info.st_dev, info.st_ino))
    return tuple(keys)


class SQLiteAdapter:
    def __init__(self, path):
        if type(path) is not str or not path or "\x00" in path:
            raise ValueError("Invalid SQLite path")
        if path == ":memory:" or path.startswith("file:"):
            raise ValueError("Explicit persistent SQLite path required")
        self._path = os.path.abspath(path)
        if not os.path.isdir(os.path.dirname(self._path)):
            raise ValueError("SQLite parent directory does not exist")
        self._conn = sqlite3.connect(self._path, timeout=5.0)
        try:
            with self._conn:
                self._conn.execute(
                    "CREATE TABLE IF NOT EXISTS kv ("
                    "symbol TEXT PRIMARY KEY NOT NULL, value TEXT NOT NULL)"
                )
                # Reject incompatible existing storage instead of silently
                # selecting a different table or replacing its contents.
                columns = self._conn.execute("PRAGMA table_info(kv)").fetchall()
                if (len(columns) != 2
                        or columns[0][1] != "symbol"
                        or columns[0][2].upper() != "TEXT"
                        or columns[0][5] != 1
                        or columns[1][1] != "value"
                        or columns[1][2].upper() != "TEXT"
                        or columns[1][3] != 1
                        or columns[1][5] != 0):
                    raise ValueError("Incompatible SQLite storage schema")
        except BaseException:
            self.close()
            raise

    def _connection(self):
        if self._conn is None:
            raise RuntimeError("SQLite adapter closed")
        return self._conn

    def _check(self, symbol):
        conn = self._connection()
        if type(symbol) is not str or not symbol or "\x00" in symbol:
            raise ValueError("Invalid storage address")
        return conn

    def get_entry(self, symbol):
        conn = self._check(symbol)
        row = conn.execute("SELECT value FROM kv WHERE symbol = ?",
                           (symbol,)).fetchone()
        if row is None:
            return False, None
        value = json.loads(row[0], object_pairs_hook=_unique_pairs,
                           parse_constant=_reject_constant)
        _validate(value)
        return True, value

    def set(self, symbol, value):
        conn = self._check(symbol)
        _validate(value)
        encoded = json.dumps(value, ensure_ascii=True, allow_nan=False,
                             separators=(",", ":"))
        with conn:
            conn.execute(
                "INSERT INTO kv(symbol, value) VALUES(?, ?) "
                "ON CONFLICT(symbol) DO UPDATE SET value = excluded.value",
                (symbol, encoded)
            )

    def delete(self, symbol):
        conn = self._check(symbol)
        with conn:
            conn.execute("DELETE FROM kv WHERE symbol = ?", (symbol,))

    def list_symbols(self):
        conn = self._connection()
        rows = conn.execute("SELECT symbol FROM kv ORDER BY symbol").fetchall()
        return [row[0] for row in rows]

    def list_entries(self, address):
        """List sorted distinct immediate child names under a relative scope.

        Empty scope is the mount root. Symbol keys remain opaque to storage
        operations; navigation projects only colon-delimited addressable keys.
        """
        if (type(address) is not str
                or any(c.isspace() or c == "\x00" for c in address)
                or (address and any(not part for part in address.split(":")))):
            raise ValueError("Invalid navigation address")
        prefix = address + ":" if address else ""
        children = set()
        for symbol in self.list_symbols():
            if (any(c.isspace() or c == "\x00" for c in symbol)
                    or any(not part for part in symbol.split(":"))):
                continue
            if symbol.startswith(prefix) and len(symbol) > len(prefix):
                children.add(symbol[len(prefix):].split(":", 1)[0])
        return sorted(children)

    def replace_tree(self, prefix, rows, admit):
        """Validate, lock, admit and mutate in one SQLite transaction."""
        conn = self._connection()
        if (type(prefix) is not str or "\x00" in prefix
                or type(rows) is not dict or not callable(admit)):
            raise ValueError("Invalid tree replacement")
        boundary = prefix + ":" if prefix else ""
        prepared = {}
        for key, value in rows.items():
            self._check(key)
            if key != prefix and not key.startswith(boundary):
                raise ValueError("Tree key outside scope")
            _validate(value)
            prepared[key] = json.dumps(value, ensure_ascii=True,
                                       allow_nan=False, separators=(",", ":"))
        clause = " WHERE symbol = ? OR substr(symbol, 1, ?) = ?" if prefix else ""
        params = (prefix, len(boundary), boundary) if prefix else ()
        if conn.in_transaction:
            raise RuntimeError("Unexpected active SQLite transaction")
        with conn:
            # Acquire the write lock before reading the deletion set; no
            # external SQLite writer can insert an unchecked descendant.
            conn.execute("BEGIN IMMEDIATE")
            affected = {row[0] for row in conn.execute(
                "SELECT symbol FROM kv" + clause, params)}
            admit(tuple(sorted(affected - set(prepared))), tuple(sorted(prepared)))
            conn.execute("DELETE FROM kv" + clause, params)
            conn.executemany("INSERT INTO kv(symbol, value) VALUES(?, ?)",
                             prepared.items())

    def close(self):
        if self._conn is not None:
            conn = self._conn
            self._conn = None
            conn.close()


def create_adapter(path):
    return SQLiteAdapter(path)


class RootBoundSQLiteFactory:
    """Trusted composition binds the deployment root before mount registration.

    Does not open a resource until called by the existing AdapterRegistry.
    Path authorization remains the composition's existing config gate; this
    is not a new confinement rule and preserves absolute-path semantics.
    """
    def __init__(self, root):
        self._root = Path(root)

    def binding_keys(self, path):
        return sqlite_binding_keys(str(self._root / path))

    def open(self, path):
        return create_adapter(str(self._root / path))
