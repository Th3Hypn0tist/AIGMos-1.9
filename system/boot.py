# deps: ["HC.STATE", "HC.INPUT", "HC.TER", "HC.CS", "HC.EXPOSE"]
# libs: ["ERROR", "LOGGING", "ADAPTER_REGISTRY", "MOUNT_REGISTRY", "DIAGNOSTIC_BUFFER"]
# target: MP
"""Trusted BOOT composition; UNLOCKED development ABI.

A19-016/044/045/058/065/066/067/068, BOOT-02/04.
No concrete adapter or transport imports. Target and selected providers
come from the build, not from config or CS. No retries or data rollback.
The candidate config schema is not a locked 1.9 contract.
"""

import json
from system.config import ConfigLoader
from system.lib.contracts.errors import Error, ErrorSystem
from system.lib.contracts.logging import LogSystem, valid_mode
from system.lib.contracts.diagnostic_buffer import valid_limit
from system.lib.adapter_registry import AdapterRegistry
from system.lib.mount_registry import MountRegistry
from system.hc.state.engine import State
from system.hc.input.engine import Input
from system.hc.ter.engine import TER
from system.hc.expose.engine import Expose
from system.scheduler import Scheduler
from system.hc.cs.command_registry import CommandRegistry
from system.hc.cs.dispatcher import Dispatcher
from system.hc.cs.parser import parse_line, snapshot_matches


def _boot_script(root):
    try:
        with open(root.rstrip("/") + "/boot.cs", "r") as stream:
            return stream.read()
    except OSError as error:
        if error.args and error.args[0] == 2:
            return None
        raise


def _diagnostic_settings(root):
    """Candidate protected root fields from CS Logging v0.1.0.
    
    Absent fields preserve the previous volatile, unlimited/off defaults.
    """
    errors = root.get("errors", {})
    logging = root.get("logging", {})
    if (type(errors) is not dict or set(errors) - {"buffer"}
            or type(logging) is not dict or set(logging) - {"mode", "buffer"}):
        raise ValueError("Invalid diagnostic configuration")
    error_limit = errors.get("buffer", 0)
    mode = logging.get("mode", "off")
    log_limit = logging.get("buffer", 0)
    if not valid_limit(error_limit) or not valid_limit(log_limit) or not valid_mode(mode):
        raise ValueError("Invalid diagnostic configuration")
    return error_limit, mode, log_limit


def _root_valid(root):
    try:
        _diagnostic_settings(root)
    except ValueError:
        return False
    state = root.get("state")
    event = root.get("event")
    runner = root.get("runner")
    inputs = root.get("input", {})
    return (
        type(state) is dict and type(state.get("bindings")) is dict
        and type(state.get("custom", [])) is list
        and type(state.get("structured", False)) is bool
        and type(event) is dict and type(event.get("capacity")) is int
        and event["capacity"] > 0
        and type(runner) is dict and type(runner.get("capacity")) is int
        and runner["capacity"] > 0 and runner.get("modes", "once") == "once"
        and type(inputs) is dict and inputs.get("root", "$I") in ("$I", "#I")
    )


class DependencyRejected(Exception):
    """Trusted composition reports a fixed, non-sensitive admission reason."""


class Boot:
    """One-use trusted lifecycle owner; selected synchronous AC composition.

    access_setup is a trusted build-selected factory returning (boundary,
    guarded command state). It must bind live IAM and canonical resources.
    Selected AC accepts TER only with explicit ter_context_setup and active
    AC at boot. Expose requires explicit authenticated composition;
    boot scripts remain blocked. persist_activation
    is a trusted narrow writer (root_path, expected_root) -> True.

    factories: {name: (factory, interface_names[, binding_keys])}; MEM always required.
    command_setup receives private services only in trusted composition
    and returns the explicit names permitted in trigger predicates.
    restore returns (trigger_defs, event_defs, runner_defs) after loading
    and validating the selected persisted definition source.
    check_dependencies is the selected composition's validation gate.
    It may raise DependencyRejected with a safe fixed reason; otherwise
    only exactly True admits BOOT.
    """

    def __init__(self, target, root, standard, required, basic_mount,
                 factories, command_setup, restore, check_dependencies,
                 owners=None, input_sources=None, expose_bindings=None,
                 reader=None, script_reader=None, access_setup=None,
                 persist_activation=None, ter_context_setup=None,
                 contextual_command_setup=None, expose_setup=None,
                 state_setup=None, adapter_interfaces=None,
                 authenticated_expose_setup=None, mounted_command_setup=None,
                 deferred_setup=None, expose_clock=None, authenticated_expose_control=None,
                 local_deferred_setup=None):
        self._errors = ErrorSystem()
        self._logging = LogSystem()
        self._errors.bind_failed_cs_sink(self._logging.record_failure)
        self._phase = "new"
        self._mounts = None
        self._expose = None
        self._cs = None
        self._scheduler = None
        self._target = target
        self._root = root
        self._standard = standard
        self._required = required
        self._basic = basic_mount
        self._factories = factories
        self._setup = command_setup
        self._contextual_setup = contextual_command_setup
        self._mounted_command_setup = mounted_command_setup
        self._deferred_setup = deferred_setup
        self._local_deferred_setup = local_deferred_setup
        self._deferred = None
        self._restore = restore
        self._check_dependencies = check_dependencies
        self._owners = {} if owners is None else owners
        self._input_sources = {} if input_sources is None else input_sources
        self._expose_bindings = {} if expose_bindings is None else expose_bindings
        self._state_setup = state_setup
        self._adapter_interfaces = {} if adapter_interfaces is None else adapter_interfaces
        self._expose_setup = expose_setup
        self._expose_clock = expose_clock
        self._authenticated_expose_setup = authenticated_expose_setup
        self._authenticated_expose_control = authenticated_expose_control
        self._access_setup = access_setup
        self._access_cleanup = None
        self._access_active = False
        self._persist_activation = persist_activation
        self._ter_context_setup = ter_context_setup
        self._reader = reader
        self._script_reader = _boot_script if script_reader is None else script_reader

    def _fail(self, code, message):
        self._errors.fail(code, message, "BOOT")

    def start(self, script_output=None):
        if self._phase != "new":
            self._fail("BOOT_LIFECYCLE", "BOOT requires a fresh instance")
        if script_output is not None and not callable(script_output):
            self._fail("BOOT_SCRIPT", "Invalid local script output sink")
        self._phase = "opening"
        try:
            self._initialize(script_output)
            self._phase = "active"
        except Error:
            self._phase = "failed"
            self._cleanup()
            raise
        except Exception:
            self._phase = "failed"
            self._cleanup()
            self._fail("BOOT_INIT", "BOOT initialization failed")
        except BaseException:
            self._phase = "failed"
            self._cleanup()
            raise

    def _initialize(self, script_output):
        if self._target not in ("MP", "CP"):
            self._fail("BOOT_TARGET", "Invalid build target")
        if type(self._factories) is not dict or "mem" not in self._factories:
            self._fail("BOOT_MEM", "Mandatory MEM adapter missing")
        root, components = ConfigLoader(
            self._errors, self._root, self._reader
        ).load(_root_valid, self._owners)
        error_limit, log_mode, log_limit = _diagnostic_settings(root)
        # Keep the original early Error Buffer; never replace it at BOOT.
        self._errors.configure(error_limit)
        # Reject missing selected authority or malformed activation config.
        ac_config = root.get("ac", {})
        if type(ac_config) is not dict or type(ac_config.get("enabled", False)) is not bool:
            self._fail("BOOT_AC_CONFIG", "Invalid AccessCore configuration")
        self._access_active = ac_config.get("enabled", False)
        if self._access_active and not callable(self._access_setup):
            self._fail("BOOT_AC_REQUIRED", "Active AccessCore composition unavailable")
        selected_ac = self._access_setup is not None
        if selected_ac and (not callable(self._access_setup)
                or "enabled" not in ac_config
                or (not self._access_active and not callable(self._persist_activation))):
            self._fail("BOOT_AC_CONFIG", "Incomplete selected AccessCore composition")
        if self._ter_context_setup is not None and (
                not selected_ac or not self._access_active
                or not callable(self._ter_context_setup)):
            self._fail("BOOT_AC_TER", "TER actor binding requires active AccessCore at boot")
        if selected_ac and (self._expose_bindings or self._expose_setup is not None):
            self._fail("BOOT_AC_EXPOSE", "Authenticated Expose binding unavailable")
        if self._authenticated_expose_setup is not None and (
                not selected_ac or not self._access_active
                or not callable(self._authenticated_expose_setup)):
            self._fail("BOOT_AC_EXPOSE", "Authenticated Expose requires active AC at boot")
        if self._authenticated_expose_control is not None and (
                not self._access_active or self._authenticated_expose_setup is None
                or not callable(self._authenticated_expose_control)):
            self._fail("BOOT_AC_EXPOSE", "Guarded Expose control requires selected authenticated Expose")
        if self._deferred_setup is not None and (
                not selected_ac or not self._access_active
                or not callable(self._deferred_setup)):
            self._fail("BOOT_AC_REQUIRED", "Deferred service requires active AC")
        if self._local_deferred_setup is not None and (selected_ac or self._access_active
                or self._deferred_setup is not None or not callable(self._local_deferred_setup)):
            self._fail("BOOT_AC_REQUIRED", "Local deferred service cannot coexist with AC")
        # Mode ac cannot silently degrade when AC is absent or disabled.
        try:
            self._logging.configure(log_mode, log_limit, self._access_active)
        except ValueError:
            self._fail("BOOT_LOG_CONFIG", "Invalid selected logging configuration")
        state_config = root["state"]
        backend = state_config.get("backend", "file" if self._target == "MP" else "sqlite")
        if type(backend) is not str or backend not in self._factories:
            self._fail("BOOT_BACKEND", "Selected basic adapter unavailable")
        if self._target == "MP" and backend == "sqlite":
            self._fail("BOOT_TARGET", "SQLite unavailable on MP")
        if self._basic not in self._standard:
            self._fail("BOOT_MOUNT", "Basic mount must be a standard identity")
        bindings = state_config["bindings"]
        binding = bindings.get(self._basic)
        if type(binding) is not dict or binding.get("adapter") != backend:
            self._fail("BOOT_BACKEND", "Basic binding does not match selected backend")
        try:
            admitted = self._check_dependencies(root, components)
        except DependencyRejected as error:
            self._fail("BOOT_DEPENDENCY", "Composition dependency check failed: " + str(error))
        if admitted is not True:
            self._fail("BOOT_DEPENDENCY", "Composition dependency check failed")

        adapters = AdapterRegistry(self._errors)
        if type(self._adapter_interfaces) is not dict:
            self._fail("BOOT_ADAPTER", "Invalid selected adapter interfaces")
        for name in sorted(self._adapter_interfaces):
            adapters.register_interface(name, self._adapter_interfaces[name])
        for name in sorted(self._factories):
            selection = self._factories[name]
            if type(selection) not in (tuple, list) or len(selection) not in (2, 3):
                self._fail("BOOT_ADAPTER", "Invalid factory selection")
            factory, profiles = selection[:2]
            keys = selection[2] if len(selection) == 3 else None
            adapters.register(name, factory, interfaces=profiles, binding_keys=keys)
        if "storage" not in adapters.interfaces("mem"):
            self._fail("BOOT_MEM", "Mandatory MEM storage profile missing")
        adapters.seal()
        required = tuple(sorted(set(self._required).union((self._basic,))))
        self._mounts = MountRegistry(self._errors, adapters, self._standard, required)
        self._mounts.configure(bindings, state_config.get("custom", []))
        state = State(self._errors, self._mounts, self._basic,
                      state_config.get("structured", False))

        selected_state = state
        if self._state_setup is not None:
            if not callable(self._state_setup):
                self._fail("BOOT_STATE", "Invalid selected state composition")
            selected_state = self._state_setup(root, components, state, self._errors)
            if (selected_state is None or selected_state is state
                    or not all(callable(getattr(selected_state, name, None))
                               for name in ("resource_identity", "get_entry", "set",
                                            "delete", "list_entries"))):
                self._fail("BOOT_STATE", "Selected state boundary unavailable")
        registry = CommandRegistry()
        if selected_ac:
            cleanup = getattr(self._access_setup, "close", None)
            if callable(cleanup):
                self._access_cleanup = cleanup
            boundary, command_state = self._access_setup(root, components, selected_state, self._errors)
            if (boundary is None or command_state is None or command_state is state
                    or command_state is selected_state
                    or not all(callable(getattr(boundary, name, None))
                               for name in ("bind", "execute", "prepare_activation"))):
                self._fail("BOOT_AC_REQUIRED", "Guarded composition unavailable")
            self._cs = boundary
            persist = None if self._access_active else (
                lambda: self._persist_activation(self._root, root))
            boundary.prepare_activation(registry, self._access_active, persist)
        else:
            self._cs = Dispatcher(registry, self._errors, self._logging)
            command_state = selected_state
        self._selected_ac = selected_ac
        read_only = set()

        def validate_command(command, predicate):
            try:
                name, _ = parse_line(command)
            except ValueError:
                return False
            return name != "ac.activate" and registry.resolve(name) is not None and (
                not predicate or name in read_only)

        ter_context = None
        if self._ter_context_setup is not None:
            ter_context = self._ter_context_setup(self._cs, root, components)
            if ter_context is None:
                self._fail("BOOT_AC_TER", "Missing TER actor binding")
        def validate_reserved_command(command):
            """Select only effects with a supported reserved execution path.

            Read/compute/result retain their existing effect contract. Native
            STATE mutations re-enter shared admission; run/dispatch re-enter
            TER for every selected line. Other control, external and deferred
            write owners require an explicit lease-aware composition first.
            """
            try:
                name, _ = parse_line(command)
            except ValueError:
                return False
            effect = registry.effect(name)
            if effect in ("read", "compute", "result"):
                return True
            path = registry.source_path(name)
            if effect == "write":
                return path in ("/system/library/commands/set.py",
                                "/system/library/commands/add.py",
                                "/system/library/commands/delete.py",
                                "/system/library/commands/cp.py")
            return effect == "control" and path in (
                "/system/library/commands/run/__init__.py",
                "/system/library/commands/dispatch.py")

        ter = TER(self._errors, self._cs.execute, root["event"]["capacity"],
                  root["runner"]["capacity"], validate_command, ter_context,
                  validate_reserved_command=validate_reserved_command)
        state.bind_mutation_admission(ter.admit_mutation)
        self._expose = Expose(self._errors, self._expose_clock)
        inputs = Input(self._errors, state.input_writer(root.get("input", {}).get("root", "$I")))
        for name in sorted(self._input_sources):
            inputs.register(name, self._input_sources[name])
        inputs.seal()
        for name in sorted(self._expose_bindings):
            self._expose.register(name, self._expose_bindings[name])

        command_ter = None if selected_ac and ter_context is None else ter
        command_expose = None if selected_ac else self._expose
        if self._authenticated_expose_control is not None:
            guard = getattr(boundary, "guarded_expose", None)
            if not callable(guard):
                self._fail("BOOT_AC_EXPOSE", "Guarded Expose unavailable")
            command_expose = guard(self._expose, self._authenticated_expose_control)
        if self._contextual_setup is None:
            names = self._setup(registry, command_state, command_ter, command_expose)
        else:
            if self._setup is not None or not callable(self._contextual_setup):
                self._fail("BOOT_COMMAND", "Ambiguous command composition")
            if selected_ac:
                execute_restricted = lambda line: boundary.nested_executor(restricted=True)(line)
                authorize = boundary.authorize_resource
            else:
                execute_restricted = self._cs.execute_restricted
                authorize = lambda action, resource: True
            names = self._contextual_setup(
                registry, command_state, command_ter, command_expose,
                root, components, self._errors, execute_restricted, authorize)
        if type(names) not in (tuple, list):
            self._fail("BOOT_COMMAND", "Invalid predicate command declaration")
        if self._mounted_command_setup is not None:
            if not callable(self._mounted_command_setup):
                self._fail("BOOT_COMMAND", "Invalid mounted command composition")
            # Trusted selected extension, never a user-facing mount API.
            authorize_mounted = (boundary.authorize_resource if selected_ac
                                 else lambda action, resource: True)
            restricted_mounted = (boundary.restricted if selected_ac
                                  else self._cs.restricted)
            self._mounted_command_setup(registry, self._mounts, self._errors,
                                        authorize_mounted, restricted_mounted)
        if self._deferred_setup is not None:
            self._deferred = self._deferred_setup
            self._deferred(registry, boundary, components, self._errors)
            if not all(callable(getattr(self._deferred, name, None))
                       for name in ("step", "close")):
                self._fail("BOOT_DEPENDENCY", "Invalid deferred service lifecycle")
        if self._local_deferred_setup is not None:
            self._deferred = self._local_deferred_setup(registry, self._cs.execute,
                self._cs.execute_restricted, components, self._errors)
            if not all(callable(getattr(self._deferred, name, None)) for name in ("step", "close")):
                self._fail("BOOT_DEPENDENCY", "Invalid local deferred lifecycle")
        registry.seal()
        if selected_ac:
            self._cs.bind(registry, self._logging)
        for name in names:
            if type(name) is not str or registry.resolve(name) is None:
                self._fail("BOOT_COMMAND", "Unknown predicate command")
            read_only.add(name)
        def reserve_post(address, event, targets, value, execute, authorize=None, *, selected_mutation=False):
            """Trusted route binding -> canonical STATE resource -> TER lease."""
            if self._phase != "active":
                self._fail("BOOT_LIFECYCLE", "Runtime not active")
            if (type(address) is not str or not address.startswith("#REST:")
                    or type(targets) not in (tuple, list) or not 1 <= len(targets) <= 256
                    or any(type(target) is not str for target in targets)
                    or type(selected_mutation) is not bool
                    or registry.resolve("set") is None or registry.resolve("event.emit") is None):
                self._fail("REST_CONFIG", "Invalid selected POST resource admission")
            # All declared targets and the input slot are checked before
            # resolving or disclosing a conflict. The transport never receives
            # STATE, a TER handle, an actor, or an arbitrary write callback.
            refs = tuple(dict.fromkeys((address, *targets)))
            if authorize is not None:
                for ref in refs:
                    authorize(ref)
            resources = tuple(selected_state.resource_identity(ref, "storage") for ref in refs)
            line = "set " + address + " " + json.dumps(
                value, allow_nan=False, ensure_ascii=True, separators=(",", ":"))
            def publish_input():
                if selected_mutation:
                    # The trusted INSTALL selector already decoded this exact
                    # request. Compare after the lease is acquired, before
                    # publishing its input or admitting the event. Use the
                    # selected command state so read authority is not bypassed.
                    if len(targets) != 1 or value["target"] != targets[0]:
                        self._fail("REST_CONFIG", "Invalid selected mutation scope")
                    present, current = command_state.get_entry(targets[0])
                    if not snapshot_matches(value["present"], value["expected"], present, current):
                        self._fail("STATE_CHANGED", "Selected symbol changed")
                return execute(line)
            return ter.emit_reserved(event, resources, publish_input,
                                     receipt=value["receipt"] if selected_mutation else None)

        def local_admit_post(address, event, targets, value, *, selected_mutation=False):
            return reserve_post(address, event, targets, value, lambda line: self._cs.execute(line),
                                selected_mutation=selected_mutation)

        if self._expose_setup is not None:
            if not callable(self._expose_setup):
                self._fail("BOOT_EXPOSE", "Invalid Expose composition")
            bindings = self._expose_setup(
                root, components, self._errors, self._cs.execute,
                self._cs.execute_restricted, local_admit_post)
            if type(bindings) is not dict:
                self._fail("BOOT_EXPOSE", "Invalid Expose binding declarations")
            for name in sorted(bindings):
                self._expose.register(name, bindings[name])
        if self._authenticated_expose_setup is not None:
            if not all(callable(getattr(boundary, name, None)) for name in
                       ("authenticated", "execute_authenticated")):
                self._fail("BOOT_AC_EXPOSE", "Authenticated ingress unavailable")
            def ingress(line, credential):
                if self._phase != "active":
                    self._fail("BOOT_LIFECYCLE", "Runtime not active")
                return boundary.execute_authenticated(line, credential)

            def restricted_ingress(line, credential):
                if self._phase != "active":
                    self._fail("BOOT_LIFECYCLE", "Runtime not active")
                return boundary.execute_authenticated(line, credential, restricted=True)

            def authenticated(credential):
                return self._phase == "active" and boundary.authenticated(credential)

            def authenticated_admit_post(address, event, targets, value, credential, *, selected_mutation=False):
                if not authenticated(credential):
                    self._fail("AC_DENIED", "Access denied")
                admission = getattr(boundary, "admit_authenticated", None)
                authorize = getattr(command_state, "require_storage_write", None)
                if ter_context is None or not callable(admission) or not callable(authorize):
                    self._fail("BOOT_AC_TER", "Authenticated POST admission unavailable")
                return admission(credential, lambda execute: reserve_post(
                    address, event, targets, value, execute, authorize,
                    selected_mutation=selected_mutation))

            bindings = self._authenticated_expose_setup(
                root, components, self._errors, ingress, restricted_ingress, authenticated,
                authenticated_admit_post)
            if type(bindings) is not dict:
                self._fail("BOOT_AC_EXPOSE", "Invalid authenticated Expose bindings")
            for name in sorted(bindings):
                self._expose.register(name, bindings[name])
        expose_config = components.get("exposes", {})
        if type(expose_config) is not dict:
            self._fail("BOOT_EXPOSE", "Invalid Expose configuration")
        self._expose.configure_dependencies(expose_config.get("dependencies", {}))
        if "boot_order" in expose_config:
            self._expose.configure_order(expose_config["boot_order"])
        definitions = self._restore(state, components)
        if type(definitions) not in (tuple, list) or len(definitions) != 3:
            self._fail("BOOT_TER", "Invalid restored definitions")
        if selected_ac and ter_context is None and any(definitions):
            self._fail("BOOT_AC_TER", "Authenticated TER definitions unavailable")
        ter.reload(*definitions)

        def run_script():
            script = self._script_reader(self._root)
            if script is not None:
                if type(script) is not str:
                    self._fail("BOOT_SCRIPT", "Invalid boot script")
                for line in script.splitlines():
                    line = line.strip()
                    if line:
                        if selected_ac:
                            self._fail("BOOT_AC_SCRIPT", "Authenticated boot script unavailable")
                        outcome = self._cs.execute(line).require_success()
                        if script_output is not None:
                            # Trusted local presentation only, never STATE/logs.
                            script_output(outcome.cso())
        self._scheduler = Scheduler((inputs.step, ter.trigger_step,
                                     ter.event_step, ter.runner_step)
                                    + self._expose.poll_steps()
                                    + ((self._deferred.step,) if self._deferred is not None else ()))
        self._expose.start(before_autostart=run_script)

    def execute(self, line, credential=None):
        if self._phase != "active":
            self._fail("BOOT_LIFECYCLE", "Runtime not active")
        if self._selected_ac:
            return self._cs.execute(line, credential)
        return self._cs.execute(line)

    def step(self):
        if self._phase != "active":
            self._fail("BOOT_LIFECYCLE", "Runtime not active")
        return self._scheduler.step()

    def status(self):
        return self._phase

    def errors(self):
        return self._errors.snapshot()

    def logs(self):
        """Trusted BOOT host inspection, not a public CS command or STATE root."""
        return self._logging.snapshot()

    def _cleanup(self):
        failed = False
        for service in (self._expose, self._deferred, self._mounts):
            if service is not None:
                try:
                    service.close()
                except Exception:
                    failed = True
        if self._access_cleanup is not None:
            cleanup, self._access_cleanup = self._access_cleanup, None
            try:
                cleanup()
            except Exception:
                failed = True
        self._expose = None
        self._deferred = None
        self._mounts = None
        self._scheduler = None
        self._cs = None
        return failed

    def close(self):
        if self._phase == "opening":
            self._fail("BOOT_LIFECYCLE", "BOOT initialization in progress")
        if self._phase == "closed":
            return
        self._phase = "closed"
        if self._cleanup():
            self._fail("BOOT_CLOSE", "Runtime cleanup failed")
