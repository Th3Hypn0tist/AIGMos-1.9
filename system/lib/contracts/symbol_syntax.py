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
ENTITY_NAMESPACES = ("#BOT", "#MM")


def entity_instance_parts(value):
    """Exact one- or two-component entity identity, without a mount or leaf."""
    if type(value) is not str:
        return ()
    parts = tuple(value.split("."))
    alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-"
    if not (1 <= len(parts) <= 2 and all(parts)
            and all(all(c in alphabet for c in part) for part in parts)):
        return ()
    return parts


def bot_identity(value):
    """BOT policy on top of shared entity syntax; never an authority grant."""
    parts = entity_instance_parts(value)
    return (bool(parts) and all(len(part) <= 64 for part in parts)
            and parts[-1].casefold() not in ("system", "q", "sm"))


def bot_root(value):
    return (type(value) is str and value.startswith("#BOT.")
            and bot_identity(value[5:]))


def reference_owner(address):
    """Owner selection, not mount resolution or an authorization decision."""
    if address.startswith("&"):
        return "&"
    head = address.split(":", 1)[0]
    for namespace in ENTITY_NAMESPACES:
        if head.startswith(namespace + "."):
            return namespace
    return head


def child_reference(address, child):
    """Join a logical navigation root and one child without normalizing dots."""
    return address + ("" if address in ("$", "#", "&") else ":") + child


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

def editor_reference(address):
    """Bounded concrete symbol projection; includes read-only library names."""
    return (type(address) is str and 2 <= len(address) <= 512 and address[0] in "#$&"
            and all(part and all(c in REFERENCE_ALPHABET + "-" for c in part)
                    for part in address[1:].split(":")))


def scope_contains(scope, address):
    """Exact root or named editor scope, not an authority grant."""
    if not editor_reference(address):
        return False
    if scope in ("#", "$", "&"):
        return address.startswith(scope)
    if not editor_reference(scope):
        return False
    separator = "." if scope.startswith("&") else ":"
    return address == scope or address.startswith(scope + separator)


def prompt_editor_target(address):
    """User prompt leaf selected by the dedicated #P editor, never a grant."""
    return (is_symbol_reference(address, "#") and len(address) <= 256
            and address.startswith("#P:")
            and address.split(":", 2)[1].split(".", 1)[0].casefold() != "system")


def generic_data_target(address):
    """Generic editor may not replace specialized definition owners.
    
    This is selection policy, not write authority. Native publication and
    adapter admission still execute independently at the actual target.
    """
    if not is_symbol_reference(address, "$#&") or len(address) > 256:
        return False
    head = reference_owner(address).casefold()
    if address.startswith("#"):
        if address == "#BOT:SM" or address.startswith("#BOT:SM:"):
            return True
        protected = ("#bot", "#chat", "#role", "#roles", "#t", "#mcp", "#p", "#site",
                     "#setups", "#system", "#config", "#iam", "#ac", "#r", "#mm", "#rest")
        return not any(head == root or head.startswith(root + ".") for root in protected)
    if address.startswith("$"):
        protected = ("$q", "$sqlite", "$mem", "$studio", "$definition_editor", "$system")
        return (not any(head == root or head.startswith(root + ".") for root in protected)
                and address.split(":")[-1].casefold() not in ("model", "input"))
    return not (address.casefold() == "&mm" or address.casefold().startswith("&mm."))


def is_hierarchical_name(value, max_length=256, max_segment=64):
    """Colon-separated owned names, distinct from dotted document members."""
    alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-"
    return (type(value) is str and 1 <= len(value) <= max_length
            and all(0 < len(part) <= max_segment and all(c in alphabet for c in part)
                    for part in value.split(":")))


SYSTEM_PROMPT_ROOTS = ("#P:system:bot:systemp", "#P:bot:systemp")


def prompt_collection(value):
    """A named logical collection; never a wildcard or a physical path."""
    if (type(value) is not str or value[:1] not in ("#", "$")
            or not is_hierarchical_name(value[1:])):
        raise ValueError("Invalid system prompt collection")
    return value


def system_prompt_roots(collection=None):
    if collection is None:
        return SYSTEM_PROMPT_ROOTS
    return tuple(dict.fromkeys((*SYSTEM_PROMPT_ROOTS, prompt_collection(collection))))


def system_prompt_reference(value, collection=None):
    """Only exact leaves of the built-in or explicitly selected collection."""
    if value == "":
        return value
    if type(value) is str:
        for root in system_prompt_roots(collection):
            if value.startswith(root + ":"):
                name = value[len(root) + 1:]
                if is_hierarchical_name(name) and (root[0] != "$" or ":" not in name):
                    return value
    raise ValueError("Unselected system prompt")
