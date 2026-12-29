# deps: []
# libs: ["ERROR"]
# target: MP
"""HC.EXPOSE binding lifecycle; no transport dependencies. UNLOCKED."""
from system.lib.contracts.errors import Error


def dependency_order(registered, dependencies, selected):
    """Validate the declared DAG and return the selected prerequisite closure.

    The caller chooses roots; dependencies never discover or register bindings.
    Preserve declaration order, deduplicate shared prerequisites, reject cycles
    even outside the selected boot closure.
    """
    names = set(registered)
    if (type(dependencies) is not dict or type(selected) not in (tuple, list)
            or any(type(name) is not str or name not in names for name in selected)
            or len(set(selected)) != len(selected)
            or any(type(name) is not str or name not in names
                   or type(required) not in (tuple, list)
                   or any(type(item) is not str or item not in names for item in required)
                   or len(set(required)) != len(required)
                   for name, required in dependencies.items())):
        raise ValueError("Invalid Expose dependency graph")
    order, visited, visiting = [], set(), set()

    def visit(root):
        stack = [(root, False)]
        while stack:
            name, complete = stack.pop()
            if complete:
                visiting.remove(name)
                visited.add(name)
                order.append(name)
            elif name in visiting:
                raise ValueError("Cyclic Expose dependency graph")
            elif name not in visited:
                visiting.add(name)
                stack.append((name, True))
                for required in reversed(dependencies.get(name, ())):
                    stack.append((required, False))

    for name in selected:
        visit(name)
    closure = tuple(order)
    for name in sorted(names):
        visit(name)
    return closure


class Expose:
    def __init__(self, errors, clock=None):
        self.errors = errors
        self._clock = clock
        self._started = {}
        self._faulted = set()
        self.bindings = {}
        self.active = {}
        self._active_order = []
        self._order = None
        self._dependencies = None
        self.state = "new"

    def fail(self, code):
        self.errors.fail(code, "EXPOSE operation rejected", "HC.EXPOSE")

    def register(self, name, binding):
        if (self.state != "new" or self._dependencies is not None
                or type(name) is not str or not name.startswith(">") or len(name) < 2
                or name in self.bindings):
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

    def configure_dependencies(self, dependencies):
        """Seal exact prerequisites before activating any transport."""
        if self.state != "new" or self._dependencies is not None:
            self.fail("EXPOSE_CONFIG")
        try:
            dependency_order(self.bindings, dependencies, ())
        except ValueError:
            self.fail("EXPOSE_CONFIG")
        self._dependencies = {name: tuple(required) for name, required in dependencies.items()}

    def _closure(self, names):
        try:
            return dependency_order(self.bindings, self._dependencies or {}, names)
        except ValueError:
            self.fail("EXPOSE_CONFIG")

    def start_closure(self, name):
        """Trusted authorization projection of the complete start operation."""
        if self.state != "active" or name not in self.bindings:
            self.fail("EXPOSE_LIFECYCLE")
        return self._closure((name,))

    def _selected(self):
        return tuple(sorted(self.bindings)) if self._order is None else self._order

    def start(self, before_autostart=None):
        """Activate registered controls, provision through BOOT, then autostart.

        Only the trusted BOOT owner supplies the synchronous callback. No
        scheduler/input polling occurs until BOOT has completed.
        """
        if self.state != "new" or (before_autostart is not None
                                   and not callable(before_autostart)):
            self.fail("EXPOSE_LIFECYCLE")
        self.state = "active"
        try:
            if before_autostart is not None:
                before_autostart()
            for name in self._selected():
                self.start_service(name)
        except BaseException:
            self.close()
            raise

    def _open(self, name):
        binding = self.bindings[name]
        # Retain ownership of a partially opened transport until cleanup.
        self.active[name] = binding
        self._active_order.append(name)
        try:
            binding.start()
            if binding.endpoint() is None:
                self.fail("EXPOSE_ENDPOINT")
            self._started[name] = self._clock() if self._clock is not None else None
            self._faulted.discard(name)
        except BaseException:
            self._faulted.add(name)
            self._close_one(name)
            raise

    def _close_one(self, name):
        try:
            self.active[name].close()
        except BaseException:
            self._faulted.add(name)
            raise
        del self.active[name]
        self._active_order.remove(name)
        self._started.pop(name, None)
        self._faulted.discard(name)

    def _has_active_dependents(self, name):
        return any(other != name and name in self._closure((other,))
                   for other in self.active)

    def _start_order(self, order, prepare=None, complete=None):
        # Preflight the full selection before opening or modifying anything.
        for name in order:
            if name in self._faulted:
                self.fail("EXPOSE_LIFECYCLE")
            if name in self.active and self.active[name].endpoint() is None:
                self.fail("EXPOSE_ENDPOINT")
        opened = []
        try:
            for name in order:
                if name in self.active:
                    continue
                if prepare is not None and name == order[-1]:
                    prepare()
                self._open(name)
                opened.append(name)
            return complete() if complete is not None else None
        except BaseException:
            failed = False
            for name in reversed(opened):
                # If a dependent failed to close, retain its prerequisites
                # and faulted owner, rather than tearing out a live resource.
                if self._has_active_dependents(name):
                    continue
                try:
                    self._close_one(name)
                except Exception:
                    failed = True
            if failed:
                self.fail("EXPOSE_CLOSE")
            raise

    def start_service(self, name):
        self._start_order(self.start_closure(name))

    def start_shared_service(self, name, visibility):
        """Explicit transient transport selection, never an autostart policy."""
        if (self.state != "active" or name not in self.bindings or name in self.active
                or name in self._faulted or visibility not in ("lan", "public")):
            self.fail("EXPOSE_LIFECYCLE")
        binding = self.bindings[name]
        prepare = getattr(binding, "prepare_share", None)
        take = getattr(binding, "take_invitation", None)
        if not callable(prepare) or not callable(take):
            self.fail("EXPOSE_SHARE")
        def prepare_target():
            try:
                prepare(visibility)
            except ValueError:
                self.errors.fail("EXPOSE_SHARE", "Sharing unavailable; choose LAN for local testing, provision TLS for PUBLIC", "HC.EXPOSE")

        def complete():
            invitation = take()
            if not invitation:
                self.fail("EXPOSE_SHARE")
            return invitation

        try:
            return self._start_order(self.start_closure(name), prepare_target, complete)
        except Error:
            raise
        except Exception as error:
            message = "Shared listener rejected"
            diagnose = getattr(binding, "startup_diagnostic", None)
            if callable(diagnose):
                detail = diagnose(error)
                if type(detail) is str and 0 < len(detail) <= 256:
                    message = detail
            self.errors.fail("EXPOSE_SHARE", message, "HC.EXPOSE")

    def stop_service(self, name):
        if self.state != "active" or name not in self.bindings:
            self.fail("EXPOSE_LIFECYCLE")
        if self._has_active_dependents(name):
            self.fail("EXPOSE_DEPENDENCY")
        if name in self.active:
            try:
                self._close_one(name)
            except Exception:
                self.fail("EXPOSE_CLOSE")

    def report(self):
        rows = []
        for name in sorted(self.bindings):
            binding = self.bindings[name]
            running = name in self.active and self.state == "active"
            endpoint = binding.endpoint() if running and name not in self._faulted else None
            status = ("ERROR" if name in self._faulted or (running and endpoint is None)
                      else "RUNNING" if running else "STOPPED")
            declared = getattr(binding, "declared_endpoint", None)
            if endpoint is None and callable(declared):
                endpoint = declared()
            rows.append({"identity": name, "endpoint": endpoint,
                         "started_at": self._started.get(name) if status == "RUNNING" else None,
                         "status": status})
        return rows

    def inventory(self):
        return tuple((name, name in self.active and self.state == "active",
                      self.active[name].endpoint() if name in self.active and self.state == "active" else None)
                     for name in sorted(self.bindings))

    def poll_steps(self):
        """Optional cooperative transport steps; no protocol dependencies."""
        def slot(name):
            def step():
                if self.state == "active" and name in self.active and name not in self._faulted:
                    return self.active[name].step()
            return step
        selected = self._selected()
        roots = selected + tuple(n for n in sorted(self.bindings) if n not in selected)
        names = self._closure(roots)
        return tuple(slot(name) for name in names
                     if callable(getattr(self.bindings[name], "step", None)))

    def close(self):
        failed = False
        for name in reversed(tuple(self._active_order)):
            try:
                self._close_one(name)
            except Exception:
                failed = True
        self.state = "closed"
        if failed:
            self.fail("EXPOSE_CLOSE")
