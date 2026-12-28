# deps: ["HC.CS", "HC.TER"]
# libs: ["ERROR"]
# target: CP
"""Explicit module-owned definition installation; no discovery or execution.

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
from system.hc.cs.parser import parse_arguments
from system.hc.cs.outcome import success

_RECORD = "$system.install:modules"
_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
_SEGMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_.]*\Z")
_LIMIT = 65536
_VIEW_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*\.tmpl\Z")
_NATIVE_ROUTINE = re.compile(r"routines/[A-Za-z0-9][A-Za-z0-9_.-]*\.cs\Z")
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


def _routine_source(source, module, version):
    return (_source(source, "R", module) or
            (version == 2 and type(source) is str and _NATIVE_ROUTINE.fullmatch(source) is not None))


def _plan(module, value):
    fields = {"module", "version", "routines", "prompts", "events", "runners"}
    if (not _module(module) or type(value) is not dict or
            value.get("module") != module or type(value.get("version")) is not int):
        raise InstallDefinitionError("Invalid module installation definition")
    version = value["version"]
    if version == 2:
        fields |= {"views", "components"}
        if "site" in value:
            fields.add("site")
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
    if (any(not _owned(target, "&" + prefix) or not _routine_source(source, module, version)
            for target, source in routines.items()) or
            any(not _source(source, "P", module) for source in prompts) or
            len(set(prompts)) != len(prompts) or
            any(not _owned(name, prefix) or type(target) is not str or target not in routines
                for name, target in runners.items()) or
            any(not _owned(name, prefix) or type(target) is not str or target not in runners
                for name, target in events.items())):
        raise InstallDefinitionError("Invalid module ownership or reference")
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
    """Only explicit installed component closure; never discover providers."""
    templates, visited = {}, set()
    total = 0

    def visit(name, stack):
        nonlocal total
        if name in stack or len(stack) >= 32:
            raise InstallDefinitionError("Invalid MetaModule component cycle/depth")
        if name in visited:
            return
        if name not in records:
            raise InstallDefinitionError("Component must be installed explicitly first")
        record = records[name]
        plan = _record_plan(name, record)
        if plan["version"] != 2:
            raise InstallDefinitionError("Component has no installed view contract")
        for child in plan["components"]:
            visit(child, stack + (name,))
        for path, raw in record["view_snapshots"].items():
            total += len(raw.encode("utf-8"))
            if len(templates) >= _MAX_VIEWS or total > _MAX_VIEW_BYTES:
                raise InstallDefinitionError("Installed view selection exceeds bounds")
            templates[name + "/" + path] = raw
        visited.add(name)

    visit(module, ())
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


def _read_native_routine(root, module, source):
    directory = Path(root).resolve()
    for part in ("library", "metamodules", module, "routines"):
        directory = directory / part
        if directory.is_symlink() or not directory.is_dir():
            raise InstallDefinitionError("Missing selected MetaModule routines directory")
    fd = os.open(directory / source.split("/")[1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > _LIMIT:
            raise InstallDefinitionError("Unsafe MetaModule routine source")
        raw = stream.read(_LIMIT + 1)
    if not raw or len(raw) > _LIMIT:
        raise InstallDefinitionError("Invalid MetaModule routine source size")
    return [line.strip() for line in raw.decode("utf-8").splitlines() if line.strip()]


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
        plan = _record_plan(module, record)
        if plan["version"] == 2:
            _view_selection(records, module)
        for name, target in record["runners"].items():
            if target in staged:
                routine = staged[target]
            else:
                found, routine = state.get_entry(target)
                if not found:
                    raise InstallDefinitionError("Missing installed routine")
            if type(routine) is not list or not routine:
                raise InstallDefinitionError("Invalid installed routine")
            runners[name] = routine
        events.update(record["events"])
    return {}, events, runners


def installed_definitions(state):
    """Only explicit installed records; never read changed library routines at boot."""
    return _definitions(state, _records(state))


def bind(errors, state, ter, root, resolve_view=None, site_enabled=False, *, prepare_chat=None):
    def handle(raw, context):
        created = []
        replaced = {}
        updated = []
        record_written = False
        previous = None
        undo_chat = None
        phase = "installation arguments"
        try:
            args = parse_arguments(raw, min_args=1, max_args=2)
            module = args[0]
            upgrade = len(args) == 2 and args[1] == "site"
            compose = len(args) == 2 and args[1] == "composition"
            if len(args) == 2 and not (upgrade or compose):
                raise InstallDefinitionError("Invalid installation migration")
            phase = "module installation definition"
            plan = read_plan(root, module)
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
                site_fields = view_fields | (routine_fields if _initial_routine_addition(old, record) else set())
                site_change = (old.get("site") == record.get("site") == module
                    and set(old["views"]).issubset(record["views"])
                    and {k:v for k,v in old.items() if k not in site_fields} ==
                        {k:v for k,v in record.items() if k not in site_fields})
                site_upgrade = upgrade and site_change
                composition_fields = view_fields | {"components"}
                composition_upgrade = (compose and old.get("version") == record.get("version") == 2
                    and "site" not in old and "site" not in record
                    and set(old["components"]).issubset(record["components"])
                    and set(old["views"]).issubset(record["views"])
                    and {k:v for k,v in old.items() if k not in composition_fields} ==
                        {k:v for k,v in record.items() if k not in composition_fields}
                    and all(record["view_snapshots"].get(k) == v for k,v in old["view_snapshots"].items()))
                if not site_upgrade and not composition_upgrade and not _view_only_routine_upgrade(old, record):
                    if not upgrade and site_change:
                        raise InstallDefinitionError("Existing SITE changed; use install " + module + " site")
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
            staged = {}
            missing = []
            for target, source in plan["routines"].items():
                phase = "selected routine: " + target
                if _NATIVE_ROUTINE.fullmatch(source):
                    routine = _read_native_routine(root, module, source)
                else:
                    found, routine = state.get_entry(source)
                    if not found or type(routine) is not list:
                        raise InstallDefinitionError("Missing routine library definition")
                ter.validate_routine(routine)
                found, existing = state.get_entry(target)
                if found and existing != routine:
                    raise InstallDefinitionError(
                        "Existing routine differs; inspect with get " + target +
                        " and migrate explicitly using set before reinstalling")
                if not found:
                    missing.append(target)
                staged[target] = routine
            phase = "selected prompt resources"
            for source in plan["prompts"]:
                found, prompt = state.get_entry(source)
                if not found or type(prompt) is not str:
                    raise InstallDefinitionError("Missing prompt library definition")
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
            if module in previous and previous[module] == record and not missing and not site_missing:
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
            if isinstance(error, (OSError, ValueError)):
                reason = (str(error) if isinstance(error, InstallDefinitionError) else
                          "filesystem operation rejected" if isinstance(error, OSError) else "validation rejected")
                errors.fail("INSTALL_DEFINITION", phase + ": " + reason, "INSTALL", cs=context)
            raise
    return handle
