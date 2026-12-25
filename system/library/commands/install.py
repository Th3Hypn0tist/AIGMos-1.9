# deps: ["HC.CS", "HC.STATE", "HC.TER"]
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


def _plan(module, value):
    if (not _module(module) or type(value) is not dict or
            set(value) != {"module", "version", "routines", "prompts", "events", "runners"} or
            value["module"] != module or type(value["version"]) is not int or
            value["version"] != 1):
        raise ValueError("Invalid module installation definition")
    routines, prompts, events, runners = (value[k] for k in ("routines", "prompts", "events", "runners"))
    if (type(routines) is not dict or not routines or len(routines) > 256 or
            type(prompts) is not list or len(prompts) > 256 or
            type(events) is not dict or len(events) > 256 or
            type(runners) is not dict or len(runners) > 256):
        raise ValueError("Invalid module definition collection")
    prefix = module + ":"
    if (any(not _owned(target, "&" + prefix) or not _source(source, "R", module)
            for target, source in routines.items()) or
            any(not _source(source, "P", module) for source in prompts) or
            len(set(prompts)) != len(prompts) or
            any(not _owned(name, prefix) or type(target) is not str or target not in routines
                for name, target in runners.items()) or
            any(not _owned(name, prefix) or type(target) is not str or target not in runners
                for name, target in events.items())):
        raise ValueError("Invalid module ownership or reference")
    return value


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate install definition member")
        result[key] = value
    return result


def read_plan(root, module):
    if not _module(module):
        raise ValueError("Invalid module identity")
    path = Path(root).resolve()
    for part in ("library", "metamodules", module):
        path = path / part
        if path.is_symlink() or not path.is_dir():
            raise ValueError("Module not installed on filesystem")
    fd = os.open(path / "install.json", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > _LIMIT:
            raise ValueError("Unsafe module install definition")
        raw = stream.read(_LIMIT + 1)
    if len(raw) > _LIMIT:
        raise ValueError("Module install definition too large")
    return _plan(module, json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs))


def _records(state):
    present, value = state.get_entry(_RECORD)
    if not present:
        return {}
    if type(value) is not dict or len(value) > 256:
        raise ValueError("Invalid installed module records")
    for module, record in value.items():
        _plan(module, record)
    return value


def _definitions(state, records, staged=None):
    staged = {} if staged is None else staged
    events, runners = {}, {}
    for module, record in sorted(records.items()):
        _plan(module, record)
        for name, target in record["runners"].items():
            if target in staged:
                routine = staged[target]
            else:
                found, routine = state.get_entry(target)
                if not found:
                    raise ValueError("Missing installed routine")
            if type(routine) is not list or not routine:
                raise ValueError("Invalid installed routine")
            runners[name] = routine
        events.update(record["events"])
    return {}, events, runners


def installed_definitions(state):
    """Only explicit installed records; never read changed library routines at boot."""
    return _definitions(state, _records(state))


def bind(errors, state, ter, root):
    def handle(raw, context):
        created = []
        record_written = False
        previous = None
        try:
            module, = parse_arguments(raw, exact=1)
            plan = read_plan(root, module)
            previous = _records(state)
            if module in previous and previous[module] != plan:
                raise ValueError("An explicit migration is required")
            staged = {}
            missing = []
            for target, source in plan["routines"].items():
                found, routine = state.get_entry(source)
                if not found or type(routine) is not list:
                    raise ValueError("Missing routine library definition")
                ter.validate_routine(routine)
                found, existing = state.get_entry(target)
                if found and existing != routine:
                    raise ValueError("An explicit routine migration is required")
                if not found:
                    missing.append(target)
                staged[target] = routine
            for source in plan["prompts"]:
                found, prompt = state.get_entry(source)
                if not found or type(prompt) is not str:
                    raise ValueError("Missing prompt library definition")
            records = dict(previous, **{module: plan})
            if len(records) > 256:
                raise ValueError("Installed module limit")
            definitions = _definitions(state, records, staged)
            # Check every runner before the first write, including earlier
            # installations. TER.reload publishes only a validated candidate.
            for routine in definitions[2].values():
                ter.validate_routine(routine)
            if module in previous and not missing:
                return success({"module": module, "routines": len(staged), "installed": True})
            for target in missing:
                state.set(target, staged[target])
                created.append(target)
            state.set(_RECORD, records)
            record_written = True
            ter.reload(*definitions)
            return success({"module": module, "routines": len(staged), "installed": True})
        except Exception as error:
            # Recover ordinary failed publication; never claim an atomic
            # transaction across separate STATE writes or a process crash.
            if record_written:
                if previous:
                    state.set(_RECORD, previous)
                else:
                    state.delete(_RECORD)
            for target in reversed(created):
                state.delete(target)
            if isinstance(error, (OSError, ValueError)):
                errors.fail("INSTALL_DEFINITION", "Module installation rejected", "INSTALL", cs=context)
            raise
    return handle
