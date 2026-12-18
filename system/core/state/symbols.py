# deps: []
# libs: []
# target: BOTH
"""Opaque STATE address validation, adapted from 1.8 system/lib/symbols.py.

Dot is part of a named list identity; colon separates addressed keys.
This implementation does not evaluate expressions or build structured trees.
"""

_ROOTS = "$#&%@!|"
_SEGMENT = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._"


def validate_key(key):
    if type(key) is not str or not key:
        raise ValueError("empty STATE key")
    for segment in key.split(":"):
        if not segment or any(ch not in _SEGMENT for ch in segment):
            raise ValueError("invalid STATE key")
    return key


def validate_symbol(symbol, allow_root=False):
    if type(symbol) is not str or not symbol or symbol[0] not in _ROOTS:
        raise ValueError("invalid STATE symbol")
    if len(symbol) == 1:
        if allow_root:
            return symbol
        raise ValueError("bare STATE root")
    validate_key(symbol[1:])
    return symbol


def contains_symbol(prefix, symbol):
    """An entire root, an exact named address, or a colon-delimited child."""
    if len(prefix) == 1:
        return symbol.startswith(prefix)
    return symbol == prefix or symbol.startswith(prefix + ":")
