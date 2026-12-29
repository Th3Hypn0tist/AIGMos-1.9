# deps: ["BOOT", "HC.CS", "DWH", "AC", "IAM", "MEM", "SQLITE"]
# libs: ["ERROR", "EXP", "REST"]
# target: CP
"""Explicit CP foundation composition, not a second runtime.

Returns the existing Boot instance. The deployment owns configuration,
canonical declarations, session verification, persistence and dependency
checks. No generated grants, discovered plugins, implicit listeners or
automatic remote services. The build selection is trusted Python, not
executable configuration or a public CS command.
"""
from system.boot import Boot
from system.cm.dwh.state import DWHState
from system.cm.dwh.cw import CWAccess, CW_INTERFACE
from system.lib.expressions import Expressions
from system.library.commands.basic import register as basic
from system.library.commands.cw import register as cw_commands
from system.library.adapters.mem import create_adapter as mem
from system.library.adapters.sqlite import create_adapter as sqlite, sqlite_binding_keys
from system.library.adapters.psql_cw import create_adapter as psql_cw
from system.library.adapters.psql import create_adapter as psql
from system.cm.accesscore.activation_cp import persist_activation


def build(root, standard, required, basic_mount, *, security, declare_state,
          restore, check_dependencies, cw_mounts=(), declare_cw=None,
          validate_batch=None, expression_sources=None, expression_resource=None,
          authenticated_expose_setup=None, ter_context_setup=None,
          select_psql=False, adapter_extensions=None, owners=None,
          input_sources=None, reader=None, script_reader=None,
          deferred_setup=None, authenticated_expose_control=None, expose_clock=None):
    """Build selected secured CP foundation; caller invokes start/close.

    security is the explicitly provisioned SecurityComposition instance.
    All selected feature providers are trusted installation interfaces.
    PostgreSQL dependencies are loaded only by selected adapter factories.
    No CW mount receives the generic storage profile.
    """
    if (not callable(security) or not callable(getattr(security, "register_management", None))
            or not callable(declare_state) or not callable(restore)
            or not callable(check_dependencies)
            or type(cw_mounts) not in (tuple, list)
            or type(select_psql) is not bool):
        raise ValueError("Invalid selected foundation")
    cw_mounts = tuple(cw_mounts)
    if (len(set(cw_mounts)) != len(cw_mounts)
            or any(type(name) is not str or not name.startswith("#") for name in cw_mounts)
            or (cw_mounts and not callable(declare_cw))
            or (not cw_mounts and (declare_cw is not None or validate_batch is not None))
            or (validate_batch is not None and not callable(validate_batch))):
        raise ValueError("Invalid CW selection")
    if (expression_sources is None) != (expression_resource is None):
        raise ValueError("Incomplete EXP selection")
    if expression_sources is not None and (type(expression_sources) is not dict
                                           or not callable(expression_resource)):
        raise ValueError("Invalid EXP selection")
    sources = None if expression_sources is None else dict(expression_sources)
    factories = {"mem": (mem, ("storage", "navigation")),
                 "sqlite": (sqlite, ("storage", "navigation"), sqlite_binding_keys)}
    if select_psql:
        factories["psql"] = (psql, ("storage", "navigation"))
    if cw_mounts:
        factories["psql_cw"] = (psql_cw, ("cw",))
    if adapter_extensions is not None:
        if type(adapter_extensions) is not dict or set(factories).intersection(adapter_extensions):
            raise ValueError("Conflicting adapter selection")
        factories.update(adapter_extensions)

    def state_setup(config, components, state, errors):
        return DWHState(state, declare_state, errors)

    def commands(registry, state, ter, expose, config, components, errors, execute, authorize):
        expressions = None
        if sources is not None:
            expressions = Expressions(config.get("exp"), sources, execute,
                                      authorize, expression_resource, errors)
        elif "exp" in config:
            errors.fail("BOOT_DEPENDENCY", "EXP configured but not selected", "BOOT")
        names = basic(registry, errors, state, ter, expose, expressions)
        if authenticated_expose_control is not None:
            from system.library.commands.expose_control import register as register_expose
            register_expose(registry, errors, expose)
        security.register_management(registry, errors)
        return names

    def mounted(registry, mounts, errors, authorize, restricted):
        caps = {}
        for name in cw_mounts:
            identity, _, suffix = mounts.resolve_typed(name, "cw", "psql_cw")
            if identity != name or suffix:
                errors.fail("BOOT_DEPENDENCY", "CW mount not exactly bound", "BOOT")
            caps[name] = CWAccess(mounts, name, declare_cw, authorize,
                                  restricted, errors, validate_batch)
        cw_commands(registry, errors, caps)

    def dependencies(config, components):
        # This protected foundation never runs in disabled-AC mode.
        return (config.get("ac", {}).get("enabled") is True
                and check_dependencies(config, components) is True)

    return Boot("CP", root, standard, tuple(set(required).union(cw_mounts)),
                basic_mount, factories, None, restore, dependencies,
                owners=owners, input_sources=input_sources,
                reader=reader, script_reader=script_reader,
                access_setup=security, persist_activation=persist_activation,
                contextual_command_setup=commands, state_setup=state_setup,
                ter_context_setup=ter_context_setup,
                authenticated_expose_setup=authenticated_expose_setup,
                authenticated_expose_control=authenticated_expose_control,
                expose_clock=expose_clock,
                mounted_command_setup=mounted if cw_mounts else None,
                adapter_interfaces={"cw": CW_INTERFACE} if cw_mounts else None,
                deferred_setup=deferred_setup)
