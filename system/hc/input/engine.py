# deps: ["HC.STATE"]
# libs: ["ERROR"]
# target: MP
"""HC.INPUT. A19-006/054. Trusted source registration, write-only gateway.

No STATE object, CS dispatcher, transport or adapter dependency.
UNLOCKED: one sample per poll; source-relative namespace.
"""

from system.lib.contracts.errors import Error


class Input:
    def __init__(self, errors, writer):
        self._errors = errors
        if not callable(writer):
            self._fail("INPUT_CONFIG", "Invalid INPUT write gateway")
        self._write = writer
        self._sources = {}
        self._sealed = False
        self._cursor = 0

    def _fail(self, code, message):
        self._errors.fail(code, message, "HC.INPUT")

    def register(self, name, reader=None):
        if self._sealed:
            self._fail("INPUT_SEALED", "INPUT registration closed")
        if (type(name) is not str or not name
                or any(c in ":$#" or c.isspace() or c == "\x00" for c in name)
                or name in self._sources
                or (reader is not None and not callable(reader))):
            self._fail("INPUT_CONFIG", "Invalid or duplicate INPUT source")
        self._sources[name] = reader

    def seal(self):
        self._sealed = True
        self._poll_names = tuple(sorted(name for name, reader
                                        in self._sources.items() if reader is not None))

    def push(self, source, relative, value):
        if not self._sealed or type(source) is not str or source not in self._sources:
            self._fail("INPUT_SOURCE", "INPUT source unavailable")
        if type(relative) is not str or not relative:
            self._fail("INPUT_ADDRESS", "Invalid sample address")
        self._write(source + ":" + relative, value)

    def step(self):
        if not self._sealed:
            self._fail("INPUT_LIFECYCLE", "INPUT not sealed")
        if not self._poll_names:
            return False
        name = self._poll_names[self._cursor]
        self._cursor = (self._cursor + 1) % len(self._poll_names)
        try:
            sample = self._sources[name]()
        except Error:
            raise
        except Exception:
            self._fail("INPUT_READ", "INPUT sample failed")
        if sample is None:
            return False
        if type(sample) not in (tuple, list) or len(sample) != 2:
            self._fail("INPUT_SAMPLE", "Invalid INPUT sample")
        self.push(name, sample[0], sample[1])
        return True
