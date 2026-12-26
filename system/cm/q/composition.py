# deps: ["HC.CS"]
# libs: ["STRUCTURED"]
# target: CP
"""Explicit standalone Q composition on the existing Boot and QCService.

No consumer-specific code, generated policy, default grants, provider
discovery or extra configuration owner. The installation selects and
pins each role and supplies canonical resource resolution. Q owns
config/q.json validation; family selection is trusted composition.
"""
from system.cm.q.queue import alias_name
from system.cm.q.profiles import Profiles
from system.cm.q.service import QCService, address
from system.cm.q.worker import ordered_references, compose_prompts
from system.cm.q.chat import Chat
from system.cm.q.tool_task import ToolTask
from system.lib.structured import check_schema, decode, encode


class QCInputs:
    """Exact alias -> pinned role and guarded DEFINITION reference."""
    def __init__(self, roles, bindings):
        if type(bindings) is not dict:
            raise ValueError("Invalid QC bindings")
        self._rows = {}
        for alias, row in bindings.items():
            if (not alias_name(alias) or type(row) is not dict
                    or set(row) != {"role", "role_digest", "definition"}
                    or not address(row["definition"])):
                raise ValueError("Invalid QC input binding")
            role = roles.resolve(row["role"], row["role_digest"])
            if "system_prompt" not in role or "output_schema" not in role:
                raise ValueError("Structured role required")
            check_schema(role["output_schema"])
            self._rows[alias] = decode(encode(row))

    def aliases(self):
        return tuple(sorted(self._rows))

    def binding(self, alias):
        return dict(self._rows[alias])

    def __call__(self, alias, prompt, read):
        if alias not in self._rows:
            raise ValueError("QC requires a selected binding")
        refs = ordered_references(prompt)
        row = self.binding(alias)
        # Ordered prompt parts and the existing pinned structured definition
        # resolve through the original actor's guarded CS at dequeue.
        return {"role": row["role"], "role_digest": row["role_digest"],
                "TEXT": (read(refs[0]) if len(refs) == 1 else compose_prompts(refs, read)),
                "DEFINITION": read(row["definition"])}


class SelectedQ(QCService):
    """Trusted composition wrapper, not another runtime or dispatcher."""
    def __init__(self, providers, locality, roles, qc_bindings, resource,
                 validate_result, **options):
        inputs = QCInputs(roles, qc_bindings)
        if "qc_aliases" in options:
            raise ValueError("QC aliases derive from the explicit input bindings")
        super().__init__(providers, locality, roles, inputs, resource,
                         validate_result, qc_aliases=inputs.aliases(), **options)
        self._inputs = inputs
        if not (self.qc_aliases or self.ordered_qc_aliases or self.chats or self.tool_tasks):
            raise ValueError("No Q command family selected")

    def _role(self, ref, digest, structured):
        row = self.roles.resolve(ref, digest)
        if ("system_prompt" not in row
                or ("output_schema" in row) != structured):
            raise ValueError("Role family mismatch")
        if structured:
            check_schema(row["output_schema"])
        return row

    def _tools(self, binding, ref, digest, row, provider):
        if (not isinstance(binding, ToolTask)
                or binding.role != ref or binding.digest != digest
                or not set(binding.selection).issubset(row.get("tool_grants", []))
                or not callable(getattr(provider, "tool_turn", None))):
            raise ValueError("Invalid selected tool capability")

    def _preflight(self, config):
        profiles = Profiles(config, self.locality)
        aliases = set(profiles.aliases())
        selected = set(self.qc_aliases) | set(self.ordered_qc_aliases) | set(self.chats) | set(self.tool_tasks)
        if (not selected.issubset(aliases)
                or not set(self.tasks).issubset(self.qc_aliases)
                or not set(self.qc_tools).issubset(self.qc_aliases)
                or not set(self.chat_tools).issubset(self.chats)
                or (set(self.qc_aliases) | set(self.ordered_qc_aliases)).intersection(("status", "cancel"))
                or set(self.chats).intersection(("models", "live"))
                or ((self.tool_tasks or self.chat_tools or self.qc_tools)
                    and not callable(self.tool_setup))):
            raise ValueError("Invalid selected Q families")
        if (any(not isinstance(chat, Chat) for chat in self.chats.values())
                or len({chat.target for chat in self.chats.values()}) != len(self.chats)
                or any(not address(chat.target) for chat in self.chats.values())):
            raise ValueError("Invalid selected chat targets")
        for alias in selected:
            profile = profiles.resolve(alias)
            provider = self.providers[profile["provider"]]
            if not callable(getattr(provider, "check_pin", None)):
                raise ValueError("Missing selected model pin capability")
            if alias in self.ordered_qc_aliases and not callable(getattr(provider, "chat", None)):
                raise ValueError("Missing selected ordered QC capability")
            if alias in self.qc_aliases:
                if profile["stream"]:
                    raise ValueError("Structured streaming is not supported")
                item = self._inputs.binding(alias)
                ref, digest = item["role"], item["role_digest"]
                row = self._role(ref, digest, True)
                task = self.tasks.get(alias)
                if task is not None:
                    if not all(callable(getattr(task, fn, None))
                               for fn in ("prepare", "check_role", "project")):
                        raise ValueError("Invalid selected QC task")
                    task.check_role({"digest": digest, "schema": row["output_schema"]})
                binding = self.qc_tools.get(alias)
                if binding is not None:
                    self._tools(binding, ref, digest, row, provider)
                elif row.get("tool_grants"):
                    raise ValueError("Role tools require explicit selection")
                elif not (callable(getattr(provider, "authorized_flow", None))
                          or (not self.parallelism and
                              callable(getattr(provider, "invoke_authorized", None)))
                          or (not callable(getattr(provider, "invoke_authorized", None))
                              and callable(getattr(provider, "invoke", None)))):
                    raise ValueError("Missing selected QC capability")
            if alias in self.chats:
                chat = self.chats[alias]
                row = self._role(chat.role, chat.digest, False)
                binding = self.chat_tools.get(alias)
                if binding is not None:
                    if profile["stream"]:
                        raise ValueError("Streaming tools are not supported")
                    self._tools(binding, chat.role, chat.digest, row, provider)
                elif row.get("tool_grants"):
                    raise ValueError("Role tools require explicit selection")
                elif profile["stream"]:
                    if not self.parallelism or not callable(getattr(provider, "stream_chat", None)):
                        raise ValueError("Missing selected stream capability")
                elif not callable(getattr(provider, "chat", None)):
                    raise ValueError("Missing selected chat capability")
            if alias in self.tool_tasks:
                binding = self.tool_tasks[alias]
                if not isinstance(binding, ToolTask) or profile["stream"]:
                    raise ValueError("Invalid QT capability")
                row = self._role(binding.role, binding.digest, False)
                self._tools(binding, binding.role, binding.digest, row, provider)

    def validator(self):
        def validate(config):
            try:
                self._preflight(config)
            except (ValueError, TypeError, KeyError, AttributeError):
                return False
            return True
        return validate

    def boot_options(self, owners=None):
        """Pass directly to foundation_cp.build; no Q import in foundation."""
        if owners is not None and (type(owners) is not dict or "q" in owners):
            raise ValueError("Conflicting Q owner")
        selected = {} if owners is None else dict(owners)
        selected["q"] = self.validator()
        return {"owners": selected, "deferred_setup": self}
