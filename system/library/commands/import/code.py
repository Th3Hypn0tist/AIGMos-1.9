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


def _protected_paths(roots):
    """Protected configuration identities, independent of import aliases."""
    blocked = set()
    for root in roots:
        base = Path(root).resolve()
        for name in ("config", "config.json"):
            path = base / name
            blocked.add(path)
            # ConfigLoader may resolve a link; do not make that target
            # readable merely by addressing it through another path.
            blocked.add(path.resolve())
    return blocked


def _check_source(path, blocked):
    if any(path == protected or protected in path.parents
           for protected in blocked):
        raise ValueError("Protected configuration source")


def collect(root, source, protected_roots=()):
    """Read/validate the entire candidate before requesting any mutation."""
    root = Path(root).resolve()
    blocked = _protected_paths((root,) + tuple(protected_roots))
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
        _check_source(current, blocked)
        if current.is_symlink():
            raise ValueError("Symlink source")
    items = {}
    total = 0
    visited = 0

    def walk(entry, parts, depth):
        nonlocal total, visited
        _check_source(entry, blocked)
        visited += 1
        if visited > MAX_ENTRIES or depth > MAX_DEPTH:
            raise ValueError("Source tree exceeds bound")
        if any(fnmatch(entry.name, pattern) for pattern in DEFAULT_IGNORE):
            return
        metadata = entry.lstat()
        mode = metadata.st_mode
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
        # A hard link can expose a protected inode under an allowed name.
        # Fail closed without enumerating or reading protected files.
        if metadata.st_nlink != 1:
            raise ValueError("Multiply linked source")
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


def bind(errors, state, source_root, selected_sources=None, protected_roots=()):
    """Trusted roots, plus optional exact selected resource source bindings."""
    sources = {} if selected_sources is None else dict(selected_sources)
    # Every route (literal, symbol and selected alias) shares the same
    # installation/checkout protection. Aliases grant no config exception.
    roots = (source_root,) + tuple(protected_roots) + tuple(
        root for root, _ in sources.values())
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
                selected_root, selected_path = sources[source]
                items = collect(selected_root, selected_path, roots)
            else:
                items = collect(source_root, source, roots)
        except Error:
            raise
        except (OSError, ValueError, RuntimeError):
            errors.fail("IMPORT_SOURCE", "Invalid or unreadable import source/arguments",
                        "IMPORT.CODE", cs=context)
        state.replace_tree(target, items)
        return success()
    return handle
