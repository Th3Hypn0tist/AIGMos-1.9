# deps: ["HC.CS"]
# libs: ["ERROR", "SYMBOL_SYNTAX"]
# target: MP
"""Cooperative TER, once-mode development ABI. UNLOCKED."""
from system.lib.contracts.errors import Error
from system.hc.cs.parser import parse_line, valid_receipt_id
from system.hc.cs.outcome import PendingOutcome, success, failure
from system.lib.contracts.symbol_syntax import split_reference, is_reference_segment


# Legacy trigger fields are not trigger definition names.
_TRIGGER_FIELDS = ("state", "pulse")


def _valid_name(root, name):
    """TER's private, unprefixed definition keys; no normalization."""
    if type(name) is not str:
        return False
    try:
        _, parts = split_reference(root + name, root)
    except ValueError:
        return False
    if not all(is_reference_segment(part) for part in parts):
        return False
    if root in ("!", "@") and any(part.startswith(".") or part.endswith(".")
                                   for part in parts):
        return False
    return root != "!" or parts[-1] not in _TRIGGER_FIELDS


class TER:
    def __init__(self, errors, execute, event_capacity, runner_capacity, validate_command,
                 execution_context=None, *, validate_reserved_command=None):
        self.errors = errors
        self.execute = execute
        self.validate_command = validate_command
        self._context = execution_context
        self._validate_reserved_command = validate_reserved_command
        if validate_reserved_command is not None and not callable(validate_reserved_command):
            self.fail("TER_CONFIG")
        if execution_context is not None and not all(callable(getattr(execution_context, n, None))
                for n in ("current", "trigger", "authorize", "execute")):
            self.fail("TER_CONTEXT")
        self._trigger_actors = {}
        if any(type(n) is not int or n < 1 for n in (event_capacity, runner_capacity)):
            self.fail("TER_CONFIG")
        self.event_capacity = event_capacity
        self.runner_capacity = runner_capacity
        self.events = []
        self.runners = {}
        # Only admitted, live exact STATE resources; no independent queue.
        self._reservations = {}
        # Correlation records are only a projection of admitted reserved
        # jobs. Live receipts are never evicted; terminal history is bounded
        # by the existing queue capacities, not a second scheduler or STATE.
        self._receipts = {}
        self._terminal_receipts = []
        # Private cooperative execution context, not an actor or a grant.
        self._active_lease = None
        self.definitions = ({}, {}, {})
        self.previous = {}
        self.cursor = 0
        self._once_serial = 0
        self._once_stack = ()
        self._once_trace = None
        self._once_invocation = None

    def fail(self, code):
        self.errors.fail(code, "TER operation rejected", "HC.TER")

    def _actor(self):
        return None if self._context is None else self._context.current()

    def _authorize(self, actor, kind, name):
        if self._context is not None:
            if self._context.authorize(actor, kind, name) is not True:
                self.fail("TER_AUTHORITY")

    def _read_allowed(self, root, name):
        if self._context is None:
            return True
        read = getattr(self._context, "authorize_read", None)
        return callable(read) and read(self._actor(), root, name) is True

    def inventory(self, root):
        definitions = self.definitions[("!", "@", "%").index(root)]
        return [root + name for name in sorted(definitions)
                if self._read_allowed(root, name)]

    def inspect(self, address):
        root, name = address[0], address[1:]
        definitions = self.definitions[("!", "@", "%").index(root)]
        if name not in definitions or not self._read_allowed(root, name):
            self.fail("TER_AUTHORITY")
        if root == "!":
            command, event = definitions[name]
            return {"name": address, "predicate": command, "active": self.previous[name],
                    "events": ["@" + event] if self._read_allowed("@", event) else []}
        if root == "@":
            runner = definitions[name]
            return {"name": address, "runner": "%" + runner if self._read_allowed("%", runner) else None,
                    "triggers": ["!" + key for key, spec in sorted(self.definitions[0].items())
                                 if spec[1] == name and self._read_allowed("!", key)]}
        return {"name": address, "commands": list(definitions[name]),
                "started": self.runners[name]["started"]}

    def _within_lease(self, lease, operation, *args):
        previous = self._active_lease
        if previous is not None and previous is not lease:
            self.fail("TER_RESOURCE_SCOPE")
        self._active_lease = lease
        try:
            return operation(*args)
        finally:
            self._active_lease = previous

    def admit_mutation(self, resource):
        """Private STATE admission against the same live reservation table.

        Ordinary writers may use unreserved keys. A reserved job may mutate
        exactly its held keys, not another job's lease or unlisted resources.
        Actor/effect authorization remains with the existing command boundary.
        """
        token = self._reservations.get(resource)
        if self._active_lease is None:
            if token is not None:
                self.fail("TER_RESOURCE_BUSY")
        elif token is not self._active_lease[0]:
            self.fail("TER_RESOURCE_SCOPE")
        return True

    def _check_reserved_command(self, command):
        if (self._validate_reserved_command is None
                or self._validate_reserved_command(command) is not True):
            self.fail("TER_RESOURCE_EFFECT")

    def _execute(self, command, actor):
        if self._active_lease is not None:
            self._check_reserved_command(command)
        if self._context is None:
            return self.execute(command)
        return self._context.execute(actor, command)

    def _snapshot_routine(self, commands):
        """Snapshot an ordered array (or trusted internal tuple), never a map."""
        if type(commands) not in (tuple, list):
            self.fail("TER_ROUTINE")
        commands = tuple(commands)
        if not commands:
            self.fail("TER_ROUTINE")
        for command in commands:
            if type(command) is not str or self.validate_command(command, False) is not True:
                self.fail("TER_COMMAND")
        return commands

    def validate_routine(self, commands):
        """Check the same routine representation as admission without executing it."""
        return len(self._snapshot_routine(commands))

    def reload(self, triggers, events, runners):
        # Candidate definitions: trigger -> (read-only predicate CS, event);
        # event -> runner; runner -> ordered CS routine.
        if any(type(x) is not dict for x in (triggers, events, runners)):
            self.fail("TER_DEFINITION")
        if any(not _valid_name(root, name)
               for root, definitions in (("!", triggers), ("@", events), ("%", runners))
               for name in definitions):
            self.fail("TER_DEFINITION")
        r = {}
        for name, commands in runners.items():
            r[name] = self._snapshot_routine(commands)
        e = dict(events)
        if any(type(v) is not str or v not in r for v in e.values()):
            self.fail("TER_REFERENCE")
        t = {}
        previous = {}
        trigger_actors = {}
        for name, spec in triggers.items():
            if type(spec) not in (tuple, list) or len(spec) != 2:
                self.fail("TER_TRIGGER")
            command, event = spec
            if type(event) is not str or event not in e or self.validate_command(command, True) is not True:
                self.fail("TER_REFERENCE")
            t[name] = (command, event)
            actor = None if self._context is None else self._context.trigger(name)
            trigger_actors[name] = actor
            previous[name] = self.predicate(command, actor)
        # Keep old runner state for admitted snapshots, including removed definitions.
        for name in r:
            if name not in self.runners:
                self.runners[name] = {"started": False, "queue": [], "job": None,
                                      "index": 0, "pending": None, "drain": None, "failure": None}
        self.definitions = (t, e, r)
        self.previous = previous
        self._trigger_actors = trigger_actors

    def predicate(self, command, actor=None):
        result = self._execute(command, actor).require_success()
        if not result.payload_present or type(result.value) is not bool:
            self.fail("TER_PREDICATE")
        return result.value

    def emit(self, name):
        actor = self._actor()
        if name.startswith("!"):
            trigger = name[1:]
            self._authorize(actor, "trigger", trigger)
            if trigger not in self.definitions[0]:
                self.fail("TER_TRIGGER")
            self._emit(self.definitions[0][trigger][1], actor)
        else:
            self._emit(name[1:] if name.startswith("@") else name, actor)

    def _event_snapshot(self, name, actor):
        self._authorize(actor, "event", name)
        _, events, routines = self.definitions
        if name not in events:
            self.fail("TER_EVENT")
        runner = events[name]
        self._authorize(actor, "runner", runner)
        return name, runner, routines[runner], actor

    def _emit(self, name, actor):
        if self._active_lease is not None:
            # Independent events do not join the parent lease's lifetime.
            self.fail("TER_RESOURCE_EFFECT")
        event = self._event_snapshot(name, actor)
        if len(self.events) >= self.event_capacity:
            self.fail("TER_EVENT_FULL")
        self.events.append(event + (None,))

    def emit_reserved(self, name, resources, publish, *, receipt=None):
        """Private trusted admission of exact resolved storage identities.

        The caller must authorize every resource before entering this method.
        Only the trusted composition may supply the synchronous input writer;
        no raw request, dynamic command or subtree reservation is admitted here.
        False means an existing reservation, with no write or event admission.
        """
        if self._active_lease is not None:
            self.fail("TER_RESOURCE_SCOPE")
        event = self._event_snapshot(name, self._actor())
        if (type(resources) not in (tuple, list) or not resources
                or any(type(key) is not tuple or len(key) != 2
                       or any(type(part) is not str or not part for part in key)
                       for key in resources)
                or not callable(publish)):
            self.fail("TER_RESERVATION")
        if receipt is not None:
            if not valid_receipt_id(receipt):
                self.fail("TER_RECEIPT")
            if receipt in self._receipts:
                self.fail("TER_RECEIPT_EXISTS")
        for command in event[2]:
            self._check_reserved_command(command)
        keys = tuple(dict.fromkeys(resources))
        if any(key in self._reservations for key in keys):
            return False
        runner = self.runners[event[1]]
        if not runner["started"]:
            self.fail("TER_STOPPED")
        if len(self.events) >= self.event_capacity:
            self.fail("TER_EVENT_FULL")
        if len(runner["queue"]) >= self.runner_capacity:
            self.fail("TER_RUNNER_FULL")
        token = object()
        lease = (token, keys, receipt)
        for key in keys:
            self._reservations[key] = token
        try:
            result = self._within_lease(lease, publish).require_success()
            if isinstance(result, PendingOutcome):
                self.fail("TER_RESERVATION")
            # The trusted write cannot change the captured event definition
            # or silently overflow the existing queue on reentrant admission.
            if len(self.events) >= self.event_capacity:
                self.fail("TER_EVENT_FULL")
            if receipt is not None:
                self._receipts[receipt] = {"id": receipt, "runner": "%" + event[1],
                                           "status": "pending", "code": None}
            self.events.append(event + (lease,))
        except BaseException:
            if receipt is not None:
                self._receipts.pop(receipt, None)
            self._release(lease)
            raise
        return True

    def _release(self, lease):
        if lease is not None:
            token, keys, _ = lease
            for key in keys:
                if self._reservations.get(key) is token:
                    del self._reservations[key]

    @staticmethod
    def _failure_code(error):
        return error.record["code"] if isinstance(error, Error) else "TER_EXECUTION"

    def _complete(self, lease, status, code=None):
        """One terminal release for the actual admitted job, including discard."""
        if lease is not None:
            receipt = lease[2]
            if receipt is not None:
                row = self._receipts[receipt]
                if row["status"] != "pending":
                    self.fail("TER_RECEIPT")
                row["status"], row["code"] = status, code
                self._terminal_receipts.append(receipt)
                while len(self._terminal_receipts) > self.event_capacity + self.runner_capacity:
                    del self._receipts[self._terminal_receipts.pop(0)]
        self._release(lease)

    def receipts(self, scope):
        """Read only status/correlation for exact or colon-child runners.

        The existing runner read authority filters every row. No commands,
        inputs, credentials, targets or application result data are exposed.
        """
        if type(scope) is not str or not scope.startswith("%") or not _valid_name("%", scope[1:]):
            self.fail("TER_RECEIPT")
        return [dict(row) for row in self._receipts.values()
                if (row["runner"] == scope or row["runner"].startswith(scope + ":"))
                and self._read_allowed("%", row["runner"][1:])]

    def routine_context(self):
        return self._once_invocation

    def run_once(self, raw, read, *, invocation=None):
        """Use the same command execution and deferred completion as TER.

        A symbol is resolved at admission; its ordered command list is detached
        before execution. Nested commands always re-enter CS. Ephemeral jobs
        join the existing runner scheduler only when a step is deferred.
        """
        raw = raw.strip()
        actor = self._actor()
        if invocation is not None and self._once_invocation is not None:
            self.fail("TER_ROUTINE_CYCLE")
        if len(self._once_stack) >= 32:
            self.fail("TER_ROUTINE_DEPTH")
        symbolic = raw.startswith(("&", "#", "$")) and not any(c.isspace() for c in raw)
        if symbolic:
            if raw in self._once_stack:
                self.fail("TER_ROUTINE_CYCLE")
            present, value = read(raw)
            if not present:
                self.fail("TER_ROUTINE_MISSING")
            if type(value) is str and raw[0] != "&":
                value = [value]
            commands = self._snapshot_routine(value)
        else:
            commands = self._snapshot_routine([raw])
        stack = self._once_stack + (raw,)
        trace = self._once_trace if self._once_trace is not None else []
        job = {"routine": commands, "actor": actor, "stack": stack, "index": 0,
               "trace": trace, "invocation": invocation if invocation is not None else (
                   self._once_invocation[0] if self._once_invocation is not None else None),
               "invocation_root": invocation is not None,
               "pending": None, "result": success(), "terminal": None, "cancelling": False,
               "lease": self._active_lease}
        # Reserve capacity even across nested synchronous calls.
        if sum(1 for row in self.runners.values() if "once" in row) >= self.runner_capacity:
            self.fail("TER_RUNNER_FULL")
        self._once_serial += 1
        identity = "\x00once:" + str(self._once_serial)
        self.runners[identity] = {"once": job}
        try:
            while job["terminal"] is None and job["pending"] is None:
                self._advance_once(job)
        except BaseException:
            self.runners.pop(identity, None)
            raise
        if job["terminal"] is not None:
            self.runners.pop(identity, None)
            job["terminal"].routine_trace = trace
            return job["terminal"]

        def cancel_job():
            if job["terminal"] is not None:
                return False
            if job["cancelling"]:
                return True
            pending = job["pending"]
            if pending is not None and pending.poll() is None and pending.cancel() is not True:
                return False
            # A cancellation fence is not a terminal receipt. Keep the
            # existing scheduler row until the underlying work has drained.
            job["cancelling"] = True
            return True

        outcome = PendingOutcome({"status": "pending", "routine": raw if symbolic else "run"},
                                 lambda: job["terminal"],
                                 lambda: self._within_lease(job["lease"], cancel_job))
        outcome.routine_trace = trace
        def active_pending():
            child = job['pending']
            nested = getattr(child, 'active_pending', None)
            return nested() if callable(nested) else child
        outcome.active_pending = active_pending
        return outcome

    def _advance_once(self, job):
        return self._within_lease(job["lease"], self._advance_once_job, job)

    def _advance_once_job(self, job):
        previous, self._once_stack = self._once_stack, job["stack"]
        previous_trace, self._once_trace = self._once_trace, job["trace"]
        previous_invocation = self._once_invocation
        self._once_invocation = (job["invocation"], job["invocation_root"] and
                                 job["index"] == len(job["routine"]) - 1) if job["invocation"] is not None else None
        try:
            pending = job["pending"]
            if job["cancelling"]:
                if pending is not None:
                    result = pending.poll()
                    if result is None:
                        return
                    job["pending"] = None
                    if result.is_failure():
                        job["terminal"] = result
                        return
                self.fail("TER_CANCELLED")
            if pending is None:
                command = job["routine"][job["index"]]
                job["trace"].append(command)
                result = self._execute(command, job["actor"])
                if isinstance(result, PendingOutcome):
                    job["pending"] = result
                    return
            else:
                result = pending.poll()
                if result is None:
                    return
                job["pending"] = None
            result.require_success()
            job["result"] = result
            job["index"] += 1
            if job["index"] == len(job["routine"]):
                job["terminal"] = result
        except Error as error:
            job["terminal"] = failure(error)
        finally:
            if job["terminal"] is not None:
                job["invocation"] = None
                job["terminal"].routine_trace = job["trace"]
            self._once_stack = previous
            self._once_trace = previous_trace
            self._once_invocation = previous_invocation

    def trigger_step(self):
        for name in sorted(self.definitions[0]):
            command, event = self.definitions[0][name]
            actor = self._trigger_actors[name]
            current = self.predicate(command, actor)
            old = self.previous[name]
            self.previous[name] = current
            if current and not old:
                self._emit(event, actor)

    def start(self, name):
        if self._active_lease is not None:
            self.fail("TER_RESOURCE_EFFECT")
        self._authorize(self._actor(), "runner", name)
        if name not in self.definitions[2]:
            self.fail("TER_RUNNER")
        self.runners[name]["started"] = True

    def _finish_runner(self, runner, status, code=None):
        if runner["job"] is not None:
            self._complete(runner["job"][3], status, code)
        runner["pending"] = None
        runner["job"] = None
        runner["index"] = 0
        runner["drain"] = None
        runner["failure"] = None

    def _finish_discard(self, runner):
        code = runner["failure"]
        self._finish_runner(runner, "error" if code else "cancelled",
                            code or "TER_CANCELLED")

    def _discard_runner(self, runner, *, failure_code=None):
        lease = runner["job"][3] if runner["job"] is not None else None
        return self._within_lease(lease, self._discard_runner_job, runner, failure_code)

    def _discard_runner_job(self, runner, failure_code):
        """Fence once, retain live work in its existing runner until terminal.

        A refused explicit stop leaves the runner untouched. A failed
        execution cannot resume its remaining commands, even if its pending
        work refuses cancellation; drain that receipt without retrying.
        """
        pending = runner["pending"]
        previous = runner["drain"]
        if failure_code is not None and previous is None:
            runner["failure"] = failure_code
            runner["drain"] = "unfenced"
        if pending is None or pending.poll() is not None:
            self._finish_discard(runner)
            return True
        if previous is not None:
            return previous == "fenced"
        if pending.cancel() is True:
            runner["drain"] = "fenced"
            return True
        return False

    def stop(self, name, flush=False):
        if self._active_lease is not None:
            self.fail("TER_RESOURCE_EFFECT")
        self._authorize(self._actor(), "runner", name)
        if name not in self.runners:
            self.fail("TER_RUNNER")
        runner = self.runners[name]
        if not self._discard_runner(runner):
            self.fail("TER_INFLIGHT")
        runner["started"] = False
        if flush:
            for job in runner["queue"]:
                self._complete(job[3], "cancelled", "TER_FLUSHED")
            runner["queue"][:] = []

    def admit(self, name, routine):
        if self._active_lease is not None:
            self.fail("TER_RESOURCE_EFFECT")
        self._admit(name, routine, self._actor(), None)

    def _admit(self, name, routine, actor, event, lease=None):
        self._authorize(actor, "runner", name)
        runner = self.runners.get(name)
        if runner is None or not runner["started"]:
            self.fail("TER_STOPPED")
        if len(runner["queue"]) >= self.runner_capacity:
            self.fail("TER_RUNNER_FULL")
        # Event admissions already contain a validated immutable snapshot
        # captured at definition publication/enqueue. Direct admission must
        # validate the same routine representation before mutating the queue.
        if event is None:
            routine = self._snapshot_routine(routine)
        runner["queue"].append((routine, actor, event, lease))

    def event_step(self):
        if self.events:
            event, name, routine, actor, lease = self.events.pop(0)
            try:
                self._authorize(actor, "event", event)
                self._admit(name, routine, actor, event, lease)
            except BaseException as error:
                self._complete(lease, "error", self._failure_code(error))
                raise

    def runner_step(self):
        names = sorted(self.runners)
        if not names:
            return
        name = names[self.cursor % len(names)]
        self.cursor = (self.cursor + 1) % len(names)
        runner = self.runners[name]
        if "once" in runner:
            job = runner["once"]
            self._advance_once(job)
            if job["terminal"] is not None:
                self.runners.pop(name, None)
            return
        if runner["drain"] is not None:
            # Drain even a stopped runner, without reauthorizing or running
            # another command. Restart may not overtake this completion.
            lease = runner["job"][3]
            if self._within_lease(lease, runner["pending"].poll) is not None:
                self._finish_discard(runner)
            return
        if not runner["started"]:
            return
        if runner["job"] is None:
            if not runner["queue"]:
                return
            runner["job"] = runner["queue"].pop(0)
            runner["index"] = 0
        self._within_lease(runner["job"][3], self._advance_runner, name, runner)

    def _advance_runner(self, name, runner):
        try:
            routine, actor, event, _ = runner["job"]
            if event is not None:
                self._authorize(actor, "event", event)
            self._authorize(actor, "runner", name)
            pending = runner["pending"]
            if pending is not None:
                result = pending.poll()
                if result is None:
                    return
                runner["pending"] = None
                result.require_success()
            else:
                result = self._execute(routine[runner["index"]], actor).require_success()
                if isinstance(result, PendingOutcome):
                    runner["pending"] = result
                    return
        except Exception as error:
            if not self._discard_runner(runner, failure_code=self._failure_code(error)):
                self.fail("TER_INFLIGHT")
            raise
        if runner["job"] is not None:
            runner["index"] += 1
            if runner["index"] >= len(runner["job"][0]):
                self._finish_runner(runner, "ok")
