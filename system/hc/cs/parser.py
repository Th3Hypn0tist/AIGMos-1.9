# deps: []
# libs: []
# target: MP
"""HC.CS command head parsing. A19-011. UNLOCKED development subset.

Preserve the argument text for the owning command. Selected handlers may
opt into the bounded argv grammar below. Symbol resolution, expression
evaluation and raw structured payloads remain separate owner logic.
"""


def parse_line(line):
    if type(line) is not str or any(c in line for c in ("\n", "\r", "\x00")):
        raise ValueError("Invalid CSi")
    clean = line.strip()
    if clean.startswith(("$", "#")) and "=" in clean:
        target, value = parse_assignment(clean)
        # Assignment is syntactic sugar for the selected write command.
        # BOOT admission and AC see the same exact command identity.
        return "set", target + " =" + (" " + value if value else "")
    parts = clean.split(None, 1)
    if not parts:
        raise ValueError("Empty CSi")
    return parts[0], parts[1] if len(parts) == 2 else ""


def parse_arguments(raw, exact=None, min_args=None, max_args=None):
    """Parse an argument tail without importing shlex or evaluating data.

    Single and double quotes group literal text; adjacent fragments form
    one argument. Backslash follows the legacy POSIX shlex behavior:
    outside quotes it escapes the next character, inside double quotes
    it escapes only backslash and double quote, inside single quotes
    it is literal. No comment, shell expansion or symbol resolution.
    Callers explicitly opt in; never tokenize a raw JSON/prompt tail.
    """
    if type(raw) is not str or any(c in raw for c in ("\n", "\r", "\x00")):
        raise ValueError("Invalid arguments")
    for bound in (exact, min_args, max_args):
        if bound is not None and (type(bound) is not int or bound < 0):
            raise ValueError("Invalid argument bounds")
    if min_args is not None and max_args is not None and min_args > max_args:
        raise ValueError("Invalid argument bounds")
    args = []
    token = []
    active = False
    quote = None
    i = 0
    while i < len(raw):
        char = raw[i]
        if quote is not None:
            if char == quote:
                quote = None
            elif char == "\\" and quote == '"':
                i += 1
                if i == len(raw):
                    raise ValueError("Incomplete escape")
                escaped = raw[i]
                if escaped not in ('"', "\\"):
                    token.append("\\")
                token.append(escaped)
            else:
                token.append(char)
        elif char in ("'", '"'):
            quote = char
            active = True
        elif char == "\\":
            i += 1
            if i == len(raw):
                raise ValueError("Incomplete escape")
            token.append(raw[i])
            active = True
        elif char in (" ", "\t"):
            if active:
                args.append("".join(token))
                token = []
                active = False
        else:
            token.append(char)
            active = True
        i += 1
    if quote is not None:
        raise ValueError("Unclosed quote")
    if active:
        args.append("".join(token))
    count = len(args)
    if ((exact is not None and count != exact)
            or (min_args is not None and count < min_args)
            or (max_args is not None and count > max_args)):
        raise ValueError("Invalid argument count")
    return args


def is_symbol_reference(text, roots="$#&%!@|"):
    """Legacy reference spelling only; storage ownership is not decided here."""
    if type(text) is not str or len(text) < 2 or text[0] not in roots:
        return False
    alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._"
    return all(part and all(char in alphabet for char in part)
               for part in text[1:].split(":"))


def parse_assignment(line):
    """Split once, preserve literal RHS, do not read or write STATE."""
    if type(line) is not str or any(c in line for c in ("\n", "\r", "\x00")):
        raise ValueError("Invalid assignment")
    if "=" not in line:
        raise ValueError("Missing assignment operator")
    target, value = line.split("=", 1)
    target = target.strip()
    if not is_symbol_reference(target, "$#"):
        raise ValueError("Invalid assignment target")
    return target, value.strip()
