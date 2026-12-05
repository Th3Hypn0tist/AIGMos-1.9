# deps: []
# libs: []
# target: MP
"""HC.CS selected command registry. A19-011. UNLOCKED.

Only trusted composition registers executable handlers. No dynamic
import, namespace fallback, or authority from registration.
"""


class CommandRegistry:
    def __init__(self):
        self._commands = {}
        self._effects = {}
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
