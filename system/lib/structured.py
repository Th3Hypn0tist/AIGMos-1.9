# deps: []
# libs: []
# target: CP
"""Shared bounded strict JSON schema subset (Q-03 / T-01 / T-02).

Unsupported schema keywords fail closed before inference. This is not a
general JSON Schema implementation. No coercion, repair or extraction
from Markdown. Domain ID/evidence validation is separate.
"""
import json
import math


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON member")
        result[key] = value
    return result


def _constant(value):
    raise ValueError("Non-finite JSON number")


def encode(value):
    return json.dumps(value, ensure_ascii=True, allow_nan=False,
                      sort_keys=True, separators=(",", ":"))


def decode(raw, limit=4194304):
    if type(raw) is not str or len(raw.encode("utf-8")) > limit:
        raise ValueError("Invalid QC JSON payload")
    result = json.loads(raw, object_pairs_hook=_unique, parse_constant=_constant)
    _json_value(result)
    return result


def _json_value(value, depth=0):
    if depth > 64:
        raise ValueError("JSON depth exceeded")
    t = type(value)
    if t in (str, bool, int) or value is None:
        return
    if t is float and math.isfinite(value):
        return
    if t is list:
        for item in value:
            _json_value(item, depth + 1)
    elif t is dict and all(type(k) is str for k in value):
        for item in value.values():
            _json_value(item, depth + 1)
    else:
        raise ValueError("Invalid JSON value")


def _equal(left, right):
    if type(left) in (int, float) and type(right) in (int, float):
        return left == right
    if type(left) is not type(right):
        return False
    if type(left) is list:
        return len(left) == len(right) and all(_equal(a, b) for a, b in zip(left, right))
    if type(left) is dict:
        return left.keys() == right.keys() and all(_equal(left[k], right[k]) for k in left)
    return left == right


_TYPES = {"object": dict, "array": list, "string": str,
          "boolean": bool, "integer": int, "number": (int, float),
          "null": type(None)}
_KEYS = {"object": {"properties", "required", "additionalProperties"},
         "array": {"items", "minItems", "maxItems", "uniqueItems"},
         "string": {"minLength", "maxLength"},
         "number": {"minimum", "maximum"},
         "integer": {"minimum", "maximum"}}


def check_schema(schema, depth=0):
    if depth > 32 or type(schema) is not dict:
        raise ValueError("Invalid schema")
    kind = schema.get("type")
    if type(kind) is not str or kind not in _TYPES:
        raise ValueError("Unsupported schema type")
    if not set(schema).issubset({"type", "enum", "const"} | _KEYS.get(kind, set())):
        raise ValueError("Unsupported schema keyword")
    if "enum" in schema:
        values = schema["enum"]
        if type(values) is not list or not values:
            raise ValueError("Invalid enum")
        _json_value(values)
    if "const" in schema:
        _json_value(schema["const"])
    if kind == "object":
        props = schema.get("properties", {})
        required = schema.get("required", [])
        if (type(props) is not dict or any(type(k) is not str for k in props)
                or type(required) is not list or any(type(k) is not str for k in required)
                or len(set(required)) != len(required)
                or not set(required).issubset(props)
                or type(schema.get("additionalProperties", True)) is not bool):
            raise ValueError("Invalid object schema")
        for sub in props.values():
            check_schema(sub, depth + 1)
    elif kind == "array":
        if "items" not in schema or type(schema.get("uniqueItems", False)) is not bool:
            raise ValueError("Invalid array schema")
        check_schema(schema["items"], depth + 1)
    for lower, upper in (("minItems", "maxItems"), ("minLength", "maxLength"),
                         ("minimum", "maximum")):
        for key in (lower, upper):
            if key in schema:
                n = schema[key]
                if key in ("minimum", "maximum"):
                    if type(n) not in (int, float) or (type(n) is float and not math.isfinite(n)):
                        raise ValueError("Invalid numeric bound")
                elif type(n) is not int or n < 0:
                    raise ValueError("Invalid length bound")
        if lower in schema and upper in schema and schema[lower] > schema[upper]:
            raise ValueError("Inconsistent bounds")


def validate(schema, value):
    check_schema(schema)
    _json_value(value)

    def visit(s, v):
        kind = s["type"]
        expected = _TYPES[kind]
        if (type(v) not in expected if type(expected) is tuple else type(v) is not expected):
            raise ValueError("QC result type mismatch")
        if "enum" in s and not any(_equal(v, item) for item in s["enum"]):
            raise ValueError("QC result enum mismatch")
        if "const" in s and not _equal(v, s["const"]):
            raise ValueError("QC result const mismatch")
        if kind == "object":
            props = s.get("properties", {})
            if not set(s.get("required", [])).issubset(v):
                raise ValueError("Required property missing")
            if not s.get("additionalProperties", True) and not set(v).issubset(props):
                raise ValueError("Unexpected property")
            for key, sub in props.items():
                if key in v:
                    visit(sub, v[key])
        elif kind == "array":
            if len(v) < s.get("minItems", 0) or len(v) > s.get("maxItems", len(v)):
                raise ValueError("Array length mismatch")
            if s.get("uniqueItems", False):
                # Bound quadratic semantic comparison explicitly.
                if len(v) > 1024:
                    raise ValueError("Unique array bound exceeded")
                if any(_equal(item, prior) for i, item in enumerate(v) for prior in v[:i]):
                    raise ValueError("Duplicate array item")
            for item in v:
                visit(s["items"], item)
        elif kind == "string":
            if len(v) < s.get("minLength", 0) or len(v) > s.get("maxLength", len(v)):
                raise ValueError("String length mismatch")
        elif kind in ("integer", "number"):
            if v < s.get("minimum", v) or v > s.get("maximum", v):
                raise ValueError("Numeric bound mismatch")
    visit(schema, value)
    return value
