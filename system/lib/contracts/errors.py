# deps: []
# libs: []
# target: MP
"""Shared, boot-safe Error System Lib.

Contract references: ERROR-01..06, BOOT-01..04.
Development ABI: UNLOCKED. No CS, AC or transport import.
Callers supply safe diagnostic text and already-redacted context.
"""


class Error(Exception):
    """Hard failure of the originating execution; re-raise unchanged."""

    def __init__(self, record):
        self.record = record
        Exception.__init__(self, record["code"], record["message"])


class ErrorSystem:
    """Instance-owned volatile Error Buffer and failure entrypoint."""

    def __init__(self, limit=0, failed_cs_sink=None):
        self._records = []
        self._limit = 0
        self._failed_cs_sink = None
        self.configure(limit)
        self.bind_failed_cs_sink(failed_cs_sink)

    def configure(self, limit):
        """Zero retains all records; positive limit retains newest N."""
        if type(limit) is not int or limit < 0:
            self.fail("ERROR_CONFIG", "Invalid Error Buffer limit", "ERROR")
        self._limit = limit
        self._trim()

    def bind_failed_cs_sink(self, sink):
        if sink is not None and not callable(sink):
            self.fail("ERROR_CONFIG", "Invalid failure trace sink", "ERROR")
        self._failed_cs_sink = sink

    def _trim(self):
        if self._limit > 0 and len(self._records) > self._limit:
            del self._records[:-self._limit]

    def snapshot(self):
        return [_copy_record(record) for record in self._records]

    def fail(self, code, message, source, cs=None, actor=None):
        """Record one new failure and raise it. Never return success.

        cs is supplied only for a real invocation and must contain safe
        command, parameters and invocation_id. actor is supplied by the
        caller only when AC is active and identity is available.
        The sink must deduplicate by invocation_id, not command text.
        """
        record = {"code": code, "message": message, "source": source}
        if actor is not None:
            record["ac"] = _copy_record(actor)
        if cs is not None:
            record["cs"] = _copy_record(cs)
            record["trace_status"] = "pending"
        failure = Error(record)
        self._records.append(record)
        self._trim()
        if cs is not None:
            if self._failed_cs_sink is None:
                record["trace_status"] = "unbound"
            else:
                try:
                    self._failed_cs_sink(_copy_record(cs), _copy_record(actor))
                    record["trace_status"] = "recorded"
                except Exception:
                    # Preserve the originating failure; do not recurse or
                    # copy potentially sensitive sink exception messages.
                    record["trace_status"] = "failed"
        raise failure


def _copy_record(value):
    """Copy JSON-compatible diagnostic values without external libraries."""
    if isinstance(value, dict):
        return {key: _copy_record(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_copy_record(item) for item in value]
    if isinstance(value, tuple):
        return tuple(_copy_record(item) for item in value)
    return value
