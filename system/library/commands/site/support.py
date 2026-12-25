# deps: []
# libs: []
# target: CP
"""Bounded local #SITE text selection; no second hierarchy or file routing."""
import re

_MAX_ENTRIES = 512
_MAX_DEPTH = 32
_MAX_TEMPLATE_BYTES = 65536
_MAX_TOTAL_BYTES = 4 * 1024 * 1024
_PART = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*\Z")


def symbol(path):
    if type(path) is not str or len(path) > 1024 or not path.endswith(".tmpl"):
        raise ValueError("Invalid template path")
    parts = path[:-5].split("/")
    if len(parts) > _MAX_DEPTH or not all(_PART.fullmatch(part) for part in parts):
        raise ValueError("Invalid template path")
    return "#SITE:" + ":".join(parts) + ".tmpl"


def text(value):
    if (type(value) is not str or not value
            or len(value.encode("utf-8")) > _MAX_TEMPLATE_BYTES):
        raise ValueError("Invalid bounded template text")
    return value


def selected(state):
    """Read only the selected #SITE mount via existing STATE operations."""
    templates = {}
    visited = 0
    total = 0

    def walk(address, parts):
        nonlocal visited, total
        children = state.list_entries(address)
        for name in children:
            visited += 1
            if visited > _MAX_ENTRIES or len(parts) >= _MAX_DEPTH:
                raise ValueError("Selected site exceeds bounds")
            child = address + ":" + name
            if name.endswith(".tmpl"):
                path = "/".join(parts + (name,))
                if symbol(path) != child or state.list_entries(child):
                    raise ValueError("Invalid template entry")
                present, raw = state.get_entry(child)
                if not present:
                    raise ValueError("Missing selected template")
                raw = text(raw)
                total += len(raw.encode("utf-8"))
                if total > _MAX_TOTAL_BYTES:
                    raise ValueError("Selected site exceeds byte bound")
                templates[path] = raw
            else:
                if not _PART.fullmatch(name) or state.get_entry(child)[0]:
                    raise ValueError("Invalid template directory")
                walk(child, parts + (name,))

    walk("#SITE", ())
    return templates


def candidate(state, path):
    symbol(path)
    templates = selected(state)
    present, raw = state.get_entry("$studio:draft")
    if not present:
        raise ValueError("Missing Studio draft")
    templates[path] = text(raw)
    entries = {"/".join(parts[:i]) for name in templates
               for parts in (name.split("/"),) for i in range(1, len(parts)+1)}
    if (len(entries) > _MAX_ENTRIES
            or sum(len(raw.encode("utf-8")) for raw in templates.values()) > _MAX_TOTAL_BYTES):
        raise ValueError("Selected site exceeds bounds")
    return templates
