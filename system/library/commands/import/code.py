# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: CP
"""Bounded generic text file/tree import, selected local operator only."""
from fnmatch import fnmatch
from pathlib import Path
import stat

from system.hc.cs.parser import parse_arguments, is_symbol_reference
from system.hc.cs.outcome import success
from system.lib.contracts.errors import Error


DEFAULT_IGNORE = ("__pycache__", "*.pyc", "*.pyo", "*.sqlite", "*.db",
                  ".DS_Store", "Thumbs.db", ".git", ".venv", "node_modules")
MAX_FILE_BYTES = 16 * 1024 * 1024
MAX_TOTAL_BYTES = 64 * 1024 * 1024
MAX_ENTRIES = 8192
MAX_DEPTH = 64


def _segment(name):
    if (not name or name.startswith(".") or name.endswith(".")
            or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._"
                   for c in name)):
        raise ValueError("Invalid source name")


def collect(root, source):
    """Read/validate the entire candidate before requesting any mutation."""
    root = Path(root).resolve()
    if type(source) is not str or not source or "\x00" in source:
        raise ValueError("Invalid source")
    path = Path(source)
    if path.is_absolute():
        path = path.relative_to(root)
    if not path.parts or ".." in path.parts:
        raise ValueError("Source must be beneath installation root")
    current = root
    for part in path.parts:
        current = current / part
        if current.is_symlink():
            raise ValueError("Symlink source")
    items = {}
    total = 0
    visited = 0

    def walk(entry, parts, depth):
        nonlocal total, visited
        visited += 1
        if visited > MAX_ENTRIES or depth > MAX_DEPTH:
            raise ValueError("Source tree exceeds bound")
        if any(fnmatch(entry.name, pattern) for pattern in DEFAULT_IGNORE):
            return
        mode = entry.lstat().st_mode
        if stat.S_ISLNK(mode):
            raise ValueError("Symlink source")
        if stat.S_ISDIR(mode):
            # Bound enumeration even for ignored entries.
            children = []
            for child in entry.iterdir():
                if len(children) + visited >= MAX_ENTRIES:
                    raise ValueError("Source tree exceeds bound")
                children.append(child)
            for child in sorted(children, key=lambda p: p.name):
                _segment(child.name) if not any(fnmatch(child.name, p)
                                                for p in DEFAULT_IGNORE) else None
                walk(child, parts + (child.name,), depth + 1)
            return
        if not stat.S_ISREG(mode):
            raise ValueError("Nonregular source")
        for part in parts:
            _segment(part)
        with entry.open("rb") as stream:
            raw = stream.read(MAX_FILE_BYTES + 1)
        total += len(raw)
        if len(raw) > MAX_FILE_BYTES or total > MAX_TOTAL_BYTES:
            raise ValueError("Source bytes exceed bound")
        key = ":".join(parts)
        if not key or key in items:
            raise ValueError("Source key collision")
        items[key] = raw.decode("utf-8")

    mode = current.lstat().st_mode
    walk(current, () if stat.S_ISDIR(mode) else (current.name,), 0)
    if not items:
        raise ValueError("Empty import refused")
    return items


def bind(errors, state, source_root, selected_sources=None):
    """Trusted roots, plus optional exact selected resource source bindings."""
    sources = {} if selected_sources is None else dict(selected_sources)
    def handle(raw, context):
        try:
            source, target = parse_arguments(raw, exact=2)
            if not is_symbol_reference(target, "#"):
                raise ValueError("Invalid destination")
            if is_symbol_reference(source, "$#"):
                present, source = state.get_entry(source)
                if not present or type(source) is not str:
                    raise ValueError("Invalid source reference")
            if source in sources:
                items = collect(*sources[source])
            else:
                items = collect(source_root, source)
        except Error:
            raise
        except (OSError, ValueError):
            errors.fail("IMPORT_SOURCE", "Invalid or unreadable import source/arguments",
                        "IMPORT.CODE", cs=context)
        state.replace_tree(target, items)
        return success()
    return handle
