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
        self._sealed = False

    def register(self, name, handler, redact=None):
        if self._sealed:
            raise ValueError("Command registry sealed")
        if (type(name) is not str or not name
                or any(c.isspace() or c == "\x00" for c in name)
                or not callable(handler)
                or (redact is not None and not callable(redact))):
            raise ValueError("Invalid command registration")
        if name in self._commands:
            raise ValueError("Duplicate command")
        self._commands[name] = (handler, redact)

    def seal(self):
        self._sealed = True

    def resolve(self, name):
        if not self._sealed:
            raise ValueError("Command registry not sealed")
        return self._commands.get(name)

    def names(self):
        return tuple(sorted(self._commands))
