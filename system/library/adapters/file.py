# deps: []
# libs: []
# target: CP
"""Explicit JSON document adapter for Linux. A19-055..058 / CLEAN-005.

UNLOCKED development ABI. BOOT supplies an existing, trusted installation
root, one dedicated data directory and a symbol -> filename binding.
No command-provided paths, automatic MEM mirroring or config access.
"""

import json
import math
import os
import secrets
import stat


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError("Non-finite JSON value")


def _validate(value, active=None):
    kind = type(value)
    if value is None or kind in (bool, int, str):
        return
    if kind is float:
        if not math.isfinite(value):
            raise ValueError("Non-finite JSON value")
        return
    if kind not in (dict, list):
        raise ValueError("Unsupported JSON value")
    if active is None:
        active = set()
    marker = id(value)
    if marker in active:
        raise ValueError("Cyclic JSON value")
    active.add(marker)
    try:
        if kind is dict:
            for key, item in value.items():
                if type(key) is not str:
                    raise ValueError("JSON object keys must be strings")
                _validate(item, active)
        else:
            for item in value:
                _validate(item, active)
    finally:
        active.remove(marker)


def _component(value):
    return (type(value) is str and bool(value)
            and value not in (".", "..")
            and all(c in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-. "
                    for c in value)
            and value == value.strip()
            and not value.startswith("."))


class FileAdapter:
    def __init__(self, root, directory, documents):
        if not _component(directory) or directory.lower() in ("config", "config.json"):
            raise ValueError("Invalid data directory")
        if type(documents) is not dict or not documents:
            raise ValueError("Explicit document bindings required")
        names = set()
        for symbol, filename in documents.items():
            if type(symbol) is not str or not symbol or "\x00" in symbol:
                raise ValueError("Invalid document identity")
            if (not _component(filename) or not filename.endswith(".json")
                    or filename.lower() == "config.json" or filename in names):
                raise ValueError("Invalid or duplicate document filename")
            names.add(filename)
        self._documents = dict(documents)
        self._fd = None
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        root_fd = os.open(root, flags)
        try:
            self._fd = os.open(directory, flags, dir_fd=root_fd)
        finally:
            os.close(root_fd)

    def _ensure_open(self):
        if self._fd is None:
            raise RuntimeError("FILE adapter closed")

    def _filename(self, symbol):
        self._ensure_open()
        if type(symbol) is not str or symbol not in self._documents:
            raise ValueError("Unbound document identity")
        return self._documents[symbol]

    def _existing(self, name):
        try:
            info = os.stat(name, dir_fd=self._fd, follow_symlinks=False)
        except FileNotFoundError:
            return False
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError("Unsafe document entry")
        return True

    def _load(self, name):
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                     dir_fd=self._fd)
        try:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError("Unsafe document entry")
            with os.fdopen(fd, "r", encoding="utf-8", closefd=False) as stream:
                value = json.load(stream, object_pairs_hook=_unique_pairs,
                                  parse_constant=_reject_constant)
            _validate(value)
            return value
        finally:
            os.close(fd)

    def get_entry(self, symbol):
        name = self._filename(symbol)
        if not self._existing(name):
            return False, None
        return True, self._load(name)

    def set(self, symbol, value):
        name = self._filename(symbol)
        _validate(value)
        self._existing(name)
        encoded = json.dumps(value, ensure_ascii=True, allow_nan=False,
                             separators=(",", ":"))
        temporary = ".aigmos-" + secrets.token_hex(16) + ".tmp"
        fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                     0o600, dir_fd=self._fd)
        try:
            try:
                with os.fdopen(fd, "w", encoding="utf-8", closefd=False) as stream:
                    stream.write(encoded)
                    stream.flush()
                    os.fsync(fd)
            finally:
                os.close(fd)
            # Validate the actual temporary document before replacing the old one.
            self._load(temporary)
            self._existing(name)
            os.replace(temporary, name, src_dir_fd=self._fd, dst_dir_fd=self._fd)
        except BaseException:
            try:
                os.unlink(temporary, dir_fd=self._fd)
            except OSError:
                pass  # Preserve original error; never retry the write.
            raise

    def delete(self, symbol):
        name = self._filename(symbol)
        if self._existing(name):
            os.unlink(name, dir_fd=self._fd)

    def list_symbols(self):
        self._ensure_open()
        return sorted(symbol for symbol, name in self._documents.items()
                      if self._existing(name))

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

    def close(self):
        if self._fd is not None:
            fd = self._fd
            self._fd = None
            os.close(fd)


def create_adapter(root, directory, documents):
    return FileAdapter(root, directory, documents)
