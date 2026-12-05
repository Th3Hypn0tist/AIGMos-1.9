# deps: []
# libs: []
# target: MP
"""HC.CS command head parsing. A19-011. UNLOCKED development subset.

Preserve the argument text for the owning command. Symbol operations,
quoted arguments and expression evaluation remain separate owner logic.
"""


def parse_line(line):
    if type(line) is not str or any(c in line for c in ("\n", "\r", "\x00")):
        raise ValueError("Invalid CSi")
    parts = line.strip().split(None, 1)
    if not parts:
        raise ValueError("Empty CSi")
    return parts[0], parts[1] if len(parts) == 2 else ""
