# deps: ["Q", "HC.CS"]
# libs: ["ERROR"]
# target: CP
"""Shared queue consumer, initial stateless QC execution path.

Private trusted composition only. No raw STATE, no command registration,
thread, new scheduler or transport. The owner supplies invocation-bound
live authority, deferred input resolution and CS result publication.
Provider calls are synchronous in this candidate; actual async ingress,
q durable chat ownership and qt/tool loops remain separate work.
"""
import time
from system.hc.cs.parser import parse_line
from system.hc.cs.outcome import Outcome, failure
from system.lib.contracts.errors import Error
from system.lib.structured import check_schema, decode, encode, validate, _json_value


class Worker:
    def __init__(self, queue, profiles, roles, providers, prepare, authorize,
                 resolve_symbol, validate_result, publish, errors, clock=None, tasks=None):
        if (type(providers) is not dict
                or any(not callable(getattr(p, "check_pin", None))
                       or not (callable(getattr(p, "invoke", None))
                               or callable(getattr(p, "invoke_authorized", None)))
                       for p in providers.values())
                or not all(callable(fn) for fn in
                           (prepare, authorize, resolve_symbol, validate_result, publish))):
            raise ValueError("Incomplete Q composition")
        self._queue = queue
        self._profiles = profiles
        self._roles = roles
        self._providers = dict(providers)
        self._prepare = prepare
        self._authorize = authorize
        self._resolve = resolve_symbol
        self._validate = validate_result
        self._publish = publish
        self._errors = errors
        self._clock = time.monotonic if clock is None else clock
        self._tasks = {} if tasks is None else dict(tasks)
        if any(alias not in profiles.aliases() or not all(callable(getattr(task, name, None))
                for name in ('prepare', 'check_role', 'project')) for alias, task in self._tasks.items()):
            raise ValueError('Invalid selected QC task binding')

    def _fail(self, code):
        self._errors.fail(code, "QC execution rejected", "Q")

    def _allowed(self, job, phase, profile, plan):
        if self._authorize(job, phase, dict(profile), decode(encode(plan))) is not True:
            self._fail("AC_DENIED")

    def _check_deadline(self, deadline):
        if self._clock() >= deadline:
            raise TimeoutError("QC deadline")

    def step(self, alias):
        job = self._queue.take(alias)
        if job is None:
            return None
        number = job.number
        status = "error"
        try:
            if job.family != "qc":
                self._fail("Q_FAMILY")
            profile = self._profiles.resolve(job.alias)
            provider = self._providers.get(profile["provider"])
            if provider is None:
                self._fail("Q_PROVIDER")
            deadline = self._clock() + profile["timeout_seconds"]
            _, raw = parse_line(job.line)
            parts = raw.split(None, 1)
            if (len(parts) != 2 or not parts[0].startswith(("$", "#"))
                    or len(parts[0]) < 2):
                self._fail("Q_ARGUMENT")
            target, prompt = parts
            # Admission before any role/input resolution. The callback
            # owns live command/profile/target authorization, not a grant.
            self._allowed(job, "start", profile, {"target": target})
            plan = self._prepare(job, prompt)
            _json_value(plan)
            if (type(plan) is not dict or set(plan) != {"role", "role_digest", "TEXT", "DEFINITION"}
                    or type(plan["TEXT"]) is not str):
                self._fail("Q_INPUT")
            task = self._tasks.get(job.alias)
            plan = decode(encode(plan))
            plan["target"] = target
            if task is not None:
                plan = decode(encode(task.prepare(plan)))
                if plan.get("target") != target:
                    self._fail("Q_TARGET")
            self._allowed(job, "submit", profile, plan)
            role = self._roles.structured(plan["role"], plan["role_digest"],
                                          lambda address: self._resolve(job, address))
            check_schema(role["schema"])
            if task is not None:
                task.check_role(role)
            if provider.check_pin(dict(profile)) is not True:
                self._fail("Q_MODEL_PIN")
            self._check_deadline(deadline)
            request = {"request_id": number, "profile": dict(profile),
                       "role": role, "input": {"TEXT": plan["TEXT"],
                                               "DEFINITION": plan["DEFINITION"]}}
            # Snapshot before passing the request to trusted provider.
            schema = decode(encode(role["schema"]))
            # Multi-request native providers must recheck the original
            # actor before/after each actual inference submission.
            def allowed():
                self._allowed(job, "submit", profile, plan)
                self._check_deadline(deadline)
                return True

            authorized = getattr(provider, "invoke_authorized", None)
            if callable(authorized):
                response = authorized(decode(encode(request)), deadline, allowed)
            else:
                allowed()
                response = provider.invoke(decode(encode(request)), deadline)
            self._check_deadline(deadline)
            if (type(response) is not dict or set(response) !=
                    {"request_id", "model", "digest", "json"}
                    or type(response["request_id"]) is not int
                    or response["request_id"] != number
                    or response["model"] != profile["model"]
                    or response["digest"] != profile["digest"]):
                self._fail("Q_CORRELATION")
            if provider.check_pin(dict(profile)) is not True:
                self._fail("Q_MODEL_PIN")
            value = validate(schema, decode(response["json"]))
            checked = encode(value)
            if self._validate(decode(encode(plan)), decode(checked)) is not True:
                self._fail("Q_RESULT")
            if task is not None:
                checked = encode(task.project(decode(encode(plan)), decode(checked)))
            self._allowed(job, "complete", profile, plan)
            self._check_deadline(deadline)
            # Only one publication, after validation and live recheck.
            # The trusted callback must dispatch the authorized CS write
            # with the original actor. No automatic retry on failure.
            outcome = self._publish(job, target, decode(checked))
            if not isinstance(outcome, Outcome):
                self._fail("Q_PUBLISH")
            outcome.require_success()
            status = "ok"
            return number, outcome
        except Error as error:
            status = "rejected" if error.record.get("code") == "AC_DENIED" else "error"
            return number, failure(error)
        except Exception as exc:
            status = "timeout" if isinstance(exc, TimeoutError) else "error"
            try:
                self._fail("Q_TIMEOUT" if status == "timeout" else "Q_EXECUTION")
            except Error as error:
                return number, failure(error)
        finally:
            self._queue.finish(job, status)
