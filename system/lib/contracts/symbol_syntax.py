# deps: []
# libs: []
# target: MP
"""Lexical symbol structure, without resolution, execution or authority.

The common colon-delimited structure is separate from owner-specific
segment alphabets. Physical adapter keys are not CS symbol references.
"""

ROOTS = "$#&%!@|?>"
LEGACY_REFERENCE_ROOTS = "$#&%!@|"
REFERENCE_ALPHABET = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._"


def split_reference(text, roots=ROOTS, allow_bare=False):
    """Return exact root and colon-delimited segments; never normalize."""
    if (type(text) is not str or not text or text[0] not in ROOTS
            or text[0] not in roots
            or any(c.isspace() or c == "\x00" for c in text)):
        raise ValueError("Invalid symbol reference")
    if len(text) == 1 and allow_bare:
        return text[0], ()
    parts = tuple(text[1:].split(":"))
    if not all(parts):
        raise ValueError("Invalid symbol reference")
    return text[0], parts


def is_reference_segment(part):
    """Pinned legacy CS reference alphabet, not an adapter key policy."""
    return (type(part) is str and bool(part)
            and all(c in REFERENCE_ALPHABET for c in part))


def is_symbol_reference(text, roots=LEGACY_REFERENCE_ROOTS):
    try:
        _, parts = split_reference(text, roots)
    except ValueError:
        return False
    return all(is_reference_segment(part) for part in parts)

def is_hierarchical_name(value, max_length=256, max_segment=64):
    """Colon-separated owned names, distinct from dotted document members."""
    alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-"
    return (type(value) is str and 1 <= len(value) <= max_length
            and all(0 < len(part) <= max_segment and all(c in alphabet for c in part)
                    for part in value.split(":")))
