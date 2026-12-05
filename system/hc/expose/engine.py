# deps: []
# libs: ["ERROR"]
# target: MP
"""HC.EXPOSE binding lifecycle; no transport dependencies. UNLOCKED."""
class Expose:
    def __init__(self, errors):
        self.errors = errors
        self.bindings = {}
        self.active = {}
        self.state = "new"

    def fail(self, code):
        self.errors.fail(code, "EXPOSE operation rejected", "HC.EXPOSE")

    def register(self, name, binding):
        if self.state != "new" or type(name) is not str or not name.startswith(">") or len(name) < 2 or name in self.bindings:
            self.fail("EXPOSE_CONFIG")
        if not all(callable(getattr(binding, method, None)) for method in ("start", "close", "endpoint")):
            self.fail("EXPOSE_CONFIG")
        self.bindings[name] = binding

    def start(self):
        if self.state != "new":
            self.fail("EXPOSE_LIFECYCLE")
        self.state = "opening"
        try:
            for name in sorted(self.bindings):
                binding = self.bindings[name]
                self.active[name] = binding
                binding.start()
                if binding.endpoint() is None:
                    self.fail("EXPOSE_ENDPOINT")
            self.state = "active"
        except BaseException:
            self.close()
            raise

    def inventory(self):
        return tuple((name, name in self.active and self.state == "active",
                      self.active[name].endpoint() if name in self.active and self.state == "active" else None)
                     for name in sorted(self.bindings))

    def poll_steps(self):
        """Optional cooperative transport steps; no protocol dependencies."""
        return tuple(self.bindings[name].step for name in sorted(self.bindings)
                     if callable(getattr(self.bindings[name], "step", None)))

    def close(self):
        failed = False
        for name in sorted(self.active, reverse=True):
            try:
                self.active[name].close()
            except Exception:
                failed = True
        self.active.clear()
        self.state = "closed"
        if failed:
            self.fail("EXPOSE_CLOSE")
