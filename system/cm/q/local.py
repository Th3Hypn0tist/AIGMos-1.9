# deps: []
# libs: []
# target: CP
"""Explicit single-operator Q context for AC-free local BOOT.

No IAM identity, policy, credentials or AC emulation. The host chooses
the only chat bindings and model resources. Never selected with AC.
"""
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
                return 1 <= len(name) <= 64 and all(c in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for c in name)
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

    def valid(self):
        return self._active

    def command(self, name):
        return self._active and name in ("get", "set")

    def authorize(self, action, resource):
        if action == "infer" and self._model_resource is not None:
            return self._active and resource == self._model_resource
        return self._active and self._context.authorize_resource(action, resource)

    def execute(self, line, restricted=False):
        head, _, rest = line.partition(" ")
        target, _, value = rest.partition(" ")
        if self._active and head == "get" and not value and self._context.can_read(target):
            return self._context._restricted(line)
        if self._active and not restricted and head == "set" and target in self._context._outputs and value:
            return self._context._execute(line)
        raise ValueError("Unselected local Q operation")

    def close(self):
        self._active = False
