# deps: []
# libs: []
# target: MP
"""HC.CS selected command registry. A19-011. UNLOCKED.

Only trusted composition registers executable handlers. No dynamic
import, namespace fallback, or authority from registration.
"""


def command_name_from_source(path):
    """Derive exact identity from a trusted installation-relative path.

    No filesystem access, discovery or import. The selected builder
    supplies actual validated source paths and trusted handler bindings.
    """
    if type(path) is not str:
        raise ValueError("Invalid command source")
    system_root = "/system/library/commands/"
    user_root = "/library/commands/"
    if path.startswith(system_root):
        relative = path[len(system_root):]
        user = False
    elif path.startswith(user_root):
        relative = path[len(user_root):]
        user = True
    else:
        raise ValueError("Invalid command source root")
    if not relative.endswith(".py"):
        raise ValueError("Invalid command source suffix")
    parts = relative[:-3].split("/")
    # An explicitly selected package initializer is the package command.
    # Root initializers remain non-executable; no import or scanning occurs.
    if len(parts) > 1 and parts[-1] == "__init__":
        parts.pop()
    letters = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_"
    for part in parts:
        if (not part or part == "__init__" or part[0] not in letters
                or any(c not in letters + "0123456789" for c in part)):
            raise ValueError("Invalid command source segment")
    if not user and parts[0] == "u":
        raise ValueError("Reserved command namespace")
    return ("u." if user else "") + ".".join(parts)


class CommandRegistry:
    def __init__(self):
        self._commands = {}
        self._effects = {}
        self._sources = {}
        self._sealed = False

    def register(self, name, handler, redact=None, effect="unclassified"):
        if self._sealed:
            raise ValueError("Command registry sealed")
        if (type(name) is not str or not name
                or any(c.isspace() or c == "\x00" for c in name)
                or not callable(handler)
                or (redact is not None and not callable(redact))
                or effect not in ("unclassified", "read", "compute", "result", "write", "control")):
            raise ValueError("Invalid command registration")
        if name in self._commands:
            raise ValueError("Duplicate command")
        self._commands[name] = (handler, redact)
        self._effects[name] = effect

    def register_source(self, path, handler, redact=None, effect="unclassified"):
        """Selected, explicitly bound source only; never load source here."""
        name = command_name_from_source(path)
        self.register(name, handler, redact=redact, effect=effect)
        self._sources[name] = path
        return name

    def source_path(self, name):
        """Trusted composition metadata; not an authorized help projection."""
        if not self._sealed:
            raise ValueError("Command registry not sealed")
        return self._sources.get(name)

    def seal(self):
        self._sealed = True

    def resolve(self, name):
        if not self._sealed:
            raise ValueError("Command registry not sealed")
        return self._commands.get(name)

    def resolve_execution(self, name, context):
        definition = self.resolve(name)
        if definition is None:
            return None
        return definition[0], definition[1], self.effect(name)

    def effect(self, name):
        """Explicit trusted effect declaration; unknown is not read-only."""
        if not self._sealed:
            raise ValueError("Command registry not sealed")
        return self._effects.get(name)

    def names(self):
        return tuple(sorted(self._commands))
