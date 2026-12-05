# deps: []
# libs: []
# target: MP
"""Pure diagnostic buffer primitives; no buffer ownership or runtime dependencies."""


def valid_limit(limit):
    return type(limit) is int and limit >= 0


def trim(records, limit):
    """Retain newest N in the caller's own buffer; zero retains all."""
    if limit > 0 and len(records) > limit:
        del records[:-limit]


def copy_value(value):
    """Copy JSON-compatible diagnostic values, preserving tuple semantics."""
    if isinstance(value, dict):
        return {key: copy_value(item) for key, item in value.items()}
    if isinstance(value, list):
        return [copy_value(item) for item in value]
    if isinstance(value, tuple):
        return tuple(copy_value(item) for item in value)
    return value
