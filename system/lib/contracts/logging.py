# deps: []
# libs: []
# target: MP
"""Shared Log Buffer; no CS, AC or transport import.

UNLOCKED development ABI. Capture at execution completion. Callers must
supply redacted, JSON-compatible context and unique invocation IDs.
"""


class LogSystem:
    def __init__(self, mode="off", limit=0, ac_active=False):
        self._records = []
        self.configure(mode, limit, ac_active)

    def configure(self, mode, limit, ac_active=False):
        if mode not in ("off", "cs", "ac"):
            raise ValueError("Invalid logging mode")
        if type(limit) is not int or limit < 0:
            raise ValueError("Invalid Log Buffer limit")
        if type(ac_active) is not bool:
            raise ValueError("Invalid AC state")
        if mode == "ac" and not ac_active:
            raise ValueError("AC logging requires active AccessCore")
        self._mode = mode
        self._limit = limit
        self._trim()

    def _trim(self):
        if self._limit > 0 and len(self._records) > self._limit:
            del self._records[:-self._limit]

    def snapshot(self):
        return _copy(self._records)

    def record_success(self, cs, actor=None):
        """Called once on successful CS completion, not at entry."""
        if self._mode != "off":
            self._record(cs, actor, "OK")

    def record_failure(self, cs, actor=None):
        """Mandatory ErrorSystem failed_cs_sink, including mode off."""
        self._record(cs, actor, "ERROR")

    def _record(self, cs, actor, status):
        invocation_id = cs["invocation_id"]
        if type(invocation_id) not in (str, int) or invocation_id == "":
            raise ValueError("Invalid CS invocation identity")
        record = {
            "invocation_id": invocation_id,
            "command": _copy(cs["command"]),
            "parameters": _copy(cs["parameters"]),
            "status": status,
        }
        if self._mode == "ac" and actor is not None:
            record["ac"] = _copy(actor)
        for index in range(len(self._records) - 1, -1, -1):
            previous = self._records[index]
            if previous["invocation_id"] == invocation_id:
                # A recorded failure cannot be downgraded to success.
                if previous["status"] == "OK" and status == "ERROR":
                    previous["status"] = "ERROR"
                    if "ac" in record:
                        previous["ac"] = record["ac"]
                return
        self._records.append(record)
        self._trim()


def _copy(value):
    if isinstance(value, dict):
        return {key: _copy(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_copy(item) for item in value]
    if isinstance(value, tuple):
        return tuple(_copy(item) for item in value)
    return value
