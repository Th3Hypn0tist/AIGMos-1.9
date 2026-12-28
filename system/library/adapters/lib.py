# deps: []
# libs: []
# target: CP
"""Bound library directory; colon directories, selected JSON or native CS documents.

R/RW is an installation capability. R cannot be overridden by AccessCore.
No implicit root fallback, code execution, symlinks, or duplicate paths.
"""
import json
import os
import re
import secrets
import stat

_SEGMENT = re.compile(r"^[A-Za-z0-9_-]+$")
_DIR = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
_LIMIT = 4 * 1024 * 1024
_CS_LIMIT = 65536


def _pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("Duplicate JSON member")
        out[key] = value
    return out


def _constant(value):
    raise ValueError("Invalid JSON number")


def _parts(key, suffix):
    if type(key) is not str or not key:
        raise ValueError("Library entry required")
    parts = key.split(":")
    members = parts[-1].split(".")
    if not all(_SEGMENT.fullmatch(p) for p in parts[:-1] + members):
        raise ValueError("Invalid library address")
    if suffix == ".cs":
        return parts[:-1], parts[-1], []
    return parts[:-1], members[0], members[1:]


class LibraryAdapter:
    def __init__(self, directory, mode, value_type=None, suffix=".json"):
        if mode not in ("R", "RW"):
            raise ValueError("Invalid library mode")
        if value_type not in (None, "text"):
            raise ValueError("Invalid selected library value type")
        if (suffix not in (".json", ".role", ".cs") or suffix == ".role" and mode != "R"
                or suffix == ".cs" and value_type is not None):
            raise ValueError("Invalid selected library suffix")
        self._suffix = suffix
        self._limit = _CS_LIMIT if suffix == ".cs" else _LIMIT
        self._value_type = value_type
        self._mode = mode
        self._fd = os.open(directory, _DIR)

    def _directory(self, parts, create=False):
        if self._fd is None:
            raise RuntimeError("Library closed")
        fd = os.dup(self._fd)
        try:
            for part in parts:
                if not _SEGMENT.fullmatch(part):
                    raise ValueError("Invalid directory segment")
                try:
                    os.stat(part + self._suffix, dir_fd=fd, follow_symlinks=False)
                except FileNotFoundError:
                    pass
                else:
                    raise ValueError("Library file/directory collision")
                try:
                    child = os.open(part, _DIR, dir_fd=fd)
                except FileNotFoundError:
                    if not create:
                        raise
                    os.mkdir(part, mode=0o700, dir_fd=fd)
                    child = os.open(part, _DIR, dir_fd=fd)
                os.close(fd)
                fd = child
            return fd
        except BaseException:
            os.close(fd)
            raise

    def _check_collision(self, fd, name):
        if name.endswith(self._suffix):
            try:
                collision = os.stat(name[:-len(self._suffix)], dir_fd=fd, follow_symlinks=False)
            except FileNotFoundError:
                return
            if stat.S_ISDIR(collision.st_mode):
                raise ValueError("Library file/directory collision")

    def _load(self, fd, name):
        try:
            child = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
        except FileNotFoundError:
            return False, None
        try:
            self._check_collision(fd, name)
            info = os.fstat(child)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > self._limit:
                raise ValueError("Unsafe library document")
            with os.fdopen(child, "rb", closefd=False) as stream:
                raw = stream.read(self._limit + 1)
            if len(raw) > self._limit:
                raise ValueError("Library size limit")
            if self._suffix == ".cs":
                text = raw.decode("utf-8").replace("\r\n", "\n")
                value = text.split("\n") if text else []
                if value and value[-1] == "":
                    value.pop()
                self._cs_lines(value)
                return True, value
            value = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs, parse_constant=_constant)
            json.dumps(value, allow_nan=False)
            return True, value
        finally:
            os.close(child)

    @staticmethod
    def _member(value, members):
        for part in members:
            if type(value) is not dict or part not in value:
                return False, None
            value = value[part]
        return True, value

    def get_entry(self, key):
        dirs, doc, members = _parts(key, self._suffix)
        try:
            fd = self._directory(dirs)
        except FileNotFoundError:
            return False, None
        try:
            found, value = self._load(fd, doc + self._suffix)
            present, result = self._member(value, members) if found else (False, None)
            if present and self._value_type == "text" and type(result) is not str:
                raise ValueError("Text library requires a string")
            return present, result
        finally:
            os.close(fd)

    @staticmethod
    def _cs_lines(value):
        if (type(value) is not list or any(type(line) is not str or not line.strip()
                or any(c in line for c in ("\r", "\n", "\x00")) for line in value)):
            raise ValueError("Native CS library requires one nonempty command per line")

    def _write(self, fd, name, value):
        def check(item):
            if type(item) is dict:
                if any(type(k) is not str for k in item): raise ValueError("JSON key must be text")
                for v in item.values(): check(v)
            elif type(item) is list:
                for v in item: check(v)
            elif type(item) not in (str,int,float,bool,type(None)):
                raise ValueError("Unsupported library value")
        if self._suffix == ".cs":
            self._cs_lines(value)
            raw = ("\n".join(value) + ("\n" if value else "")).encode("utf-8")
        else:
            check(value)
            raw = json.dumps(value, ensure_ascii=False, allow_nan=False).encode("utf-8")
        if len(raw) > self._limit:
            raise ValueError("Library size limit")
        temp = ".lib-" + secrets.token_hex(16) + ".tmp"
        child = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=fd)
        try:
            with os.fdopen(child, "wb") as stream:
                stream.write(raw)
                stream.flush()
                os.fsync(stream.fileno())
            self._check_collision(fd, name)
            self._load(fd, name)
            os.replace(temp, name, src_dir_fd=fd, dst_dir_fd=fd)
            os.fsync(fd)
        finally:
            try:
                os.unlink(temp, dir_fd=fd)
            except FileNotFoundError:
                pass

    def _mutable(self):
        if self._mode != "RW":
            raise PermissionError("Read-only library")

    def set(self, key, value):
        self._mutable()
        if self._value_type == "text" and type(value) is not str:
            raise ValueError("Text library requires a string")
        dirs, doc, members = _parts(key, self._suffix)
        fd = self._directory(dirs, create=True)
        try:
            found, previous = self._load(fd, doc + self._suffix)
            if members:
                tree = previous if found else {}
                parent = tree
                for part in members[:-1]:
                    if type(parent) is not dict:
                        raise ValueError("Library member is not an object")
                    parent = parent.setdefault(part, {})
                if type(parent) is not dict:
                    raise ValueError("Library member is not an object")
                parent[members[-1]] = value
                value = tree
            self._write(fd, doc + self._suffix, value)
        finally:
            os.close(fd)

    def delete(self, key):
        self._mutable()
        dirs, doc, members = _parts(key, self._suffix)
        try:
            fd = self._directory(dirs)
        except FileNotFoundError:
            return
        try:
            found, previous = self._load(fd, doc + self._suffix)
            if not found:
                return
            if members:
                found, parent = self._member(previous, members[:-1])
                if found and type(parent) is dict and members[-1] in parent:
                    del parent[members[-1]]
                    self._write(fd, doc + self._suffix, previous)
            else:
                os.unlink(doc + self._suffix, dir_fd=fd)
                os.fsync(fd)
        finally:
            os.close(fd)

    def list_entries(self, address):
        parts = address.split(":") if address else []
        if not all(_SEGMENT.fullmatch(p) for p in parts):
            if address:
                _parts(address, self._suffix)
                return []
        # A document is a leaf of the colon directory hierarchy. Its
        # dotted routine members are already projected at the parent.
        # Check the final component in its parent, preserving real collisions.
        if parts:
            try:
                parent = self._directory(parts[:-1])
            except FileNotFoundError:
                return []
            try:
                if self._load(parent, parts[-1] + self._suffix)[0]:
                    return []
            finally:
                os.close(parent)
        try:
            fd = self._directory(parts)
        except (FileNotFoundError, NotADirectoryError):
            return []
        try:
            names = set()
            def arrays(value, prefix):
                if type(value) is list:
                    names.add(prefix)
                elif type(value) is dict:
                    for part, child in value.items():
                        if _SEGMENT.fullmatch(part):
                            arrays(child, prefix + "." + part)
            for name in os.listdir(fd):
                info = os.stat(name, dir_fd=fd, follow_symlinks=False)
                if stat.S_ISDIR(info.st_mode) and _SEGMENT.fullmatch(name):
                    if name in names:
                        raise ValueError("Library file/directory collision")
                    names.add(name)
                elif name.endswith(self._suffix) and (
                        all(_SEGMENT.fullmatch(part) for part in name[:-len(self._suffix)].split("."))
                        if self._suffix == ".cs" else _SEGMENT.fullmatch(name[:-len(self._suffix)])):
                    stem = name[:-len(self._suffix)]
                    if stem in names:
                        raise ValueError("Library file/directory collision")
                    found, value = self._load(fd, name)
                    if found:
                        names.add(stem)
                        if self._suffix != ".cs":
                            arrays(value, stem)
            return sorted(names)
        finally:
            os.close(fd)

    def list_symbols(self):
        def walk(parts):
            scope=":".join(parts)
            for item in self.list_entries(scope):
                key=":".join(parts+[item])
                if self.get_entry(key)[0]:
                    yield key
                elif "." not in item:
                    yield from walk(parts+[item])
        return sorted(set(walk([])))

    def close(self):
        fd, self._fd = self._fd, None
        if fd is not None:
            os.close(fd)


def create_adapter(directory, mode, value_type=None, suffix=".json"):
    return LibraryAdapter(directory, mode, value_type, suffix)
