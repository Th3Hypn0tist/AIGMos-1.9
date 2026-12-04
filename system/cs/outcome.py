# deps: []
# libs: ["ERROR"]
# target: MP
"""HC.CS internal execution outcome, not a public success envelope.

CSO-D01..06 / CSO-02..03. Development ABI: UNLOCKED.
Only the internal status determines success or failure.
"""

from system.lib.contracts.errors import Error


_ABSENT = object()


class Outcome:
    def __init__(self, status, value=_ABSENT, error=None):
        if status == "OK":
            if error is not None:
                raise ValueError("OK outcome cannot carry a failure")
        elif status == "ERROR":
            if value is not _ABSENT or not isinstance(error, Error):
                raise ValueError("ERROR outcome requires a shared Error")
        else:
            raise ValueError("Invalid internal outcome status")
        self._status = status
        self._value = value
        self._error = error

    @property
    def status(self):
        return self._status

    @property
    def payload_present(self):
        return self._status == "OK" and self._value is not _ABSENT

    @property
    def value(self):
        if not self.payload_present:
            raise AttributeError("Outcome has no payload")
        return self._value

    @property
    def error(self):
        return self._error

    def is_failure(self):
        return self._status == "ERROR"

    def require_success(self):
        """Stop a calling execution path without reporting Error again."""
        if self.is_failure():
            raise self._error
        return self

    def cso(self):
        """Local CSo projection; transport status mapping remains open."""
        if self.is_failure():
            return "ERROR"
        if self.payload_present:
            return self._value
        return "OK"


def success(value=_ABSENT):
    return Outcome("OK", value=value)


def failure(error):
    """Wrap an existing shared Error without a new diagnostic event."""
    return Outcome("ERROR", error=error)
