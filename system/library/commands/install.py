# deps: ["HC.CS", "HC.TER"]
# libs: ["ERROR"]
# target: CP
"""Explicit module-owned definition installation; no execution.

Only the ordinary local CP composition selects this command. Library content
is not an admitted routine. The module supplies the source/target relationships;
the existing STATE and TER own publication, validation and runtime admission.
No Python loading, ACL changes, remote ingress or listener startup.
"""
import json
import os
import re
import stat
from pathlib import Path
from system.hc.cs.parser import parse_arguments, parse_line
from system.hc.cs.outcome import success

_RECORD = "$system.install:modules"
_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
_SEGMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_.]*\Z")
_LIMIT = 65536
_VIEW_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*\.tmpl\Z")
_NATIVE_PATH = r"(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*\.cs\Z"
_NATIVE_ROUTINE = re.compile("routines/" + _NATIVE_PATH)
_NATIVE_EXPRESSION = re.compile("expressions/" + _NATIVE_PATH)
_BIND_SEGMENT = re.compile(r"[A-Za-z0-9_-]+\Z")
_MAX_VIEWS = 128
_MAX_VIEW_BYTES = 4 * 1024 * 1024


class InstallDefinitionError(ValueError):
    """Installer-owned, safe diagnostic text; never arbitrary exception data."""


def _module(value):
    return type(value) is str and _NAME.fullmatch(value) is not None


def _owned(value, prefix):
    return (type(value) is str and value.startswith(prefix) and
            all(_SEGMENT.fullmatch(part) and not part.endswith(".")
                for part in value[len(prefix):].split(":")))


def _source(value, kind, module):
    return (_owned(value, "#" + kind + ":system:") or
            _owned(value, "#" + kind + ":" + module + ".") or
            _owned(value, "#" + kind + ":" + module + ":"))


def _routine_source(source):
    return (_owned(source, "#R:system:") or
            (type(source) is str and _NATIVE_ROUTINE.fullmatch(source) is not None))


def _routine_target(module, target):
    prefix = "&MM." + module + "."
    return (type(target) is str and target.startswith(prefix)
            and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z0-9_]+)*", target[len(prefix):]) is not None)


def _expression_target(module, target):
    if type(target) is not str:
        return False
    prefix = "?REST:" + module + ":" if target.startswith("?REST:") else "?" + module + ":"
    return (target.startswith(prefix) and len(target) <= 256
            and all(_BIND_SEGMENT.fullmatch(part) for part in target[len(prefix):].split(":")))


def _rest_binding(module, path, event, events):
    prefix = "/rest/" + module + "/"
    return (type(path) is str and path.startswith(prefix) and len(path) <= 256
            and all(_BIND_SEGMENT.fullmatch(part) for part in path[len(prefix):].split("/"))
            and type(event) is str and event in events)


# REST operation vocabulary; compiled into the existing EXP and TER owners.
_READ_OPERATIONS = frozenset(("list", "browse", "open", "new", "edit", "search",
                              "validate", "refresh", "export"))
_WRITE_OPERATIONS = frozenset(("save", "delete", "copy", "move", "rename",
                               "reorder", "replace", "import", "play", "pause", "stop"))
_NATIVE_READ = {"list": "ls", "browse": "ls", "open": "get", "new": "get",
                "edit": "get", "refresh": "get", "export": "get",
                "validate": "run.validate"}
_NATIVE_SOURCE = "@native.rest"


def _operation_symbol(value):
    # Fixed, concrete owner-selected address; never a request-supplied operand.
    return (type(value) is str and len(value) <= 256
            and re.fullmatch(r"[$#&][A-Za-z0-9_.]+(?::[A-Za-z0-9_.]+)*", value)
            and not value.startswith(("$system.", "$system:", "#REST:"))
            and value not in ("#REST", "$system"))


def _operation_lines(module, op, args, plan):
    if type(args) is not list:
        raise InstallDefinitionError("Native REST operation operands must be an array")
    if op in _NATIVE_READ and len(args) == 1 and _operation_symbol(args[0]):
        if op != "validate" or args[0].startswith("&"):
            return _NATIVE_READ[op] + " " + args[0]
    if op in ("save", "replace", "import") and len(args) == 1 and _operation_symbol(args[0]):
        return "cp #REST:" + module + ":" + op + " " + args[0]
    if op == "delete" and len(args) == 1 and _operation_symbol(args[0]):
        return "delete " + args[0]
    if op == "copy" and len(args) == 2 and all(_operation_symbol(x) for x in args):
        return "cp " + " ".join(args)
    if op in ("play", "stop") and len(args) == 1 and type(args[0]) is str and args[0] in plan["runners"]:
        return ("run.start " if op == "play" else "run.stop ") + args[0]
    raise InstallDefinitionError("Unsupported native REST operation or operands: " + op)


def _operation_resources(module, plan):
    """Compile explicit registration into the SAME installer definitions.

    Native actions are ordinary fixed CS lines. Overrides select already
    declared owned EXP/event definitions (including routines using dispatch).
    No payload can select a target, implementation, or command.
    """
    operations = plan.get("rest_operations", {})
    if type(operations) is not dict or len(operations) > 20:
        raise InstallDefinitionError("Invalid REST operation registration")
    effective = dict(plan)
    for field in ("routines", "events", "runners", "expressions", "rest_events"):
        effective[field] = dict(plan.get(field, {}))
    lines = {}
    for op, spec in operations.items():
        if (op not in _READ_OPERATIONS | _WRITE_OPERATIONS or type(spec) is not dict
                or set(spec) not in ({"native"}, {"override"})):
            raise InstallDefinitionError("Invalid REST operation registration")
        path = "/rest/" + module + "/" + op
        expression = "?REST:" + module + ":" + op
        if path in plan.get("rest_events", {}):
            raise InstallDefinitionError("Duplicate REST operation route: " + op)
        if "override" in spec:
            ref = spec["override"]
            if op in _READ_OPERATIONS:
                if ref != expression or ref not in plan.get("expressions", {}):
                    raise InstallDefinitionError("Read override must select its owned REST expression")
            else:
                if type(ref) is not str or ref not in plan["events"] or expression in plan.get("expressions", {}):
                    raise InstallDefinitionError("Write override must select an owned event")
                effective["rest_events"][path] = ref
            continue
        if expression in plan.get("expressions", {}):
            raise InstallDefinitionError("Native REST operation collides with expression: " + op)
        line = _operation_lines(module, op, spec["native"], plan)
        if op in _READ_OPERATIONS:
            effective["expressions"][expression] = _NATIVE_SOURCE
            lines[expression] = line
        else:
            name = module + ":rest_" + op
            target = "&MM." + module + ".rest_" + op
            if (name in plan["events"] or name in plan["runners"]
                    or target in plan["routines"]):
                raise InstallDefinitionError("Native REST operation collides with TER definition")
            effective["routines"][target] = _NATIVE_SOURCE
            effective["runners"][name] = target
            effective["events"][name] = name
            effective["rest_events"][path] = name
            lines[target] = line
    return effective, lines


def _plan(module, value):
    fields = {"module", "version", "routines", "prompts", "events", "runners"}
    if (not _module(module) or type(value) is not dict or
            value.get("module") != module or type(value.get("version")) is not int):
        raise InstallDefinitionError("Invalid module installation definition")
    version = value["version"]
    if version == 2:
        fields |= {"views", "components"}
        fields.update(key for key in ("site", "expressions", "rest_events", "rest_operations") if key in value)
    if version not in (1, 2) or set(value) != fields:
        raise InstallDefinitionError("Invalid module installation definition")
    if version == 2:
        views, components = value["views"], value["components"]
        if "site" in value and (value["site"] != module or "index.tmpl" not in views):
            raise InstallDefinitionError("Invalid owned SITE target")
        if (type(views) is not list or not 1 <= len(views) <= _MAX_VIEWS
                or any(type(name) is not str or not _VIEW_NAME.fullmatch(name) for name in views)
                or len(set(views)) != len(views)
                or type(components) is not list or len(components) > 64
                or any(not _module(name) or name == module for name in components)
                or len(set(components)) != len(components)):
            raise InstallDefinitionError("Invalid explicit module view/component selection")
    routines, prompts, events, runners = (value[k] for k in ("routines", "prompts", "events", "runners"))
    if (type(routines) is not dict or (version == 1 and not routines) or len(routines) > 256 or
            type(prompts) is not list or len(prompts) > 256 or
            type(events) is not dict or len(events) > 256 or
            type(runners) is not dict or len(runners) > 256):
        raise InstallDefinitionError("Invalid module definition collection")
    prefix = module + ":"
    if (any(not _routine_target(module, target) or not _routine_source(source)
            for target, source in routines.items()) or
            any(not _source(source, "P", module) for source in prompts) or
            len(set(prompts)) != len(prompts) or
            any(not _owned(name, prefix) or type(target) is not str or target not in routines
                for name, target in runners.items()) or
            any(not _owned(name, prefix) or type(target) is not str or target not in runners
                for name, target in events.items())):
        raise InstallDefinitionError("Invalid module ownership or reference")
    expressions, rest_events = value.get("expressions", {}), value.get("rest_events", {})
    if (type(expressions) is not dict or len(expressions) > 256
            or any(not _expression_target(module, target) or type(source) is not str
                   or not _NATIVE_EXPRESSION.fullmatch(source)
                   for target, source in expressions.items())
            or type(rest_events) is not dict or len(rest_events) > 256
            or any(not _rest_binding(module, path, event, events)
                   for path, event in rest_events.items())):
        raise InstallDefinitionError("Invalid owned EXP or REST event binding")
    _operation_resources(module, value)
    return value


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InstallDefinitionError("Duplicate install definition member")
        result[key] = value
    return result


def read_plan(root, module):
    if not _module(module):
        raise InstallDefinitionError("Invalid module identity")
    path = Path(root).resolve()
    for part in ("library", "metamodules", module):
        path = path / part
        if path.is_symlink() or not path.is_dir():
            raise InstallDefinitionError("Module not installed on filesystem")
    fd = os.open(path / "install.json", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > _LIMIT:
            raise InstallDefinitionError("Unsafe module install definition")
        raw = stream.read(_LIMIT + 1)
    if len(raw) > _LIMIT:
        raise InstallDefinitionError("Module install definition too large")
    return _plan(module, json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs))



def _component_order(roots, lookup):
    """One bounded component DAG for named and catalog installation."""
    plans, ordered, visiting = {}, [], set()

    def visit(name, depth, component=False):
        if name in visiting or depth >= 32:
            raise InstallDefinitionError("Invalid MetaModule component cycle/depth: " + name)
        if name in plans:
            if component and plans[name]["version"] != 2:
                raise InstallDefinitionError("Missing selected view component: " + name)
            return
        if not _module(name) or name in ("all", "module", "metamodule"):
            raise InstallDefinitionError("Invalid MetaModule package identity: " + name)
        if len(plans) + len(visiting) >= 256:
            raise InstallDefinitionError("MetaModule component closure exceeds bounds")
        visiting.add(name)
        plan = lookup(name)
        if component and plan["version"] != 2:
            raise InstallDefinitionError("Missing selected view component: " + name)
        for child in plan.get("components", ()):
            visit(child, depth + 1, component=True)
        visiting.remove(name)
        plans[name] = plan
        ordered.append((name, plan))

    for name in roots:
        visit(name, 0)
    return ordered


def _all_plans(root):
    """Select the local catalog explicitly; use the ordinary component DAG."""
    directory = Path(root).resolve()
    for part in ("library", "metamodules"):
        directory = directory / part
        if directory.is_symlink() or not directory.is_dir():
            raise InstallDefinitionError("MetaModule catalog unavailable")
    plans = {}
    for entry in sorted(directory.iterdir()):
        if entry.is_symlink():
            raise InstallDefinitionError("Linked MetaModule catalog entry")
        if not entry.is_dir() or not os.path.lexists(entry / "install.json"):
            continue
        name = entry.name
        if name in ("all", "module", "metamodule") or not _module(name):
            raise InstallDefinitionError("Invalid MetaModule catalog identity")
        if len(plans) >= 256:
            raise InstallDefinitionError("MetaModule catalog exceeds bounds")
        plans[name] = read_plan(root, name)
    if not plans:
        raise InstallDefinitionError("No MetaModule packages selected")

    def lookup(name):
        if name not in plans:
            raise InstallDefinitionError("Missing selected MetaModule component: " + name)
        return plans[name]

    return _component_order(sorted(plans), lookup)


def _selected_plans(root, module):
    return _component_order((module,), lambda name: read_plan(root, name))


def _record_plan(module, record):
    if type(record) is not dict:
        raise InstallDefinitionError("Invalid installed module record")
    if record.get("version") == 2:
        plan = _plan(module, {k: v for k, v in record.items() if k != "view_snapshots"})
        views = record.get("view_snapshots")
        if (type(views) is not dict or set(views) != set(plan["views"])
                or any(type(raw) is not str or not raw or len(raw.encode("utf-8")) > _LIMIT
                       for raw in views.values())):
            raise InstallDefinitionError("Invalid installed view snapshots")
        return plan
    return _plan(module, record)


def guard_metadata_write(errors, ref, context=None):
    """Installer-controlled registry and reserved operation-map namespace."""
    if (ref == _RECORD or ref.startswith(_RECORD + ":")
            or (ref.startswith("#MM.") and ":" in ref
                and ref.split(":", 2)[1] == "operations")):
        errors.fail("INSTALL_DEFINITION", "Installation metadata is owner-controlled",
                    "INSTALL", cs=context)


def _records(state):
    present, value = state.get_entry(_RECORD)
    if not present:
        return {}
    if type(value) is not dict or len(value) > 256:
        raise InstallDefinitionError("Invalid installed module records")
    for module, record in value.items():
        _record_plan(module, record)
    return value


def _view_selection(records, module):
    """Project only the installed component closure into a View selection."""
    def lookup(name):
        if name not in records:
            raise InstallDefinitionError("Missing installed MetaModule component: " + name)
        plan = _record_plan(name, records[name])
        if plan["version"] != 2:
            raise InstallDefinitionError("Component has no installed view contract")
        return plan

    templates, total = {}, 0
    for name, _ in _component_order((module,), lookup):
        for path, raw in records[name]["view_snapshots"].items():
            total += len(raw.encode("utf-8"))
            if len(templates) >= _MAX_VIEWS or total > _MAX_VIEW_BYTES:
                raise InstallDefinitionError("Installed view selection exceeds bounds")
            templates[name + "/" + path] = raw
    return templates


def installed_views(records, module):
    """Detached installed .tmpl selection for a trusted View host."""
    if type(records) is not dict or len(records) > 256 or not _module(module):
        raise InstallDefinitionError("Invalid installed module selection")
    return _view_selection(records, module)


def _read_views(root, module, names):
    # Read the selected MetaModule's own definition sources, not a global
    # view directory. The explicit local installer still owns admission.
    directory = Path(root).resolve()
    for part in ("library", "metamodules", module, "views"):
        directory = directory / part
        if directory.is_symlink() or not directory.is_dir():
            raise InstallDefinitionError("Missing selected MetaModule views directory")
    result = {}
    for name in names:
        try:
            fd = os.open(directory / name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        except OSError:
            raise InstallDefinitionError("Selected view source unavailable: " + name) from None
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > _LIMIT:
                raise InstallDefinitionError("Unsafe MetaModule view source")
            raw = stream.read(_LIMIT + 1)
        if not raw or len(raw) > _LIMIT:
            raise InstallDefinitionError("Invalid MetaModule view source size")
        result[name] = raw.decode("utf-8")
    return result


def _read_native_cs(root, module, source, native_library):
    # Source placement has already passed the exact kind-specific plan grammar.
    # LIB owns native decoding, bounded safe file access and hierarchy.
    folder, relative = source.split("/", 1)
    directory = Path(root).resolve()
    for part in ("library", "metamodules", module, folder):
        directory = directory / part
        if directory.is_symlink() or not directory.is_dir():
            raise InstallDefinitionError("Missing selected MetaModule " + folder + " directory")
    if not callable(native_library):
        raise InstallDefinitionError("Native CS LIB capability not selected")
    adapter = native_library(str(directory), "R", suffix=".cs")
    try:
        found, lines = adapter.get_entry(relative[:-3].replace("/", ":"))
        if not found or not lines:
            raise InstallDefinitionError("Missing or empty MetaModule CS source")
        return lines
    finally:
        adapter.close()


def _validate_expression(line, effect):
    if not callable(effect):
        raise InstallDefinitionError("EXP validation capability not selected")
    try:
        name, _ = parse_line(line)
    except ValueError:
        raise InstallDefinitionError("Invalid single-line expression") from None
    if effect(name) not in ("read", "compute", "result"):
        raise InstallDefinitionError("Expression command effect not admitted")
    return line


def _expression_targets(records):
    targets = set()
    for module, record in records.items():
        plan, _ = _operation_resources(module, _record_plan(module, record))
        for target in plan.get("expressions", {}):
            if target in targets:
                raise InstallDefinitionError("Duplicate installed expression owner")
            targets.add(target)
    return targets


def _check_expressions(records, store, effect, staged=None):
    staged = {} if staged is None else staged
    targets = _expression_targets(records)
    native = {}
    for module, record in records.items():
        native.update(_operation_resources(module, _record_plan(module, record))[1])
    if targets and store is None:
        raise InstallDefinitionError("Selected EXP library required for installed definitions")
    for target in sorted(targets):
        if target in staged:
            value = staged[target]
        else:
            found, value = store.get_entry(target[1:])
            if not found:
                raise InstallDefinitionError("Missing installed expression: " + target)
        _validate_expression(value, effect)
        if target in native and value != native[target]:
            raise InstallDefinitionError("Native REST expression differs: " + target)


def rest_module_selection(modules):
    if (type(modules) is not list or not modules or len(modules) > 256
            or any(not _module(module) for module in modules)
            or len(set(modules)) != len(modules)):
        raise InstallDefinitionError("Invalid REST module selection")
    return tuple(modules)


def installed_rest_bindings(state, modules):
    """Exact selected package closure for trusted REST transport startup."""
    modules = rest_module_selection(modules)
    records = _records(state)
    reads, posts = set(), {}
    for module in modules:
        if module not in records:
            raise InstallDefinitionError("REST module not installed: " + module)
        plan, _ = _operation_resources(module, _record_plan(module, records[module]))
        module_reads = {"/rest/" + ref[len("?REST:"):].replace(":", "/")
                        for ref in plan["expressions"] if ref.startswith("?REST:")}
        if not module_reads and not plan["rest_events"]:
            raise InstallDefinitionError("REST module bindings not declared: " + module)
        reads.update(module_reads)
        for path, event in plan["rest_events"].items():
            if path in posts:
                raise InstallDefinitionError("Duplicate installed REST event binding")
            posts[path] = event
    return frozenset(reads), posts


def _additive_bindings(old, new):
    # Existing definitions never change ownership or disappear during upgrade.
    return (old.get("version") == new.get("version") == 2
            and all(new.get(field, {}).get(key) == value
                    for field in ("expressions", "rest_events", "rest_operations")
                    for key, value in old.get(field, {}).items()))


def _initial_routine_addition(old, new):
    return (old.get("version") == new.get("version") == 2
            and all(not old[key] for key in ("routines", "events", "runners"))
            and bool(new["routines"]))


def _view_only_routine_upgrade(old, new):
    # Explicit reinstall may activate previously absent, module-owned routines
    # without changing any existing view, prompt, component or SITE selection.
    return (_initial_routine_addition(old, new)
            and {k: v for k, v in old.items() if k not in ("routines", "events", "runners")}
                == {k: v for k, v in new.items() if k not in ("routines", "events", "runners")})


def _definitions(state, records, staged=None):
    staged = {} if staged is None else staged
    events, runners = {}, {}
    for module, record in sorted(records.items()):
        plan, native = _operation_resources(module, _record_plan(module, record))
        if plan["version"] == 2:
            _view_selection(records, module)
        for name, target in plan["runners"].items():
            if target in staged:
                routine = staged[target]
            else:
                found, routine = state.get_entry(target)
                if not found:
                    raise InstallDefinitionError("Missing installed routine")
            if type(routine) is not list or not routine:
                raise InstallDefinitionError("Invalid installed routine")
            if target in native and routine != [native[target]]:
                raise InstallDefinitionError("Native REST routine differs: " + target)
            runners[name] = routine
        events.update(plan["events"])
    return {}, events, runners


def installed_definitions(state, *, expression_store=None, expression_effect=None):
    """Restore explicit definitions, never re-read package source at boot."""
    records = _records(state)
    store = expression_store("R") if callable(expression_store) and _expression_targets(records) else None
    try:
        _check_expressions(records, store, expression_effect)
        return _definitions(state, records)
    finally:
        if store is not None:
            store.close()


def publish_routine(errors, state, ter, target, value, context, *, validate_parent=None):
    """Publish active STATE arrays; refresh selected routine snapshots."""
    if type(value) is not list:
        errors.fail("CS_ARGUMENT", "Routine requires an array", "CS.BASIC", cs=context)
    records = _records(state)
    admitted = any(target in _operation_resources(module, record)[0]["routines"]
                   for module, record in records.items())
    if any(target in _operation_resources(module, record)[1] for module, record in records.items()):
        errors.fail("INSTALL_DEFINITION", "Native REST routine requires an explicit override", "INSTALL", cs=context)
    if admitted or (target.startswith("&MM.") and value):
        ter.validate_routine(value)
    if validate_parent is not None:
        validate_parent(target, value)
    if not admitted:
        state.set(target, value)
        return success()
    definitions = _definitions(state, records, {target: value})
    for routine in definitions[2].values():
        ter.validate_routine(routine)
    present, previous = state.get_entry(target)
    state.set(target, value)
    try:
        # TER takes an atomic new snapshot; already admitted work is untouched.
        ter.reload(*definitions)
    except Exception:
        if present:
            state.set(target, previous)
        else:
            state.delete(target)
        raise
    return success()


def guard_routine_delete(errors, state, target, context):
    """Prevent dangling installed or explicitly nested routine references."""
    if any(target in _operation_resources(module, record)[0]["routines"]
           for module, record in _records(state).items()):
        errors.fail("INSTALL_DEFINITION", "Routine is selected by an installed MetaModule: " + target,
                    "INSTALL", cs=context)
    for ref in state.list_references("&"):
        if ref == target:
            continue
        present, lines = state.get_entry(ref)
        if not present or type(lines) is not list:
            continue
        for line in lines:
            try:
                head, raw = parse_line(line)
            except (TypeError, ValueError):
                continue
            if head == "run" and raw.strip() == target:
                errors.fail("INSTALL_DEFINITION", "Routine is referenced by " + ref,
                            "INSTALL", cs=context)


def bind(errors, state, ter, root, resolve_view=None, site_enabled=False, *,
         prepare_chat=None, expression_store=None, expression_effect=None, native_library=None):
    def handle(raw, context, selected_plan=None):
        created = []
        replaced = {}
        updated = []
        record_written = False
        previous = None
        undo_chat = None
        exp_store = None
        created_expressions = {}
        phase = "installation arguments"
        try:
            args = parse_arguments(raw, min_args=1, max_args=3)
            if args[0] == "module":
                raise InstallDefinitionError("UserModule installation requires the selected executable module owner")
            if args[0] == "metamodule":
                args = args[1:]
                if not args or args[0] == "all":
                    raise InstallDefinitionError("Exact MetaModule identity required")
            elif args[0] != "all":
                raise InstallDefinitionError("Use install metamodule <identity> or install all")
            module = args[0]
            upgrade = len(args) == 2 and args[1] == "site"
            compose = len(args) == 2 and args[1] == "composition"
            if len(args) > 2 or (len(args) == 2 and not (upgrade or compose)):
                raise InstallDefinitionError("Invalid installation migration")
            if selected_plan is None:
                phase = "MetaModule component admission"
                if module == "all":
                    if len(args) != 1:
                        raise InstallDefinitionError("install all does not perform migrations")
                    plans = _all_plans(root)
                else:
                    plans = _selected_plans(root, module)
                    if (upgrade or compose) and module not in _records(state):
                        raise InstallDefinitionError("No installed MetaModule selected for migration")
                if not site_enabled and any("site" in plan for _, plan in plans):
                    raise InstallDefinitionError("Selected #SITE mount required for MetaModule installation")
                installed = []
                routine_count = 0
                # Resolve the full graph before writes. Each package uses the
                # same publication path. Earlier successful packages remain
                # installed if later publication fails.
                for name, plan in plans:
                    phase = "install component: " + name
                    invocation = "metamodule " + name
                    if name == module and (upgrade or compose):
                        invocation += " " + args[1]
                    result = handle(invocation, context, selected_plan=plan).require_success().value
                    installed.append(name)
                    routine_count += result["routines"]
                if module == "all":
                    return success({"module": "all", "modules": installed,
                                    "routines": routine_count, "installed": True})
                return success(dict(result, modules=installed))
            phase = "module installation definition"
            plan = selected_plan
            if "site" in plan and not site_enabled:
                errors.fail("INSTALL_DEFINITION",
                    "Selected #SITE mount required; provision the SITE owner configuration and restart AIGMos",
                    "INSTALL", cs=context)
            phase = "installed module records"
            previous = _records(state)
            record = dict(plan)
            if plan["version"] == 2:
                phase = "selected view sources"
                if not callable(resolve_view):
                    raise InstallDefinitionError("View installation capability not selected")
                record["view_snapshots"] = _read_views(root, module, plan["views"])
            phase = "installation migration admission"
            if module in previous and previous[module] != record:
                old = previous[module]
                view_fields = {"views", "view_snapshots"}
                # Explicit SITE upgrade may also activate previously absent
                # native routines, the same narrow transition already admitted
                # by _view_only_routine_upgrade when views are unchanged.
                routine_fields = {"routines", "events", "runners"}
                addition_fields = routine_fields if _initial_routine_addition(old, record) else set()
                binding_fields = {"expressions", "rest_events", "rest_operations"} if _additive_bindings(old, record) else set()
                site_fields = view_fields | addition_fields | binding_fields
                site_change = (old.get("site") == record.get("site") == module
                    and set(old["views"]).issubset(record["views"])
                    and {k:v for k,v in old.items() if k not in site_fields} ==
                        {k:v for k,v in record.items() if k not in site_fields})
                site_upgrade = upgrade and site_change
                composition_fields = view_fields | {"components"} | addition_fields | binding_fields
                composition_upgrade = (compose and old.get("version") == record.get("version") == 2
                    and "site" not in old and "site" not in record
                    and set(old["components"]).issubset(record["components"])
                    and set(old["views"]).issubset(record["views"])
                    and {k:v for k,v in old.items() if k not in composition_fields} ==
                        {k:v for k,v in record.items() if k not in composition_fields}
                    and all(record["view_snapshots"].get(k) == v for k,v in old["view_snapshots"].items()))
                if not site_upgrade and not composition_upgrade and not _view_only_routine_upgrade(old, record):
                    if not upgrade and site_change:
                        raise InstallDefinitionError("Existing SITE changed; use install metamodule " + module + " site")
                    if upgrade:
                        raise InstallDefinitionError("Installed plan changed outside permitted SITE view upgrade")
                    raise InstallDefinitionError("An explicit migration is required")
            if compose and module not in previous:
                raise InstallDefinitionError("No installed composition selected for migration")
            if upgrade and (module not in previous or plan.get("site") != module):
                raise InstallDefinitionError("No installed SITE selected for migration; use ordinary install for a new module")
            records = dict(previous, **{module: record})
            if len(records) > 256:
                raise InstallDefinitionError("Installed module limit")
            if sum(len(raw.encode("utf-8")) for row in records.values()
                   for raw in row.get("view_snapshots", {}).values()) > _MAX_VIEW_BYTES:
                raise InstallDefinitionError("Installed view storage exceeds bounds")
            if plan["version"] == 2:
                phase = "installed component selection"
                templates = _view_selection(records, module)
                # Reuse the same include resolver and layout parser as all Views.
                for path in plan["views"]:
                    phase = "view template validation: " + path
                    resolve_view(templates, module + "/" + path)
            plan, native_lines = _operation_resources(module, plan)
            staged = {}
            missing = []
            for target, source in plan["routines"].items():
                phase = "selected routine: " + target
                if source == _NATIVE_SOURCE:
                    routine = [native_lines[target]]
                elif _NATIVE_ROUTINE.fullmatch(source):
                    routine = _read_native_cs(root, module, source, native_library)
                else:
                    found, routine = state.get_entry(source)
                    if not found or type(routine) is not list:
                        raise InstallDefinitionError("Missing routine library definition")
                    # Explicit library source is copied into the active array.
                    # No execution through the library address.
                ter.validate_routine(routine)
                found, existing = state.get_entry(target)
                if found and existing != routine:
                    if source == _NATIVE_SOURCE or previous.get(module, {}).get("routines", {}).get(target) != source:
                        raise InstallDefinitionError("Existing unowned routine differs: " + target)
                    # Installed files belong to the editor after admission.
                    # Reinstall prepares missing definitions, never replaces edits.
                    ter.validate_routine(existing)
                    routine = existing
                if not found:
                    missing.append(target)
                staged[target] = routine
            phase = "selected prompt resources"
            for source in plan["prompts"]:
                found, prompt = state.get_entry(source)
                if not found or type(prompt) is not str:
                    raise InstallDefinitionError("Missing prompt library definition")
            phase = "selected expression resources"
            staged_expressions, missing_expressions = {}, {}
            if _expression_targets(records):
                if not callable(expression_store):
                    raise InstallDefinitionError("Selected EXP library required")
                exp_store = expression_store("RW" if plan.get("expressions") else "R")
            for target, source in plan.get("expressions", {}).items():
                phase = "selected expression: " + target
                lines = ([native_lines[target]] if source == _NATIVE_SOURCE else
                         _read_native_cs(root, module, source, native_library))
                if len(lines) != 1:
                    raise InstallDefinitionError("Expression must contain exactly one CS line")
                line = _validate_expression(lines[0], expression_effect)
                found, existing = exp_store.get_entry(target[1:])
                if found and existing != line:
                    raise InstallDefinitionError("Existing expression differs; explicit migration required: " + target)
                if not found:
                    missing_expressions[target] = line
                staged_expressions[target] = line
            phase = "installed expression admission"
            _check_expressions(records, exp_store, expression_effect, staged_expressions)
            phase = "TER definition admission"
            definitions = _definitions(state, records, staged)
            # Check every runner before the first write, including earlier
            # installations. TER.reload publishes only a validated candidate.
            for routine in definitions[2].values():
                ter.validate_routine(routine)
            site_missing = {}
            if "site" in plan:
                # Preserve the selected installed includes under the owning SITE root.
                selected = {path[len(module)+1:] if path.startswith(module + "/") else path: raw
                            for path, raw in templates.items()}
                for path, raw in selected.items():
                    target = "#SITE:" + module + ":" + path.replace("/", ":")
                    phase = "SITE snapshot: " + path
                    found, existing = state.get_entry(target)
                    if not found:
                        site_missing[target] = raw
                    elif module not in previous and existing != raw:
                        raise InstallDefinitionError("Existing SITE source requires explicit migration")
                    elif upgrade and existing != raw:
                        old_raw = previous[module]["view_snapshots"].get(path)
                        if old_raw is None or existing != old_raw:
                            raise InstallDefinitionError("Published SITE has local edits; migrate manually")
                        replaced[target] = existing
                        site_missing[target] = raw
            phase = "selected BOT declaration"
            chat_apply = prepare_chat(module) if callable(prepare_chat) else None
            if (module in previous and previous[module] == record
                    and not missing and not site_missing and not missing_expressions):
                if chat_apply is not None:
                    phase = "BOT publication"
                    undo_chat = chat_apply()
                return success({"module": module, "routines": len(staged), "installed": True})
            phase = "SITE publication"
            for target, raw in site_missing.items():
                state.set(target, raw)
                if target not in replaced:
                    created.append(target)
                else:
                    updated.append(target)
            phase = "routine publication"
            for target in missing:
                state.set(target, staged[target])
                created.append(target)
            phase = "expression publication"
            for target, line in missing_expressions.items():
                key = target[1:]
                found, existing = exp_store.get_entry(key)
                if found:
                    raise InstallDefinitionError("Expression appeared during installation: " + target)
                created_expressions[key] = line
                exp_store.set(key, line)
            if chat_apply is not None:
                phase = "BOT publication"
                undo_chat = chat_apply()
            phase = "installed record publication"
            state.set(_RECORD, records)
            record_written = True
            phase = "TER reload"
            ter.reload(*definitions)
            return success({"module": module, "routines": len(staged), "installed": True})
        except Exception as error:
            # Recover ordinary failed publication; never claim an atomic
            # transaction across separate STATE writes or a process crash.
            if undo_chat is not None:
                undo_chat()
            if record_written:
                if previous:
                    state.set(_RECORD, previous)
                else:
                    state.delete(_RECORD)
            for target in reversed(created):
                state.delete(target)
            for target in reversed(updated):
                state.set(target, replaced[target])
            for key, line in reversed(tuple(created_expressions.items())):
                found, current = exp_store.get_entry(key)
                if found and current == line:
                    exp_store.delete(key)
            if isinstance(error, (OSError, ValueError)):
                reason = (str(error) if isinstance(error, InstallDefinitionError) else
                          "filesystem operation rejected" if isinstance(error, OSError) else "validation rejected")
                errors.fail("INSTALL_DEFINITION", phase + ": " + reason, "INSTALL", cs=context)
            raise
        finally:
            if exp_store is not None:
                exp_store.close()
    return handle
