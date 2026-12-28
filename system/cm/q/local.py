# deps: ["HC.CS"]
# libs: []
# target: CP
"""Explicit single-operator Q context for AC-free local BOOT.

No IAM identity, policy, credentials or AC emulation. The host chooses
the only chat bindings and model resources. Never selected with AC.
"""
from system.hc.cs.parser import is_hierarchical_name


class LocalQContext:
    def __init__(self, execute, restricted, commands, resources, inputs, outputs, prompt_scopes=(),
                 providers=("ollama",)):
        self._execute, self._restricted = execute, restricted
        self._commands = frozenset(commands)
        self._resources = frozenset(resources)
        self._inputs, self._outputs = frozenset(inputs), frozenset(outputs)
        self._prompt_scopes = tuple(prompt_scopes)
        self._providers = frozenset(providers)

    def can_read(self, target):
        if target in self._inputs:
            return True
        for scope in self._prompt_scopes:
            if target.startswith(scope + ":"):
                name = target[len(scope) + 1:]
                return is_hierarchical_name(name)
        return False

    def capture_deferred(self, name):
        if name not in self._commands:
            raise ValueError("Unselected local Q command")
        return _LocalJob(self)

    def capture_chat(self, name, model_resource):
        """Trusted Q admission pins one local model resource to this job."""
        parts = model_resource.split(":", 2) if type(model_resource) is str else ()
        if (name not in self._commands or len(parts) != 3 or parts[0] != "model"
                or parts[1] not in self._providers or not parts[2]):
            raise ValueError("Unselected local chat model")
        return _LocalJob(self, model_resource)

    def capture_ordered_qc(self, name, model_resource, target, refs):
        """The local operator selects exact read/write references, not the model."""
        if name != "qc" and not name.startswith("qc."):
            raise ValueError("Unselected ordered QC command")
        job = self.capture_chat(name, model_resource)
        job._qc_target, job._qc_refs = target, frozenset(refs)
        return job

    def current_identity(self):
        return "local-operator"

    def authorize_resource(self, action, resource):
        return (action, resource) in self._resources


class _LocalJob:
    user = "local-operator"

    def __init__(self, context, model_resource=None):
        self._context = context
        self._model_resource = model_resource
        self._active = True
        self._qc_target, self._qc_refs = None, frozenset()
        self._bot_execute = None
        self._chat_tool_binding, self._chat_tool_dispatch = None, None
        self._tool_read = None
        self._cleanup = []

    def add_cleanup(self, close):
        if not self._active or not callable(close):
            raise ValueError("Invalid Q cleanup")
        self._cleanup.append(close)

    def bind_chat(self, context, model_resource, *, bot_execute=None, tool_binding=None, tool_dispatch=None, tool_read=None, ordered=False):
        """One execution-scoped local capability; never union chat scopes."""
        if (not self._active or (ordered and (self._qc_target is None or self._model_resource != model_resource))
                or (not ordered and (self._model_resource is not None or self._qc_target is not None))):
            raise ValueError("Q job already bound")
        if not isinstance(context, LocalQContext):
            raise ValueError("Invalid local Q context")
        if bot_execute is not None and not callable(bot_execute):
            raise ValueError("Invalid BOT execution capability")
        if ((tool_binding is None) != (tool_dispatch is None)
                or (tool_binding is not None and not callable(tool_read))
                or (tool_binding is None and tool_read is not None)):
            raise ValueError("Invalid selected chat tools")
        self._context = context
        self._model_resource = model_resource
        self._bot_execute = bot_execute
        self._chat_tool_binding, self._chat_tool_dispatch = tool_binding, tool_dispatch
        self._tool_read = tool_read

    def chat_tools(self):
        return self._chat_tool_binding, self._chat_tool_dispatch

    def execute_bot(self, line):
        """Private selected BOT capability, not operator result publication.

        Never invoked by provider text or the existing ToolDispatch loop.
        """
        if not self._active or self._bot_execute is None:
            raise ValueError("Unselected BOT operation")
        return self._bot_execute(line)

    def valid(self):
        return self._active

    def command(self, name):
        return self._active and (name in ("get", "set")
                                 or (self._tool_read is not None and name in ("cat", "ls")))

    def authorize(self, action, resource):
        if self._qc_target is not None and action == "write":
            return self._active and resource == self._qc_target
        if self._qc_target is not None and action == "read" and resource == self._qc_target:
            # Only the operator's exact ordered QC target can expose its live result;
            # execute() still restricts input reads to the admitted references.
            return self._active
        if action == "infer" and self._model_resource is not None:
            return self._active and resource == self._model_resource
        return self._active and self._context.authorize_resource(action, resource)

    def execute(self, line, restricted=False):
        head, _, rest = line.partition(" ")
        target, _, value = rest.partition(" ")
        readable = target in self._qc_refs if self._qc_target is not None else self._context.can_read(target)
        writable = target == self._qc_target if self._qc_target is not None else target in self._context._outputs
        if (self._active and restricted and self._tool_read is not None
                and self._tool_read(line)):
            return self._context._restricted(line)
        if self._active and head == "get" and not value and readable:
            return self._context._restricted(line)
        if self._active and not restricted and head == "set" and writable and value:
            return self._context._execute(line)
        raise ValueError("Unselected local Q operation")

    def close(self):
        self._active = False
        for close in self._cleanup:
            close()
        self._cleanup.clear()
        self._bot_execute = None
        self._chat_tool_binding, self._chat_tool_dispatch = None, None
        self._tool_read = None
