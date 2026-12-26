# deps: ["HC.CS"]
# libs: ["STRUCTURED", "ERROR"]
# target: CP
"""Selected read-only tool invocation gate, outside the inert registry.

Each call uses the original actor's live AC and restricted shared CS.
Trusted composition explicitly binds exact descriptor to command and
literal/JSON argument map; descriptor cannot choose an unapproved
command grammar. No user-facing dispatcher or autonomous tool loop.
"""
import time
from system.hc.cs.outcome import Outcome, PendingOutcome, success
from system.lib.structured import encode, decode, validate


class ToolDispatch:
    def __init__(self, tools, registry, bindings, audit, redact, errors, clock=None, project_gate=None):
        if not callable(audit) or not callable(redact) or type(bindings) is not dict:
            raise ValueError("Explicit tool composition required")
        self._tools, self._registry = tools, registry
        self._bindings = {ref: encode(value) for ref, value in bindings.items()}
        self._audit, self._redact, self._errors = audit, redact, errors
        self._clock = time.monotonic if clock is None else clock
        self._active, self._rate = set(), {}
        self._project_gate = project_gate

    @staticmethod
    def _project(row):
        return any("project_relative" in item for item in row["handler"]["arguments"])

    def _fail(self):
        self._errors.fail("TOOL_DENIED", "Tool operation rejected", "T")

    def _admit(self, ref, actor):
        row = self._tools.resolve(ref)
        # Bind entire descriptor, including resource scope and limits,
        # to trusted selected composition, not simply the command name.
        if (row["status"] != "active" or self._bindings.get(ref) != encode(row)
                or self._registry.effect(row["handler"]["ref"]) not in ("read", "compute", "result")
                or actor.valid() is not True
                or actor.command(row["handler"]["ref"]) is not True
                or actor.authorize("execute", ref) is not True
                or any(actor.authorize("read", resource) is not True
                       for resource in row["scope_contract"]["resources"])):
            self._fail()
        if self._project(row) and not callable(self._project_gate):
            self._fail()
        return row

    def select(self, selection, actor):
        """Return only explicit relevant leaves admitted by live authority."""
        output = []
        for ref in self._tools.expand(selection):
            try:
                row = self._admit(ref, actor)
            except Exception:
                continue
            output.append({"symbol": ref, "summary": row["summary"],
                           "input_schema": row["input_schema"]})
        return output

    def invoke(self, selection, ref, arguments, actor, dry_run=False):
        if type(dry_run) is not bool or ref not in self._tools.expand(selection):
            self._fail()
        row = self._admit(ref, actor)
        name, raw = self._tools.bind_arguments(ref, arguments)
        if self._project(row) and self._project_gate(
                row["scope_contract"]["resources"][0], raw, name) is not True:
            self._fail()
        limits = row["runtime_limits"]
        now = self._clock()
        recent = [t for t in self._rate.get(ref, ()) if now - t < 60]
        if ref in self._active or len(recent) >= limits["calls_per_minute"]:
            self._fail()
        recent.append(now)
        self._rate[ref] = recent
        self._active.add(ref)
        status = "error"
        try:
            event = {"caller": actor.user, "symbol": ref, "effect": "read_only",
                     "dry_run": dry_run}
            self._audit(dict(event, status="start"))
            self._admit(ref, actor)
            if dry_run:
                result = success({"symbol": ref, "effect": "read_only"})
            else:
                outcome = actor.execute(name + (" " + raw if raw else ""), restricted=True)
                if (not isinstance(outcome, Outcome) or isinstance(outcome, PendingOutcome)
                        or not outcome.require_success().payload_present):
                    self._fail()
                value = decode(encode(outcome.value), limits["max_output_size"])
                if self._project(row) and name == "cat":
                    value = encode(value)
                validate(row["output_schema"], value)
                value = decode(encode(self._redact(ref, value)), limits["max_output_size"])
                validate(row["output_schema"], value)
                self._admit(ref, actor)
                result = success(value)
            if (self._clock() - now) * 1000 >= limits["timeout_ms"]:
                self._fail()
            status = "ok"
            return result
        finally:
            self._active.remove(ref)
            self._audit(dict(event, status=status))
