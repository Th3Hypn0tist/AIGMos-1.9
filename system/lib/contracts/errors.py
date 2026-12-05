# deps: []
# libs: ["DIAGNOSTIC_BUFFER"]
# target: MP
"""Shared, boot-safe Error System Lib.

Contract references: ERROR-01..06, BOOT-01..04.
Development ABI: UNLOCKED. No CS, AC or transport import.
Callers supply safe diagnostic text and already-redacted context.
"""


from system.lib.contracts.diagnostic_buffer import copy_value as _copy_record, trim, valid_limit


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
        self._cs_scope = None
        self._actor_source = None
        self.configure(limit)
        self.bind_failed_cs_sink(failed_cs_sink)

    def configure(self, limit):
        """Zero retains all records; positive limit retains newest N."""
        if not valid_limit(limit):
            self.fail("ERROR_CONFIG", "Invalid Error Buffer limit", "ERROR")
        self._limit = limit
        self._trim()

    def bind_failed_cs_sink(self, sink):
        if sink is not None and not callable(sink):
            self.fail("ERROR_CONFIG", "Invalid failure trace sink", "ERROR")
        self._failed_cs_sink = sink

    def bind_actor_source(self, source):
        """Trusted composition binds a diagnostic identity source, not a grant."""
        if source is not None and not callable(source):
            self.fail("ERROR_CONFIG", "Invalid diagnostic identity source", "ERROR")
        self._actor_source = source

    def _read_actor(self):
        if self._actor_source is None:
            return None
        try:
            return _copy_record(self._actor_source())
        except Exception:
            # Diagnostic attribution must not replace the originating error.
            return None

    def begin_cs(self, context):
        """Private synchronous invocation scope, including nested CS."""
        previous = self._cs_scope
        self._cs_scope = (context, self._read_actor())
        return previous

    def end_cs(self, previous):
        self._cs_scope = previous

    def current_actor(self):
        return None if self._cs_scope is None else _copy_record(self._cs_scope[1])

    def _trim(self):
        trim(self._records, self._limit)

    def snapshot(self):
        return _copy_record(self._records)

    def fail(self, code, message, source, cs=None, actor=None):
        """Record one new failure and raise it. Never return success.

        cs is supplied only for a real invocation and must contain safe
        command, parameters and invocation_id. actor is supplied by the
        caller only when AC is active and identity is available.
        The sink must deduplicate by invocation_id, not command text.
        """
        # A lower-layer failure within an actual synchronous CS invocation
        # inherits its safe context. No scope means no fabricated CS.
        if self._cs_scope is not None:
            context, scoped_actor = self._cs_scope
            if cs is None:
                cs = context
            if scoped_actor is not None:
                actor = scoped_actor
        elif actor is None:
            actor = self._read_actor()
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

