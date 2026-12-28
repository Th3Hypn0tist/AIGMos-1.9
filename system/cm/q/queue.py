# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: MP
"""Private shared Q/QC alias queue, UNLOCKED 1.9 implementation.

Source: AIGMos_docs runtime/queue/00_Q_QC_QT_Queue_Profiles.json
and 01_Q_QC_QT_Runtime_Queue.json (locked historical contracts).
Active family applicability: developer/contracts/AIGMos_1.9_Q_QC_Queue_Applicability_Delta_v0.1.0.json.
One alias, one active slot. No parser duplication, provider invocation,
symbol expansion, credentials, STATE writes, tool dispatch or scheduler.
Only trusted worker composition may hold a job or complete it.
"""
from system.hc.cs.parser import parse_line


_TERMINAL = ("ok", "error", "cancelled", "timeout", "rejected")
_FAMILIES = ("q", "qc")


def alias_name(value):
    return (type(value) is str and bool(value)
            and all(c in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for c in value))


def command_identity(line):
    head, _ = parse_line(line)
    parts = head.split(".", 1)
    family = parts[0]
    alias = parts[1] if len(parts) == 2 else "default"
    if family not in _FAMILIES or not alias_name(alias):
        raise ValueError("Invalid Q command identity")
    return family, alias


class Job:
    """Private request envelope. Completion is bound to object identity."""
    def __init__(self, number, family, alias, line, context, profile=None, *, chat_id=None, literal=None, history_owner=None, literal_ref=None, routine_streams=None):
        self.number = number
        self.family = family
        self.alias = alias
        self.line = line
        self.context = context
        self.profile = None if profile is None else dict(profile)
        self.chat_id, self.literal = chat_id, literal
        self.history_owner = history_owner
        self.literal_ref = literal_ref
        self.routine_streams = routine_streams


class AliasQueue:
    """Single-owner synchronous queue operations, not a thread-safe worker.

    The owner retains any actor context in an opaque volatile handle.
    It must reauthorize at execution and completion. No authorization
    is established by enqueue or by a job number.
    """

    def __init__(self, aliases, capacity, history_limit, errors):
        if (type(aliases) not in (tuple, list) or "default" not in aliases
                or not all(alias_name(alias) for alias in aliases)
                or len(set(aliases)) != len(aliases)
                or type(capacity) is not int or capacity < 1
                or type(history_limit) is not int or history_limit < 1):
            errors.fail("Q_CONFIG", "Invalid alias queue configuration", "Q")
        self._errors = errors
        self._aliases = tuple(aliases)
        self._capacity = capacity
        self._history_limit = history_limit
        self._waiting = {alias: [] for alias in aliases}
        self._active = {}
        self._history = []
        self._next = 0
        self._closed = False

    def _fail(self, code):
        self._errors.fail(code, "Q queue operation rejected", "Q")

    def _require_open(self):
        if self._closed:
            self._fail("Q_CLOSED")

    def enqueue(self, line, context=None, profile=None, *, chat_id=None, literal=None, history_owner=None, literal_ref=None, routine_streams=None):
        """Keep exact raw CSi; resolve symbols only after take()."""
        self._require_open()
        try:
            family, alias = command_identity(line)
        except ValueError:
            self._fail("Q_COMMAND")
        if alias not in self._waiting:
            self._fail("Q_ALIAS")
        waiting = self._waiting[alias]
        if len(waiting) + int(alias in self._active) >= self._capacity:
            self._fail("Q_CAPACITY")
        self._next += 1
        job = Job(self._next, family, alias, line, context, profile, chat_id=chat_id, literal=literal,
                  history_owner=history_owner, literal_ref=literal_ref, routine_streams=routine_streams)
        waiting.append(job)
        return job.number

    def take(self, alias):
        """Select earliest waiting q, else FIFO. Never preempt active."""
        self._require_open()
        if alias not in self._waiting:
            self._fail("Q_ALIAS")
        waiting = self._waiting[alias]
        if alias in self._active or not waiting:
            return None
        index = 0
        for pos, job in enumerate(waiting):
            if job.family == "q":
                index = pos
                break
        job = waiting.pop(index)
        self._active[alias] = job
        return job

    def _record(self, job, status):
        # No raw prompt, actor handle, model output or reasoning in history.
        self._history.append((job.number, job.family, job.alias, status))
        if len(self._history) > self._history_limit:
            del self._history[:-self._history_limit]
        job.line = None
        job.context = None
        job.profile = None
        job.chat_id = job.literal = job.history_owner = job.literal_ref = job.routine_streams = None

    def finish(self, job, status):
        """Only the currently active private ticket can release its slot.

        The trusted worker calls this after actual terminal completion,
        including confirmed cancellation/timeout. Late replies cannot
        release the next active slot. No implicit commit or retry.
        """
        self._require_open()
        if (type(job) is not Job or status not in _TERMINAL
                or self._active.get(job.alias) is not job):
            self._fail("Q_COMPLETION")
        del self._active[job.alias]
        self._record(job, status)

    def cancel_waiting(self, number):
        self._require_open()
        if type(number) is not int:
            self._fail("Q_CANCEL")
        for waiting in self._waiting.values():
            for pos, job in enumerate(waiting):
                if job.number == number:
                    waiting.pop(pos)
                    self._record(job, "cancelled")
                    return True
        # Active cancellation must be confirmed by its actual worker.
        return False

    def history_jobs(self, target):
        """Private owner-thread snapshot of all Q jobs bound to one history."""
        return tuple(job.number for job in (*self._active.values(),
                     *(job for waiting in self._waiting.values() for job in waiting))
                     if job.family == "q" and job.history_owner == target)

    def inventory(self):
        """Safe volatile metadata for trusted authorized projection."""
        return tuple((alias, len(self._waiting[alias]),
                      self._active[alias].number if alias in self._active else None)
                     for alias in self._aliases)

    def history(self):
        return tuple(self._history)

    def close(self):
        """Owner must stop actual provider work before queue close."""
        if self._closed:
            return
        if self._active:
            self._fail("Q_ACTIVE")
        for waiting in self._waiting.values():
            while waiting:
                self._record(waiting.pop(0), "cancelled")
        self._closed = True
