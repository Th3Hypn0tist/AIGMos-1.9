# deps: ["HC.CS"]
# libs: ["ERROR","STRUCTURED"]
# target: CP
"""Selected QC service on the existing BOOT / CS / AC lifecycle.

No raw STATE, no extra scheduler. Optional bounded provider pool.
Trusted providers must terminate and enforce transport timeouts. Completion is volatile,
bounded and scoped to the originating local identity.
"""
from system.cm.q.queue import AliasQueue, alias_name
from system.cm.q.profiles import Profiles, owner_validator
from system.cm.q.worker import Worker, address, ordered_references
from system.lib.structured import encode, decode
from system.hc.cs.outcome import PendingOutcome, success, failure
from system.lib.contracts.errors import Error



class QCService:
    def __init__(self, providers, locality, roles, prepare, resource,
                 validate_result, capacity=16, history_limit=128, catalog=None, tasks=None, chats=None, tool_tasks=None, tool_setup=None,
                 chat_tools=None, qc_tools=None, parallelism=0,
                 backend_groups=None, backend_limits=None, qc_aliases=None, ordered_qc_aliases=()):
        if (type(providers) is not dict or type(locality) is not dict
                or set(providers) != set(locality)
                or not all(callable(fn) for fn in (prepare, resource, validate_result))
                or type(capacity) is not int or capacity < 1
                or type(history_limit) is not int or history_limit < 1
                or type(parallelism) is not int or not 0 <= parallelism <= 32):
            raise ValueError("Invalid QC service")
        if (qc_aliases is not None and (type(qc_aliases) not in (tuple, list)
                or not all(alias_name(a) for a in qc_aliases)
                or len(set(qc_aliases)) != len(qc_aliases))):
            raise ValueError('Invalid QC alias selection')
        self.qc_aliases = None if qc_aliases is None else tuple(qc_aliases)
        if (type(ordered_qc_aliases) not in (tuple, list)
                or not all(alias_name(a) for a in ordered_qc_aliases)
                or len(set(ordered_qc_aliases)) != len(ordered_qc_aliases)
                or set(ordered_qc_aliases).intersection(self.qc_aliases or ())):
            raise ValueError("Invalid ordered QC selection")
        self.ordered_qc_aliases = tuple(ordered_qc_aliases)
        self.providers = dict(providers)
        self.locality = dict(locality)
        self.roles = roles
        self.prepare = prepare
        self.resource = resource
        self.validate_result = validate_result
        self.capacity = capacity
        self.history_limit = history_limit
        self.parallelism = parallelism
        self._concurrent = None
        if (backend_groups is not None and type(backend_groups) is not dict
                or backend_limits is not None and type(backend_limits) is not dict
                or not parallelism and (backend_groups is not None or backend_limits is not None)):
            raise ValueError('Invalid backend concurrency selection')
        groups = {} if backend_groups is None else dict(backend_groups)
        if not set(groups).issubset(providers) or not all(alias_name(v) for v in groups.values()):
            raise ValueError('Invalid backend group')
        self._groups = {name: groups.get(name, name) for name in providers}
        limits = {} if backend_limits is None else dict(backend_limits)
        if (not set(limits).issubset(self._groups.values())
                or any(type(v) is not int or not 1 <= v <= parallelism for v in limits.values())):
            raise ValueError('Invalid backend capacity')
        self._limits = {group: limits.get(group, 1) for group in self._groups.values()}
        if catalog is not None:
            catalog.validate_selection(self.locality)
        self.catalog = catalog
        self.tasks = {} if tasks is None else dict(tasks)
        self.chats = {} if chats is None else dict(chats)
        self.tool_tasks = {} if tool_tasks is None else dict(tool_tasks)
        self.tool_setup = tool_setup
        self.chat_tools = {} if chat_tools is None else dict(chat_tools)
        self.qc_tools = {} if qc_tools is None else dict(qc_tools)
        self.queue = None
        self.local_chat_roles = None
        self.local_chat_jobs = None
        self.chat_inventory = None  # selected local runtime definition reader
        self.chat_start = None
        self.chat_clear_prepare = None  # trusted selected history owner
        self.local_parent_run = None
        self.local_routine_context = None
        self._parent = None
        self.ordered_start = None  # optional owner-selected BOT QC composition
        self.alias_profile = None
        self.alias_selection = None
        self.chat_profile = None  # optional, trusted AC-free local composition only
        self._actors = {}
        self._live = {}
        self._records = {}
        self._completed = []
        self._cursor = 0

    def validator(self):
        return owner_validator(self.locality)

    def __call__(self, registry, boundary, components, errors):
        if self.queue is not None:
            raise ValueError("Fresh QC service required")
        self.errors = errors
        self.boundary = boundary
        self.profiles = Profiles(components.get("q"), self.locality)
        self.aliases = self.profiles.aliases()
        qc_aliases = self.aliases if self.qc_aliases is None else self.qc_aliases + self.ordered_qc_aliases
        if self.ordered_qc_aliases and not callable(getattr(boundary, "capture_ordered_qc", None)):
            self._fail("Q_CONFIG")
        if (not set(qc_aliases).issubset(self.aliases)
                or not set(self.tasks).issubset(qc_aliases)
                or not set(self.qc_tools).issubset(qc_aliases)
                or set(self.ordered_qc_aliases).intersection(set(self.tasks) | set(self.qc_tools))
                or set(qc_aliases).intersection(('status', 'cancel'))
                or set(self.chats).intersection(('models', 'live'))):
            self._fail('Q_CONFIG')
        if (not set(self.chats).issubset(self.aliases)
                or len({binding.target for binding in self.chats.values()}) != len(self.chats)
                or any(not address(binding.target) for binding in self.chats.values())):
            self._fail('Q_CONFIG')
        selected_tools = bool(self.tool_tasks or self.chat_tools or self.qc_tools)
        if (not set(self.tool_tasks).issubset(self.aliases)
                or not set(self.qc_tools).issubset(self.aliases)
                or not set(self.chat_tools).issubset(self.chats)
                or (selected_tools and not callable(self.tool_setup))):
            self._fail("Q_CONFIG")
        tool_dispatch = self.tool_setup(registry, errors) if selected_tools else None
        if selected_tools and not all(callable(getattr(tool_dispatch, name, None))
                                      for name in ("select", "invoke")):
            self._fail("Q_CONFIG")
        self.queue = AliasQueue(self.aliases, self.capacity, self.history_limit, errors)
        self.worker = Worker(self.queue, self.profiles, self.roles, self.providers,
                             self._prepare, self._authorize, self._resolve,
                             self.validate_result, self._publish, errors, tasks=self.tasks, chats=self.chats,
                             tool_tasks=self.tool_tasks, tool_dispatch=tool_dispatch,
                             chat_tools=self.chat_tools, qc_tools=self.qc_tools,
                             live_open=self._open_live if self.parallelism else None,
                             ordered_qc_aliases=self.ordered_qc_aliases, chat_start=self.chat_start,
                             ordered_start=self.ordered_start)
        for alias in qc_aliases:
            name = "qc" if alias == "default" else "qc." + alias
            registry.register(name, self._handler(name, alias), effect="control")
            if alias == "default":
                registry.register("qc.default", self._handler("qc.default", alias),
                                  effect="control")
        if self.chat_inventory is not None:
            # The local selected provider group is invariant during live rebind.
            if (not callable(self.chat_start) or len(set(self._groups.values())) != 1
                    or set(self.aliases).intersection(("send", "models", "live", "alias", "aliases"))
                    or self.chats or self.chat_tools):
                self._fail("Q_CONFIG")
            registry.register("q", self._runtime_chat, effect="control")
            registry.register("q.send", self._runtime_literal, effect="control")
            if callable(self.alias_profile) and callable(self.alias_selection):
                registry.register("q.aliases", self._runtime_aliases, effect="read")
                registry.register("q.alias", self._runtime_select_alias, effect="write")
                registry.register("q.alias.models", self._runtime_alias_models, effect="read")
            for alias in self.aliases:
                registry.register("q." + alias, self._runtime_alias(alias), effect="control")
        for alias, binding in self.chats.items():
            name = "q" if alias == "default" else "q." + alias
            if name != "q" or self.local_chat_roles is None:
                registry.register(name, self._handler(name, alias, binding), effect="control")
            if alias == "default":
                registry.register("q.default", self._handler("q.default", alias, binding), effect="control")
        if self.local_chat_roles is not None:
            registry.register("q", self._role_chat, effect="control")
        for alias in self.tool_tasks:
            name = "qt" if alias == "default" else "qt." + alias
            registry.register(name, self._handler(name, alias), effect="control")
            if alias == "default":
                registry.register("qt.default", self._handler("qt.default", alias), effect="control")
        registry.register("qc.status", self._status, effect="read")
        registry.register("qc.cancel", self._cancel_command, effect="control")
        if self.parallelism and (self.chats or self.chat_inventory is not None):
            registry.register("q.live", self._live_status, effect="read")
        if self.catalog is not None:
            registry.register("q.models", self._models, effect="read")
        if self.parallelism:
            from system.cm.q.concurrent import Concurrent
            self._concurrent = Concurrent(self.worker, self.queue,
                lambda alias: self._groups[self.profiles.resolve(alias)["provider"]],
                self._limits, self.parallelism)

    def _fail(self, code):
        self.errors.fail(code, "QC service operation rejected", "Q")

    def resolve_chat_profile(self, alias):
        base = self.profiles.resolve(alias)
        if self.chat_profile is None:
            return base
        return self.chat_profile(alias, base)

    def _runtime_select(self, selector):
        rows = self.chat_inventory()
        if selector in rows:
            return selector, rows[selector]
        matches = [(identity, row) for identity, row in rows.items()
                   if selector in (row["root"], row["role_name"])
                   or (row["root"] == "#BOT:" + identity and selector == "$Q:" + identity)]
        if len(matches) != 1:
            self._fail("Q_ARGUMENT")
        return matches[0]

    def _parent_active(self):
        if self._parent is not None and self._parent[2].poll() is not None:
            self._parent = None
        return self._parent

    def _routine_context(self):
        return self.local_routine_context() if callable(self.local_routine_context) else None

    def _runtime_enqueue(self, selector, prompt, *, literal=False, alias=None):
        identity, row = self._runtime_select(selector)
        selected = row["alias"]
        invocation = self._routine_context()
        if invocation is not None:
            (owner, history, original, streams), final = invocation
            if not final or literal or identity != owner or row["history"] != history or prompt != row["input"]:
                self._fail("Q_ARGUMENT")
            prompt, literal = original, True
        elif self._parent_active() is not None:
            self._fail("Q_CAPACITY")
        if (alias is not None and selected != alias or selected not in self.aliases
                or type(prompt) is not str or not prompt.strip()
                or len(prompt.encode("utf-8")) > 262144):
            self._fail("Q_ARGUMENT")
        name = "q" if selected == "default" else "q." + selected
        actor = self.boundary.capture_deferred(name)
        try:
            # The immutable literal is private queue data, not a mutable STATE slot.
            line = name + " " + row["root"] + " " + ("literal" if literal else prompt)
            number = self.queue.enqueue(line, actor, chat_id=identity,
                                        literal=prompt if literal else None,
                                        history_owner=row["history"],
                                        routine_streams=streams if invocation is not None else None)
        except BaseException:
            actor.close()
            raise
        record = {"user": actor.user, "outcome": None, "status": "pending"}
        self._records[number] = record
        self._actors[number] = actor
        pending = PendingOutcome({"request_id": number, "status": "pending"},
                                 lambda: record["outcome"], lambda: self._cancel(number))
        # The admitted literal belongs to this transient pending receipt, not
        # to a second history or to the public serialized CS outcome.
        if literal:
            pending.chat_prompt = prompt
        if self.local_chat_jobs is not None:
            self._stream_receipt(record, pending, "q", name + " " + row["root"] +
                                 " " + row["input"] if invocation is not None else name,
                                 streams if invocation is not None else None)
            if invocation is None:
                self.local_chat_jobs[identity] = pending
        return pending

    def _runtime_chat(self, raw, context):
        parts = raw.split(None, 1)
        if len(parts) != 2:
            self._fail("Q_ARGUMENT")
        return self._runtime_enqueue(*parts)

    def _runtime_literal(self, raw, context):
        try:
            row = decode(raw)
            if type(row) is not dict or set(row) != {"chat", "prompt"} or type(row["chat"]) is not str:
                raise ValueError("Invalid chat request")
        except (ValueError, TypeError):
            self._fail("Q_ARGUMENT")
        if self._routine_context() is not None:
            self._fail("Q_ARGUMENT")
        if row["prompt"] == "/clear" and callable(self.chat_clear_prepare):
            identity, selected = self._runtime_select(row["chat"])
            target = selected["history"]
            # Prepare validates the owner/authority before cancellation.
            publish = self.chat_clear_prepare(identity, target)
            if self._concurrent is not None:
                self._concurrent._check_owner()
            cancelled = None
            parent = self._parent_active()
            if parent is not None and parent[1] == target:
                active = parent[2].active_pending()
                if active is not None:
                    cancelled = active.value.get("request_id")
                if not parent[2].cancel():
                    self._fail("Q_CANCEL")
                self._parent = None
            for number in self.queue.history_jobs(target):
                if number != cancelled and not self._cancel(number):
                    self._fail("Q_CANCEL")
            publish().require_success()
            if self.local_chat_jobs is not None:
                for name, binding in self.chat_inventory().items():
                    if binding["history"] == target:
                        self.local_chat_jobs.pop(name, None)
            return success({"cleared": target})
        identity, selected = self._runtime_select(row["chat"])
        if selected.get("routine") is not None:
            prompt = row["prompt"]
            if (not callable(self.local_parent_run) or type(prompt) is not str or not prompt.strip()
                    or len(prompt.encode("utf-8")) > 262144):
                self._fail("Q_ARGUMENT")
            if self._parent_active() is not None or any(waiting or active is not None for _, waiting, active in self.queue.inventory()):
                self._fail("Q_CAPACITY")
            streams = {"items": [], "omitted": 0}
            pending = self.local_parent_run(selected, prompt, streams).require_success()
            if not isinstance(pending, PendingOutcome):
                self._fail("Q_ARGUMENT")
            pending.chat_prompt = prompt
            pending.routine_streams = streams
            self._parent = (identity, selected["history"], pending)
            if self.local_chat_jobs is not None:
                self.local_chat_jobs[identity] = pending
            return pending
        return self._runtime_enqueue(row["chat"], row["prompt"], literal=True)

    def _runtime_aliases(self, raw, context):
        if raw:
            self._fail("Q_ARGUMENT")
        return success({alias: self.alias_profile(alias) for alias in self.aliases})

    def _runtime_alias_models(self, raw, context):
        if not alias_name(raw) or raw not in self.providers:
            self._fail("Q_ARGUMENT")
        method = getattr(self.providers[raw], "installed", None)
        if not callable(method):
            self._fail("Q_PROVIDER")
        try:
            rows = method()
            models = [{"provider":raw, "model":name, "digest":digest}
                      for name,digest in rows]
            return success(models)
        except (ValueError, OSError, TypeError):
            self._fail("Q_PROVIDER")

    def _runtime_select_alias(self, raw, context):
        try:
            row = decode(raw)
            if type(row) is not dict or set(row) != {"alias", "selection"} or row["alias"] not in self.aliases:
                raise ValueError("Invalid selected alias")
            return self.alias_selection(row["alias"], row["selection"])
        except (ValueError, KeyError, TypeError):
            self._fail("Q_CONFIG")

    def _runtime_alias(self, alias):
        def run(raw, context):
            parts = raw.split(None, 1)
            if len(parts) != 2:
                self._fail("Q_ARGUMENT")
            return self._runtime_enqueue(*parts, alias=alias)
        return run

    def _role_chat(self, raw, context):
        parts = raw.split(None, 1)
        if len(parts) != 2:
            self._fail("Q_ARGUMENT")
        role, prompt = parts
        alias = self.local_chat_roles.get(role)
        if alias is None:
            # Keep the existing selected root syntax during migration.
            if "default" in self.chats and role == self.chats["default"].root:
                alias = "default"
            else:
                self._fail("Q_ARGUMENT")
        chat = self.chats[alias]
        name = "q" if alias == "default" else "q." + alias
        return self._handler(name, alias, chat)(chat.root + " " + prompt, context)

    def _handler(self, name, alias, chat=None):
        def run(raw, context):
            invocation = self._routine_context()
            if invocation is None and self._parent_active() is not None:
                self._fail("Q_CAPACITY")
            literal = literal_ref = None
            ordered = chat is None and name in ("qc", "qc." + alias) and alias in self.ordered_qc_aliases
            if ordered:
                try:
                    target, *refs = ordered_references(raw, minimum=2)
                    parts = target.split(":")
                    if parts[0] == "#BOT" and (len(parts) < 2 or
                            (parts[1] != "SM" and (len(parts) < 3 or parts[2] in ("system", "chat")))):
                        raise ValueError("QC cannot publish a BOT declaration, selector or history")
                    if invocation is not None and parts[0] == "#BOT" and parts[1] != "SM":
                        stage = self.chat_inventory().get(parts[1])
                        if stage is None or stage["alias"] != alias or stage.get("tools") and stage.get("mcp"):
                            raise ValueError("Unselected independent tool stage")
                        if stage["input"] in refs:
                            literal_ref, literal = stage["input"], invocation[0][2]
                except ValueError:
                    self._fail("Q_ARGUMENT")
            else:
                parts = raw.split(None, 1)
                if len(parts) != 2 or not address(parts[0]):
                    self._fail("Q_ARGUMENT")
                if chat is not None and parts[0] != chat.root:
                    self._fail("Q_ARGUMENT")
                target = parts[0] if chat is None else chat.target
            dynamic = chat is not None and self.chat_profile is not None
            try:
                profile = (self.resolve_chat_profile(alias) if dynamic else
                           self.alias_profile(alias) if ordered and callable(self.alias_profile) else
                           self.profiles.resolve(alias))
            except (ValueError, TypeError, KeyError):
                self._fail("Q_CONFIG")
            if ordered and invocation is not None:
                # A chat-owned QC stage always captures native debug; its
                # display policy may hide it but never changes inference.
                profile = dict(profile, stream=True)
            if ordered:
                identity = {key: profile[key] for key in ("provider", "model", "digest")}
                actor = self.boundary.capture_ordered_qc(name, self.resource("model", identity), target, refs)
            elif dynamic:
                identity = {key: profile[key] for key in ("provider", "model", "digest")}
                actor = self.boundary.capture_chat(name, self.resource("model", identity))
            else:
                actor = self.boundary.capture_deferred(name)
            try:
                if not self._allow(actor, "start", profile, {"target": target}):
                    self._fail("AC_DENIED")
                number = self.queue.enqueue(name + " " + raw, actor, profile if dynamic or ordered else None,
                                            literal=literal, literal_ref=literal_ref,
                                            routine_streams=invocation[0][3] if ordered and invocation is not None else None)
            except BaseException:
                actor.close()
                raise
            record = {"user": actor.user, "outcome": None, "status": "pending"}
            self._records[number] = record
            self._actors[number] = actor
            pending = PendingOutcome({"request_id": number, "status": "pending"},
                                     lambda: record["outcome"], lambda: self._cancel(number))
            if ordered and invocation is not None and self.local_chat_jobs is not None:
                self._stream_receipt(record, pending, "qc", name + " " + raw, invocation[0][3])
            if chat is not None and self.local_chat_jobs is not None:
                self.local_chat_jobs[alias] = pending
            return pending
        return run

    def _allow(self, actor, phase, profile, plan, ordered=False):
        if not actor.valid() or not actor.command("set"):
            return False
        identity = {key: profile[key] for key in ("provider", "model", "digest")}
        for action, kind, value in (("infer", "model", identity),
                                    ("write", "target", plan["target"])):
            ident = self.resource(kind, value)
            if type(ident) is not str or not actor.authorize(action, ident):
                return False
        if phase != "start" and not ordered:
            ident = self.resource("role", plan["role"])
            if type(ident) is not str or not actor.authorize("read", ident):
                return False
        return True

    def _authorize(self, job, phase, profile, plan):
        return self._allow(job.context, phase, profile, plan,
                           ordered=job.family == "qc" and job.alias in self.ordered_qc_aliases)

    def _resolve(self, job, symbol):
        if not address(symbol):
            self._fail("Q_ARGUMENT")
        return job.context.execute("get " + symbol, restricted=True).require_success().value

    def _prepare(self, job, prompt):
        # The trusted domain compiler receives only guarded read capability.
        return self.prepare(job.alias, prompt, lambda symbol: self._resolve(job, symbol))

    def _publish(self, job, target, value):
        if not address(target):
            self._fail("Q_ARGUMENT")
        outcome = job.context.execute("set " + target + " " + encode(value))
        outcome.require_success()
        return success(value)

    def _stream_receipt(self, record, pending, kind, command, streams):
        # Only the selected local chat's existing pending receipt holds debug
        # data. Nothing is serialized into CS outcomes or STATE history.
        pending.stream_kind, pending.stream_command = kind, command
        record["stream_receipt"] = pending
        if streams is not None:
            items = streams["items"]
            if len(items) >= 32:
                items.pop(0)
                streams["omitted"] += 1
            items.append(pending)

    def _complete(self, number, outcome, status):
        record = self._records[number]
        pending = record.pop("stream_receipt", None)
        live = self._live.get(number)
        if pending is not None:
            pending.stream_frame = live[0].snapshot() if live is not None else None
            pending.stream_status = status
        self._drop_live(number)
        record["outcome"], record["status"] = outcome, status
        self._actors.pop(number).close()
        self._completed.append(number)
        if len(self._completed) > self.history_limit:
            self._records.pop(self._completed.pop(0), None)

    def _cancel(self, number):
        # Private completion capability (host/Runner) can always stop
        # its own work, even after the original actor loses rights.
        if self._concurrent is not None:
            self._concurrent._check_owner()
        record = self._records.get(number)
        if record is None or record["outcome"] is not None:
            return False
        if self.queue.cancel_waiting(number):
            _, outcome = self.worker.cancelled(number)
            self._complete(number, outcome, "cancelled")
            return True
        if self._concurrent is not None and self._concurrent.cancel(number):
            record["status"] = "cancelling"
            self._drop_live(number)
            return True
        return False

    def _owned_record(self, raw):
        if not raw.isascii() or not raw.isdigit() or len(raw) > 20:
            self._fail("Q_ARGUMENT")
        number = int(raw)
        record = self._records.get(number)
        if record is None or record["user"] != self.boundary.current_identity():
            self._fail("AC_DENIED")
        return number, record

    def _cancel_command(self, raw, context):
        number, record = self._owned_record(raw)
        if not self._cancel(number):
            self._fail("Q_CANCEL")
        return success({"request_id": number, "status": record["status"]})

    def _open_live(self, job, profile, plan):
        from system.cm.q.live import Live
        ordered = job.family == "qc" and job.alias in self.ordered_qc_aliases
        if job.number in self._live or not self._allow(job.context, "submit", profile, plan, ordered=ordered):
            self._fail("AC_DENIED")
        local_view = "stream_receipt" in self._records[job.number]
        live = Live(profile["think"] and (local_view or profile["view_thinking"]))
        self._live[job.number] = (live, dict(profile), dict(plan), ordered)
        return live

    def _drop_live(self, number):
        row = self._live.pop(number, None)
        if row is not None:
            row[0].close()

    def _live_status(self, raw, context):
        number, record = self._owned_record(raw)
        row = self._live.get(number)
        if row is None:
            return success({"request_id": number, "status": record["status"],
                            "live": None})
        live, profile, plan, ordered = row
        actor = self._actors[number]
        target = self.resource("target", plan["target"])
        if (not self._allow(actor, "submit", profile, plan, ordered=ordered)
                or not actor.authorize("read", target)
                or (self.chat_inventory is None and not self.boundary.authorize_resource("read", target))):
            self._fail("AC_DENIED")
        snapshot = live.snapshot()
        return success({"request_id": number, "status": record["status"],
                        "live": snapshot})

    def _models(self, raw, context):
        if raw:
            self._fail("Q_ARGUMENT")
        identity = self.boundary.current_identity()

        def authorize(action, resource):
            return (self.boundary.current_identity() == identity
                    and self.boundary.authorize_resource(action, resource))

        result = self.catalog.project(self.resource, authorize)
        if self.boundary.current_identity() != identity:
            self._fail("AC_DENIED")
        return success(result)

    def _status(self, raw, context):
        number, record = self._owned_record(raw)
        # No model payload or protected data is exposed by status.
        return success({"request_id": number, "status": record["status"]})

    def step(self):
        if self.queue is None:
            return
        alias = self.aliases[self._cursor]
        self._cursor = (self._cursor + 1) % len(self.aliases)
        result = (self.worker.step(alias) if self._concurrent is None
                  else self._concurrent.step(alias))
        if result is not None:
            number, outcome = result
            status = self.queue.history()[-1][3]
            self._complete(number, outcome, status)

    def close(self):
        if self.queue is None:
            return
        for number in tuple(self._live):
            self._drop_live(number)
        if self._concurrent is not None:
            for number in self._concurrent.close():
                _, outcome = self.worker.cancelled(number)
                self._complete(number, outcome, "cancelled")
        for number in tuple(self._actors):
            if not self._cancel(number):
                self._fail("Q_ACTIVE")
        self.queue.close()
