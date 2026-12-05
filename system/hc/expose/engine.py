# deps: []
# libs: ["ERROR"]
# target: MP
"""HC.EXPOSE binding lifecycle; no transport dependencies. UNLOCKED."""
class Expose:
    def __init__(self, errors):
        self.errors = errors
        self.bindings = {}
        self.active = {}
        self._active_order = []
        self._order = None
        self.state = "new"

    def fail(self, code):
        self.errors.fail(code, "EXPOSE operation rejected", "HC.EXPOSE")

    def register(self, name, binding):
        if self.state != "new" or type(name) is not str or not name.startswith(">") or len(name) < 2 or name in self.bindings:
            self.fail("EXPOSE_CONFIG")
        if not all(callable(getattr(binding, method, None)) for method in ("start", "close", "endpoint")):
            self.fail("EXPOSE_CONFIG")
        self.bindings[name] = binding

    def configure_order(self, names):
        """Explicit boot selection from already registered trusted bindings."""
        if (self.state != "new" or self._order is not None
                or type(names) is not list
                or any(type(name) is not str or name not in self.bindings for name in names)
                or len(set(names)) != len(names)):
            self.fail("EXPOSE_CONFIG")
        self._order = tuple(names)

    def _selected(self):
        return tuple(sorted(self.bindings)) if self._order is None else self._order

    def start(self):
        if self.state != "new":
            self.fail("EXPOSE_LIFECYCLE")
        self.state = "opening"
        try:
            for name in self._selected():
                binding = self.bindings[name]
                self.active[name] = binding
                self._active_order.append(name)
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
        return tuple(self.bindings[name].step for name in self._selected()
                     if callable(getattr(self.bindings[name], "step", None)))

    def close(self):
        failed = False
        for name in reversed(self._active_order):
            try:
                self.active[name].close()
            except Exception:
                failed = True
        self.active.clear()
        self._active_order = []
        self.state = "closed"
        if failed:
            self.fail("EXPOSE_CLOSE")
