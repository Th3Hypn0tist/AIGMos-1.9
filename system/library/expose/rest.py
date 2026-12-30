# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: CP
"""Native REST deterministic mapping, A19-032..038. UNLOCKED.

No HTTP server, parser, raw STATE, arbitrary dispatch or route registry.
Only trusted composition constructs the narrow symbol operations and exact
POST-to-event bindings; no event name is derived from request data.
This candidate is local-only; authenticated Expose is a separate gate.
"""
import json
from system.lib.contracts.errors import Error


_SEGMENT = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.-"


def route_suffix(path):
    if type(path) is not str or not path.startswith("/rest/"):
        raise ValueError("Invalid REST path")
    parts = path[6:].split("/")
    if any(not part or part in (".", "..")
           or any(c not in _SEGMENT for c in part) for part in parts):
        raise ValueError("Invalid REST path")
    return ":".join(parts)


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON member")
        result[key] = value
    return result


def _invalid_constant(value):
    raise ValueError("Invalid JSON number")


def _json(value):
    return json.dumps(value, allow_nan=False, ensure_ascii=True,
                      separators=(",", ":")).encode("ascii")


def _decode(body):
    value = json.loads(body.decode("utf-8"), object_pairs_hook=_unique_pairs,
                       parse_constant=_invalid_constant)
    # Reject overflow to non-finite floats as well as invalid constants.
    _json(value)
    return value


def _event_bindings(post_events):
    if post_events is None:
        return {}
    if type(post_events) is not dict:
        raise ValueError("Invalid REST event bindings")
    bindings = {}
    for path, event in post_events.items():
        suffix = route_suffix(path)
        # Exact unprefixed TER event identity, not a CS expression.
        if (type(event) is not str or not event
                or any(not part or part.startswith(".") or part.endswith(".")
                       or any(c not in _SEGMENT.replace("-", "") for c in part)
                       for part in event.split(":"))):
            raise ValueError("Invalid REST event identity")
        bindings[suffix] = event
    return bindings


class Rest:
    def __init__(self, mode, read, errors, write=None, responds=None,
                 max_body_bytes=1048576, post_events=None, emit=None, *,
                 admitted_reads=None, admit_post=None, selected_reads=None):
        if (mode not in ("$", "#") or not callable(read)
                or type(max_body_bytes) is not int or max_body_bytes <= 0
                or (mode == "$" and (write is not None or responds is not None))
                or (mode == "#" and not all(callable(fn) for fn in (write, responds)))):
            raise ValueError("Invalid REST composition")
        self._post_events = _event_bindings(post_events)
        if ((mode == "$" and (post_events is not None or emit is not None or admit_post is not None))
                or (self._post_events and not (callable(emit) or callable(admit_post)))
                or (emit is not None and not callable(emit))
                or (admit_post is not None and (not callable(admit_post)
                                               or not self._post_events or emit is not None))):
            raise ValueError("Invalid REST event composition")
        # Package-selected REST is closed over its installed EXP/event surface.
        # None retains the canonical owner-configured symbol transport, not a
        # retry or alternative implementation for an unregistered package route.
        if admitted_reads is not None:
            if type(admitted_reads) not in (set, frozenset):
                raise ValueError("Invalid REST read selection")
            if mode != "#" or post_events is None:
                raise ValueError("Package REST requires explicit structured bindings")
            self._admitted_reads = frozenset(route_suffix(path) for path in admitted_reads)
        else:
            self._admitted_reads = None
        # A selected read operation has exactly one canonical item token,
        # not arbitrary suffixes, query arguments or dynamic registrations.
        if selected_reads is not None and (admitted_reads is None
                or type(selected_reads) not in (set, frozenset)
                or set(selected_reads).intersection(admitted_reads)):
            raise ValueError("Invalid selected REST read scope")
        self._selected_reads = frozenset(route_suffix(path) for path in (selected_reads or ()))
        self._emit = emit
        self._admit_post = admit_post
        self.mode = mode
        self.max_body_bytes = max_body_bytes
        self._read = read
        self._write = write
        self._responds = responds
        self._errors = errors
        self._busy = False

    def _fail(self, code, message):
        self._errors.fail(code, message, "REST")

    @staticmethod
    def _error(status, code):
        return status, _json({"ok": False, "error": {
            "code": code, "message": "REST request rejected"}})

    def reject(self, status, code):
        try:
            self._fail(code, "REST request rejected")
        except Error:
            return self._error(status, code)

    def _selected_read(self, suffix):
        base, sep, token = suffix.rpartition(":")
        return (bool(sep) and base in self._selected_reads and token.startswith("item-")
                and 4 <= len(token[5:]) <= 1024 and len(token[5:]) % 2 == 0
                and all(c in "0123456789abcdef" for c in token[5:]))

    def _read_json(self, suffix, read):
        outcome = read("?REST:" + suffix).require_success()
        if not outcome.payload_present:
            self._fail("REST_RESULT", "Response payload missing")
        return 200, _json(outcome.value)

    def handle(self, method, path, body=b"", content_type=None):
        """One synchronous request. Return HTTP status and encoded JSON.

        A successful POST without configured response is 204, no body.
        A bound POST uses its explicitly selected admission owner, or the
        existing direct-event contract when that is the selected composition.
        Failure after a completed write is not a rollback.
        """
        return self._handle(method, path, body, content_type, self._read, self._write,
                            self._emit, self._admit_post)

    def _handle(self, method, path, body, content_type, read, write, emit, admit_post):
        if self._busy:
            return self.reject(503, "REST_BUSY")
        self._busy = True
        try:
            if method not in ("GET", "POST") or (method == "POST" and self.mode != "#"):
                return self.reject(405, "REST_METHOD")
            try:
                suffix = route_suffix(path)
            except ValueError:
                return self.reject(400, "REST_PATH")
            if self._admitted_reads is not None:
                admitted = (suffix in self._admitted_reads or self._selected_read(suffix)
                            if method == "GET" else suffix in self._post_events)
                if not admitted:
                    return self.reject(404, "REST_OPERATION_NOT_REGISTERED")
            if type(body) is not bytes:
                return self.reject(400, "REST_BODY")
            if len(body) > self.max_body_bytes:
                return self.reject(413, "REST_SIZE")
            if method == "GET":
                if body:
                    return self.reject(400, "REST_BODY")
                return self._read_json(suffix, read)
            if content_type != "application/json":
                return self.reject(415, "REST_CONTENT_TYPE")
            try:
                value = _decode(body)
            except (ValueError, UnicodeError, RecursionError, OverflowError):
                return self.reject(400, "REST_JSON")
            # The response selector is a trusted exact definition-presence
            # provider, never a body-selected command or dynamic route table.
            response = self._responds("?REST:" + suffix)
            if type(response) is not bool:
                self._fail("REST_CONFIG", "Invalid response selection")
            address = "#REST:" + suffix
            event = self._post_events.get(suffix)
            if event is not None and admit_post is not None:
                # The trusted owner validates authority, resolves both target
                # and input, reserves, writes and admits the captured event.
                # False means no write and no event; never retry via emit.
                admitted = admit_post(address, event, value)
                if admitted is False:
                    return self.reject(409, "REST_RESOURCE_BUSY")
                if admitted is not True:
                    self._fail("REST_CONFIG", "Invalid reservation admission result")
            else:
                write(address, value).require_success()
                if event is not None:
                    emit(event).require_success()
            if response:
                return self._read_json(suffix, read)
            return 204, b""
        except Error as error:
            code = error.record.get("code")
            if code in ("AC_DENIED", "TER_AUTHORITY"):
                return self._error(403, "AC_DENIED")
            if code == "REST_TARGET":
                return self._error(400, "REST_TARGET")
            if code in ("STATE_CHANGED", "TER_RECEIPT_EXISTS"):
                return self._error(409, code)
            if code == "EXP_MISSING":
                return self._error(404, "REST_RESPONSE_NOT_FOUND")
            return self._error(500, "REST_EXECUTION")
        except Exception:
            return self.reject(500, "REST_EXECUTION")
        finally:
            self._busy = False


def from_cs(mode, execute_restricted, errors, execute=None, responds=None,
            max_body_bytes=1048576, post_events=None, *, admitted_reads=None, admit_post=None, selected_reads=None):
    """Trusted composition only; no raw executor is exposed to HTTP callers.

    Both command heads and roots are fixed by the mapping. JSON is encoded
    before CS receives it; the payload is never executable command text.
    A selected admit_post callback owns the reservation/write/event chain;
    it is trusted composition, not an additional HTTP operation registry.
    """
    if not callable(execute_restricted):
        raise ValueError("Restricted CS required")

    def read(address):
        return execute_restricted("get " + address)

    if mode == "$":
        if (execute is not None or responds is not None or post_events is not None
                or admitted_reads is not None or admit_post is not None or selected_reads is not None):
            raise ValueError("Read-only REST cannot receive write capability")
        return Rest(mode, read, errors, max_body_bytes=max_body_bytes)
    if mode != "#" or not callable(execute):
        raise ValueError("Structured REST requires explicit write capability")

    def write(address, value):
        return execute("set " + address + " " + _json(value).decode("ascii"))

    emit = (lambda name: execute("event.emit " + name)) if post_events is not None and admit_post is None else None
    return Rest(mode, read, errors, write, responds, max_body_bytes,
                post_events, emit, admitted_reads=admitted_reads, admit_post=admit_post,
                selected_reads=selected_reads)


def _valid_credential(credential):
    # Candidate IAM session transport grammar, opaque to REST.
    return (type(credential) is str and 0 < len(credential) <= 1024
            and all(c in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_" for c in credential))


class AuthenticatedRest(Rest):
    """Same REST mapping, live IAM admission, scoped CS ingress.

    The credential belongs only to the current call; no stored actor,
    alternate identity lookup, fallback credential or policy cache.
    Every actual CS execution rechecks IAM and AC independently. A selected
    reservation callback must authorize target and input before disclosure of
    BUSY and retain the requesting actor in the existing TER admission.
    """

    def __init__(self, mode, execute_restricted, errors, authenticated,
                 execute=None, responds=None, max_body_bytes=1048576, post_events=None, *,
                 admitted_reads=None, admit_post=None):
        if not callable(authenticated) or not callable(execute_restricted):
            raise ValueError("Authenticated REST requires explicit ingress")
        if (mode == "$" and execute is not None
                or mode == "#" and not callable(execute)):
            raise ValueError("Invalid authenticated write capability")
        self._authenticated = authenticated
        self._restricted_ingress = execute_restricted
        self._ingress = execute
        # The inherited public unauthenticated route must never receive
        # an executable read/write capability.
        super().__init__(mode, self._unavailable, errors,
                         self._unavailable if mode == "#" else None,
                         responds, max_body_bytes, post_events,
                         self._unavailable if post_events is not None and admit_post is None else None,
                         admitted_reads=admitted_reads,
                         admit_post=self._unavailable if admit_post is not None else None)
        if admit_post is not None and not callable(admit_post):
            raise ValueError("Invalid authenticated REST reservation admission")
        self._authenticated_admit = admit_post

    def _unavailable(self, *args):
        self._fail("AC_DENIED", "Access denied")

    def handle(self, method, path, body=b"", content_type=None, credential=None):
        try:
            allowed = (_valid_credential(credential)
                       and self._authenticated(credential) is True)
        except Exception:
            allowed = False
        if not allowed:
            return self.reject(401, "REST_AUTH")

        def read(address):
            return self._restricted_ingress("get " + address, credential)

        def write(address, value):
            return self._ingress("set " + address + " " +
                                 _json(value).decode("ascii"), credential)

        def emit(event):
            return self._ingress("event.emit " + event, credential)

        def admit(address, event, value):
            return self._authenticated_admit(address, event, value, credential)

        return self._handle(method, path, body, content_type, read,
                            write if self.mode == "#" else None,
                            emit if self.mode == "#" and self._authenticated_admit is None else None,
                            admit if self._authenticated_admit is not None else None)
