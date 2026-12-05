# deps: []
# libs: []
# target: CP
"""Shared inert classifier definition, based on KE list_definitions."""
import json

MAX_ITEMS = 256
FIELDS = ("aliases", "include", "exclude", "positive_examples", "negative_examples")

def _text(value, limit):
    if (type(value) is not str or not value.strip()
            or len(value) > limit or "\x00" in value):
        raise ValueError("Invalid System1 definition text")
    return value


def _wire(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode("utf-8")


def normalize(definition):
    if type(definition) is not dict or set(definition) != {"name", "items"}:
        raise ValueError("Invalid System1 definition")
    name = _text(definition["name"], 256)
    items = definition["items"]
    if type(items) is not list or len(items) > MAX_ITEMS:
        raise ValueError("Invalid System1 items")
    rows, seen = [], set()
    for item in items:
        if (type(item) is not dict or not {"id", "name", "definition"}.issubset(item)
                or not set(item).issubset({"id", "name", "definition"} | set(FIELDS))):
            raise ValueError("Invalid System1 item")
        ident = _text(item["id"], 512)
        if ident != ident.strip() or any(ord(c) < 32 for c in ident) or ident in seen:
            raise ValueError("Invalid System1 item identity")
        seen.add(ident)
        row = {"id": ident, "name": _text(item["name"], 256),
               "definition": _text(item["definition"], 1600)}
        for field in FIELDS:
            seq = item.get(field, [])
            if type(seq) is not list or len(seq) > 12:
                raise ValueError("Invalid System1 criteria")
            row[field] = [_text(value, 512) for value in seq]
        rows.append(row)
    result = {"name": name, "items": rows}
    if len(_wire(result)) > 131072:
        raise ValueError("System1 definition exceeds bound")
    return result


