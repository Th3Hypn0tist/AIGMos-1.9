# deps: ["HC.CS"]
# libs: ["ERROR", "SYMBOL_SYNTAX"]
# target: MP
"""Optional EXP System Lib (A19-025..031), UNLOCKED composition ABI.

Definition providers are trusted exact lookups, not public STATE or CS
interfaces. The configured source is independent of the ? projection.
"""
from system.lib.contracts.errors import Error
from system.lib.contracts.symbol_syntax import split_reference


def valid_config(config):
    return (type(config) is dict and set(config) == {"source", "path"}
            and all(type(config[k]) is str and bool(config[k])
                    for k in ("source", "path")))


class Expressions:
    def __init__(self, config, sources, execute, authorize, canonical, errors):
        self._errors = errors
        if (not valid_config(config) or type(sources) is not dict
                or not all(callable(fn) for fn in (execute, authorize, canonical))
                or not callable(sources.get(config["source"]))):
            self._fail("EXP_CONFIG")
        try:
            self._lookup = sources[config["source"]](config["path"])
        except Error:
            raise
        except Exception:
            self._fail("EXP_CONFIG")
        if not callable(self._lookup):
            self._fail("EXP_CONFIG")
        self._execute = execute
        self._authorize = authorize
        self._canonical = canonical
        self._active = []

    def _fail(self, code):
        self._errors.fail(code, "Expression evaluation rejected", "EXP")

    def evaluate(self, address):
        try:
            split_reference(address, "?")
        except ValueError:
            self._fail("EXP_ADDRESS")
        if "?" in address[1:]:
            self._fail("EXP_ADDRESS")
        try:
            identity = self._canonical(address)
            allowed = (type(identity) is str and bool(identity)
                       and self._authorize("read", identity) is True)
        except Exception:
            allowed = False
        if not allowed:
            self._fail("AC_DENIED")
        if identity in self._active or len(self._active) >= 16:
            self._fail("EXP_RECURSION")
        self._active.append(identity)
        try:
            try:
                line = self._lookup(address[1:])
            except Error:
                raise
            except Exception:
                self._fail("EXP_SOURCE")
            if line is None:
                self._fail("EXP_MISSING")
            if (type(line) is not str or not line.strip()
                    or any(c in line for c in ("\r", "\n", "\x00"))):
                self._fail("EXP_DEFINITION")
            result = self._execute(line).require_success()
            if not result.payload_present:
                self._fail("EXP_RESULT")
            return result.value
        finally:
            self._active.pop()
