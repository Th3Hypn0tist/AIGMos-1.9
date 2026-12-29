# deps: []
# libs: []
# target: CP
"""Bounded local #SITE text selection; no second hierarchy or file routing."""
import re
import json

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


def selected(state, root="#SITE"):
    """Read only the selected SITE subtree via existing STATE operations."""
    if root != "#SITE" and (type(root) is not str or not root.startswith("#SITE:")
            or not _PART.fullmatch(root[len("#SITE:"):])):
        raise ValueError("Invalid SITE target")
    templates = {}
    visited = 0
    total = 0

    # Guarded STATE exposes an all-or-denied variant for validators.
    # The unguarded local operator has the complete tree already.
    listing = getattr(state, "list_entries_complete", state.list_entries)

    def walk(address, parts):
        nonlocal visited, total
        children = listing(address)
        for name in children:
            visited += 1
            if visited > _MAX_ENTRIES or len(parts) >= _MAX_DEPTH:
                raise ValueError("Selected site exceeds bounds")
            child = address + ":" + name
            if name.endswith(".tmpl"):
                path = "/".join(parts + (name,))
                if root + symbol(path)[len("#SITE"):] != child or listing(child):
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

    walk(root, ())
    return templates


def draft_symbol(path):
    """One persistent draft per selected template, never a shared fallback."""
    return "$studio:drafts:" + symbol(path)[len("#SITE:"):]


def candidate(state, path):
    present, raw = state.get_entry(draft_symbol(path))
    if not present:
        raise ValueError("Missing Studio draft")
    return candidate_text(state, path, raw)


def candidate_text(state, path, raw):
    symbol(path)
    templates = selected(state)
    templates[path] = text(raw)
    entries = {"/".join(parts[:i]) for name in templates
               for parts in (name.split("/"),) for i in range(1, len(parts)+1)}
    if (len(entries) > _MAX_ENTRIES
            or sum(len(raw.encode("utf-8")) for raw in templates.values()) > _MAX_TOTAL_BYTES):
        raise ValueError("Selected site exceeds bounds")
    return templates


def request(raw):
    """Exact source request, with no executable command interpolation."""
    if len(raw.encode("utf-8")) > 512 * 1024:
        raise ValueError("Layout request too large")

    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate layout request member")
            result[key] = value
        return result

    value = json.loads(raw, object_pairs_hook=unique)
    if type(value) is not dict or set(value) != {"path", "raw"}:
        raise ValueError("Invalid source request")
    symbol(value["path"])
    text(value["raw"])
    return value["path"], value["raw"]


def validate_draft(errors, state, project, ref, value, context):
    """Ordinary set owns persistence; validate the selected layout draft first."""
    prefix = "$studio:drafts"
    if ref == prefix or ref.startswith(prefix + ":"):
        try:
            if not ref.startswith(prefix + ":"):
                raise ValueError("Select an exact draft template")
            path = ref[len(prefix) + 1:].replace(":", "/")
            if draft_symbol(path) != ref:
                raise ValueError("Invalid draft reference")
            project(candidate_text(state, path, value))
        except (ValueError, RecursionError):
            errors.fail("SITE_DEFINITION", "Studio draft rejected", "SITE", cs=context)
    return value
