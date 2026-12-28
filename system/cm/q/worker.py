# deps: ["HC.CS"]
# libs: ["ERROR","STRUCTURED","PROVIDER_FLOW"]
# target: CP
"""Shared queue consumer, initial stateless QC execution path.

Private trusted composition only. No raw STATE, no command registration,
thread, new scheduler or transport. The owner supplies invocation-bound
live authority, deferred input resolution and CS result publication.
Provider operations may suspend; authority, validation, tool dispatch,
queue ownership and publication remain on the scheduler owner thread.
"""
import time
from system.lib.provider_flow import drive
from system.hc.cs.parser import parse_line, parse_arguments
from system.hc.cs.outcome import Outcome, failure, success
from system.lib.contracts.errors import Error
from system.lib.structured import check_schema, decode, encode, validate, _json_value


def address(value):
    return (type(value) is str and len(value) > 1 and value[0] in "$#"
            and all(c in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-.:" for c in value[1:])
            and all(value[1:].split(":")))


def ordered_references(raw, minimum=1):
    refs = parse_arguments(raw, min_args=minimum, max_args=65)
    if not all(address(ref) for ref in refs):
        raise ValueError("QC requires exact prompt references")
    return refs


def compose_prompts(refs, read):
    """Preserve argument order; text is exact and structured values are JSON."""
    parts, total = [], 0
    for ref in refs:
        value = read(ref)
        part = value if type(value) is str else encode(value)
        total += len(part.encode("utf-8")) + (2 if parts else 0)
        if total > 262144:
            raise ValueError("QC prompt exceeds bound")
        parts.append(part)
    text = "\n\n".join(parts)
    if not text.strip():
        raise ValueError("QC prompt is empty")
    return text


def plain_response(job, profile, response):
    if (type(response) is not dict or set(response) not in
            ({"request_id", "model", "digest", "text"},
             {"request_id", "model", "digest", "text", "usage"})
            or type(response["request_id"]) is not int
            or response["request_id"] != job.number
            or response["model"] != profile["model"]
            or response["digest"] != profile["digest"]):
        raise ValueError("Invalid correlated plain response")
    return response["text"]


class Worker:
    def __init__(self, queue, profiles, roles, providers, prepare, authorize,
                 resolve_symbol, validate_result, publish, errors, clock=None, tasks=None, chats=None, tool_tasks=None, tool_dispatch=None,
                 chat_tools=None, qc_tools=None, live_open=None, ordered_qc_aliases=(), chat_start=None, ordered_start=None):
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
        self._tool_tasks = {} if tool_tasks is None else dict(tool_tasks)
        self._tool_dispatch = tool_dispatch
        self._live_open = live_open
        self._chat_tools = {} if chat_tools is None else dict(chat_tools)
        self._qc_tools = {} if qc_tools is None else dict(qc_tools)
        self._ordered_qc = frozenset(ordered_qc_aliases)
        self._chats = {} if chats is None else dict(chats)
        self._chat_start = chat_start
        self._ordered_start = ordered_start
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

    def cancelled(self, number):
        try:
            self._fail("Q_CANCELLED")
        except Error as error:
            return number, failure(error)

    def step(self, alias):
        flow = self.start(alias)
        return None if flow is None else drive(flow)

    def start(self, alias, concurrent=False):
        job = self._queue.take(alias)
        return None if job is None else self._run(job, concurrent)

    def _run(self, job, concurrent):
        number = job.number
        status = "error"
        try:
            if job.family == "q":
                outcome = yield from self._chat(job)
                status = "ok"
                return number, outcome
            if job.family == "qt":
                outcome = yield from self._tool(job)
                status = "ok"
                return number, outcome
            if job.family != "qc":
                self._fail("Q_FAMILY")
            if job.alias in self._ordered_qc:
                outcome = yield from self._ordered(job)
                status = "ok"
                return number, outcome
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
            if (yield (provider.check_pin, (dict(profile),))) is not True:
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

            tool_binding = self._qc_tools.get(job.alias)
            authorized = getattr(provider, "invoke_authorized", None)
            if tool_binding is not None:
                if (tool_binding.role != plan["role"]
                        or tool_binding.digest != plan["role_digest"]):
                    self._fail("Q_ROLE")
                role["tool_grants"] = self._roles.resolve(
                    plan["role"], plan["role_digest"]).get("tool_grants", [])
                value = yield from tool_binding.flow(number, profile, role, encode(request["input"]),
                                         provider, self._tool_dispatch, job.context,
                                         allowed, deadline)
                response = {"request_id": number, "model": profile["model"],
                            "digest": profile["digest"], "json": value}
            elif callable(getattr(provider, "authorized_flow", None)):
                response = yield from provider.authorized_flow(
                    decode(encode(request)), deadline, allowed)
            elif callable(authorized):
                # A legacy callback may require live authority on the
                # owner thread. Never transfer it to an executor.
                if concurrent:
                    self._fail("Q_PROVIDER")
                response = authorized(decode(encode(request)), deadline, allowed)
            else:
                allowed()
                response = yield (provider.invoke, (decode(encode(request)), deadline))
            self._check_deadline(deadline)
            if (type(response) is not dict or set(response) !=
                    {"request_id", "model", "digest", "json"}
                    or type(response["request_id"]) is not int
                    or response["request_id"] != number
                    or response["model"] != profile["model"]
                    or response["digest"] != profile["digest"]):
                self._fail("Q_CORRELATION")
            if (yield (provider.check_pin, (dict(profile),))) is not True:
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
        except GeneratorExit:
            status = "cancelled"
            raise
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


    def _ordered(self, job):
        """One stateless local QC request in the existing worker and queue."""
        profile = dict(job.profile) if job.profile is not None else self._profiles.resolve(job.alias)
        provider = self._providers.get(profile["provider"])
        deadline = self._clock() + profile["timeout_seconds"]
        _, raw = parse_line(job.line)
        target, *refs = ordered_references(raw, minimum=2)
        plan = {"target": target}
        self._allowed(job, "start", profile, plan)
        prompt = compose_prompts(refs, lambda ref: job.literal if ref == job.literal_ref else self._resolve(job, ref))
        system, tool_binding, local_dispatch = "", None, None
        if callable(self._ordered_start):
            selected = self._ordered_start(job, target)
            if selected is not None:
                binding, profile, roles, system = selected
                provider = self._providers.get(profile["provider"])
                tool_binding, local_dispatch = job.context.chat_tools()
                grants = roles.resolve(binding.role, binding.digest).get("tool_grants", [])
        if (yield (provider.check_pin, (dict(profile),))) is not True:
            self._fail("Q_MODEL_PIN")
        self._allowed(job, "submit", profile, plan)
        self._check_deadline(deadline)
        request = {"request_id": job.number, "profile": dict(profile),
                   "role": {"system": system or ""},
                   "messages": [{"role": "user", "content": prompt}]}
        role = (dict(request["role"], digest=binding.digest, tool_grants=grants)
                if tool_binding is not None else request["role"])
        response, _ = yield from self._chat_flow(job, profile, plan, role, prompt, request["messages"],
                                              provider, tool_binding, local_dispatch, deadline)
        self._check_deadline(deadline)
        try:
            text = plain_response(job, profile, response)
            if (type(text) is not str or not text.strip()
                    or len(text.encode("utf-8")) > 262144
                    or any(mark in text.lower() for mark in ("<think>", "</think>"))):
                raise ValueError("Invalid QC output")
        except ValueError:
            self._fail("Q_CORRELATION")
        if (yield (provider.check_pin, (dict(profile),))) is not True:
            self._fail("Q_MODEL_PIN")
        if self._validate(decode(encode(plan)), text) is not True:
            self._fail("Q_RESULT")
        self._allowed(job, "complete", profile, plan)
        self._check_deadline(deadline)
        return self._publish(job, target, text).require_success()

    def _chat_flow(self, job, profile, plan, role, prompt, messages, provider,
                   tool_binding, local_dispatch, deadline):
        """One Q/QC plain or tool flow, with the same optional live mailbox."""
        streaming = profile["stream"]
        method = ("tool_turn" if tool_binding is not None else
                  "stream_chat" if streaming else "chat")
        if (not callable(getattr(provider, method, None))
                or (streaming and not callable(self._live_open))):
            self._fail("Q_PROVIDER")
        capture = streaming or (job.chat_id is not None and callable(self._live_open))
        live = self._live_open(job, profile, plan) if capture else None
        # Tool diagnostics belong to a selected BOT chat or its ordered QC
        # stage, not to the ordinary Q live-overlay contract.
        trace = (live.trace_tools if live is not None and
                 (job.chat_id is not None or job.routine_streams is not None) else None)
        request = {"request_id": job.number, "profile": dict(profile), "role": role, "messages": messages}
        if tool_binding is None:
            args = (decode(encode(request)), deadline)
            if trace is not None:
                trace({"event": "request", "round": 0, "tools": []})
            if streaming:
                args += (live.append,)
            response = yield (getattr(provider, method), args)
        else:
            def allowed():
                self._allowed(job, "submit", profile, plan)
                self._check_deadline(deadline)
                return True
            usage = {}
            value = yield from tool_binding.flow(job.number, profile, role, prompt, provider,
                local_dispatch if local_dispatch is not None else self._tool_dispatch,
                job.context, allowed, deadline, history=messages, usage=usage.update,
                append=live.append if streaming else None,
                trace=trace)
            response = {"request_id": job.number, "model": profile["model"],
                        "digest": profile["digest"], "text": value}
            if usage:
                response["usage"] = usage
        if streaming and (type(response) is not dict or response.get("text") != live.snapshot()["response"]):
            self._fail("Q_CORRELATION")
        return response, live

    def _chat(self, job):
        roles = self._roles
        selected_system = None
        if job.chat_id is not None:
            if not callable(self._chat_start):
                self._fail("Q_FAMILY")
            selected = self._chat_start(job)
            # Original runtime chat admission returns the pinned binding,
            # profile and roles. Only BOT composition adds a system override.
            if type(selected) is not tuple or len(selected) not in (3, 4):
                self._fail("Q_CONFIG")
            binding, profile, roles = selected[:3]
            if len(selected) == 4:
                selected_system = selected[3]
                if selected_system is not None and type(selected_system) is not str:
                    self._fail("Q_CONFIG")
            tool_binding, local_dispatch = job.context.chat_tools()
        else:
            binding = self._chats.get(job.alias)
            if binding is None:
                self._fail("Q_FAMILY")
            profile = self._profiles.resolve(job.alias) if job.profile is None else dict(job.profile)
            tool_binding = self._chat_tools.get(job.alias)
            local_dispatch = None
        provider = self._providers.get(profile["provider"])
        deadline = self._clock() + profile["timeout_seconds"]
        _, raw = parse_line(job.line)
        parts = raw.split(None, 1)
        if len(parts) != 2 or parts[0] != binding.root:
            self._fail("Q_ARGUMENT")
        target = binding.target
        plan = {"target": target, "role": binding.role}
        self._allowed(job, "start", profile, plan)
        self._allowed(job, "submit", profile, plan)
        if selected_system is not None:
            definition = roles.resolve(binding.role, binding.digest)
            role = {"system": selected_system, "digest": binding.digest,
                    "role_id": definition["role_id"], "version": definition["version"],
                    "tool_grants": definition.get("tool_grants", [])}
        elif tool_binding is None:
            role = roles.chat(binding.role, binding.digest,
                                    lambda address: self._resolve(job, address))
        else:
            if tool_binding.role != binding.role or tool_binding.digest != binding.digest:
                self._fail("Q_ROLE")
            role = roles.tool(binding.role, binding.digest,
                                    lambda address: self._resolve(job, address))
        # Exact owner-selected system prompts precede the optional existing
        # instance prompt. Resolve once at execution start before provider IO.
        def selected_system_prompt(ref):
            value = self._resolve(job, ref)
            if type(value) is not str or not value.strip() or len(value.encode("utf-8")) > 32768:
                self._fail("Q_ARGUMENT")
            return value

        if selected_system is None and binding.system_prompts:
            extra = compose_prompts(binding.system_prompts, selected_system_prompt)
            if len(extra.encode("utf-8")) > 32768:
                self._fail("Q_ARGUMENT")
            role["system"] += "\n\n" + extra
        if selected_system is None and binding.prompt_selection is not None:
            ref = binding.prompt_reference(self._resolve(job, binding.prompt_selection))
            if ref and ref not in binding.system_prompts:
                extra = self._resolve(job, ref)
                if type(extra) is not str or len(extra.encode("utf-8")) > 32768:
                    self._fail("Q_ARGUMENT")
                role["system"] += "\n\n" + extra
        history = binding.history(self._resolve(job, target))
        history_snapshot = encode(history)
        prompt = job.literal if job.literal is not None else parts[1]
        # Whole symbol only, resolved at job start. No expansion of
        # model responses or recursive user data.
        if job.literal is None and prompt.startswith(("$", "#")) and not any(c.isspace() for c in prompt):
            prompt = self._resolve(job, prompt)
        messages = binding.messages(history, prompt)
        if (yield (provider.check_pin, (dict(profile),))) is not True:
            self._fail("Q_MODEL_PIN")
        self._allowed(job, "submit", profile, plan)
        self._check_deadline(deadline)
        response, live = yield from self._chat_flow(job, profile, plan, role, messages[-1]["content"], messages,
                                              provider, tool_binding, local_dispatch, deadline)
        self._check_deadline(deadline)
        try:
            plain_response(job, profile, response)
        except ValueError:
            self._fail("Q_CORRELATION")
        if (yield (provider.check_pin, (dict(profile),))) is not True:
            self._fail("Q_MODEL_PIN")
        context = None
        if "usage" in response:
            usage = response["usage"]
            if (type(usage) is not dict or set(usage) not in ({"prompt_eval_count", "eval_count"},
                                          {"prompt_eval_count", "eval_count", "eval_duration"})
                    or any(type(n) is not int or n < 0 for n in usage.values())
                    or usage["eval_count"] > profile["max_tokens"]
                    or ("eval_duration" in usage and usage["eval_duration"] <= 0)
                    or usage["prompt_eval_count"] + usage["eval_count"] > profile["num_ctx"]):
                self._fail("Q_CORRELATION")
            used = usage["prompt_eval_count"] + usage["eval_count"]
            context = dict(usage, provider=profile["provider"], model=profile["model"],
                           digest=profile["digest"], request_id=job.number,
                           capacity=profile["num_ctx"], max_tokens=profile["max_tokens"],
                           used=used, remaining=profile["num_ctx"] - used)
            if "eval_duration" in usage:
                context["tokens_per_second"] = usage["eval_count"] * 1_000_000_000 / usage["eval_duration"]
        metadata = {}
        if job.chat_id is not None:
            metadata["timestamp"] = int(time.time())
            group = job.routine_streams
            stages = []
            omitted = group["omitted"] if group is not None else 0
            for receipt in group["items"] if group is not None else ():
                frame = getattr(receipt, "stream_frame", None)
                if receipt.stream_kind == "qc" and frame is not None:
                    stages.append(dict(frame, kind="qc", command=receipt.stream_command,
                                       status=receipt.stream_status))
            if live is not None:
                stream_snapshot = live.snapshot()
                thinking, tools = stream_snapshot["thinking"], stream_snapshot.get("tools", [])
                if thinking or tools:
                    stage = {"kind": "q", "command": job.line.split(None, 1)[0],
                             "status": "ok", "thinking": thinking, "response": ""}
                    if tools:
                        stage["tools"] = tools
                    stages.append(stage)
            if len(stages) > 32:
                omitted += len(stages) - 32
                stages = stages[-32:]
            if stages or omitted:
                metadata["debug"] = {"streams": stages, "omitted": omitted}
        updated, key = binding.append(history, prompt, response["text"], **metadata)
        self._allowed(job, "complete", profile, plan)
        if encode(binding.history(self._resolve(job, target))) != history_snapshot:
            self._fail("Q_CHAT_CHANGED")
        self._allowed(job, "complete", profile, plan)
        self._check_deadline(deadline)
        self._publish(job, target, updated).require_success()
        result = {"chat_symbol": target, "chat_key": key, "message": response["text"]}
        if context is not None:
            result["context"] = context
        return success(result)


    def _tool(self, job):
        binding = self._tool_tasks.get(job.alias)
        if binding is None or self._tool_dispatch is None:
            self._fail("Q_FAMILY")
        profile = self._profiles.resolve(job.alias)
        provider = self._providers.get(profile["provider"])
        deadline = self._clock() + profile["timeout_seconds"]
        _, raw = parse_line(job.line)
        parts = raw.split(None, 1)
        if len(parts) != 2 or not parts[0].startswith(("$", "#")):
            self._fail("Q_ARGUMENT")
        target, prompt = parts
        plan = {"target": target, "role": binding.role}
        self._allowed(job, "start", profile, plan)
        self._allowed(job, "submit", profile, plan)
        role = self._roles.tool(binding.role, binding.digest,
                                lambda address: self._resolve(job, address))
        if prompt.startswith(("$", "#")) and not any(c.isspace() for c in prompt):
            prompt = self._resolve(job, prompt)

        def allowed():
            self._allowed(job, "submit", profile, plan)
            self._check_deadline(deadline)
            return True

        value = yield from binding.flow(job.number, profile, role, prompt, provider,
                            self._tool_dispatch, job.context, allowed, deadline)
        self._allowed(job, "complete", profile, plan)
        self._check_deadline(deadline)
        return self._publish(job, target, value).require_success()

