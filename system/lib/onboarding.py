# deps: []
# libs: []
# target: CP
"""Explicit local CP configuration provisioning; no runtime or UI ownership."""
import json
import ipaddress
import os
from pathlib import Path
import tempfile
import stat

CAPACITY_MIN = 1
CAPACITY_MAX = 9999


DRAFT_DEFAULTS = {
    "instance_name": "AIGMos",
    "ip": "127.0.0.1",
    "group": "local",
    "state_path": "state.sqlite",
    "setups_path": "setups.sqlite",
    "event": 64,
    "runner": 64,
    "expose_order": [],
}


def valid_draft(field, value):
    if field not in DRAFT_DEFAULTS:
        return False
    if field == "expose_order":
        return (type(value) is list and len(value) <= 128
                and all(type(name) is str and name.startswith(">") and len(name) > 1
                        and len(name) <= 128 and all(c.isascii() and
                            (c.isalnum() or c in "._:->") for c in name)
                        for name in value)
                and len(set(value)) == len(value))
    if field in ("event", "runner"):
        return type(value) is int and CAPACITY_MIN <= value <= CAPACITY_MAX
    if (type(value) is not str or not value or value != value.strip()
            or len(value) > (4096 if field.endswith("_path") else 128)
            or any(ord(char) < 32 or ord(char) == 127 for char in value)):
        return False
    if field == "ip":
        try:
            ipaddress.ip_address(value)
        except ValueError:
            return False
    if field.endswith("_path"):
        return value != ":memory:" and not value.startswith("file:")
    return True


def configuration(event_capacity, runner_capacity, *, instance_name="AIGMos",
                  ip="127.0.0.1", group="local", state_path="state.sqlite",
                  setups_path="setups.sqlite"):
    draft = dict(instance_name=instance_name, ip=ip, group=group,
                 state_path=state_path, setups_path=setups_path,
                 event=event_capacity, runner=runner_capacity)
    if not all(valid_draft(field, value) for field, value in draft.items()):
        raise ValueError("Invalid configuration draft")
    return {
        "instance_name": instance_name,
        "ip": ip,
        "group": group,
        "state": {
            "backend": "sqlite", "structured": True, "custom": [],
            "bindings": {
                "$SQLITE": {"adapter": "sqlite", "config": {"path": state_path}},
                "$MEM": {"adapter": "mem", "config": {}},
                "#SETUPS": {"adapter": "sqlite", "config": {"path": setups_path}},
            },
        },
        "event": {"capacity": event_capacity},
        "runner": {"capacity": runner_capacity, "modes": "once"},
        "input": {"root": "$I"},
        "ac": {"enabled": False},
    }


def base_library_bindings():
    """Definition-library addresses; these are not TER runner admissions."""
    return {
        "#R": {"adapter": "lib", "config": {"directory": "library/routines", "mode": "RW", "suffix": ".cs"}},
        "#R:system": {"adapter": "lib", "config": {"directory": "system/library/routines", "mode": "R", "suffix": ".cs"}},
        "#P:system": {"adapter": "lib", "config": {"directory": "system/library/prompts", "mode": "R", "value_type": "text"}},
        "#P": {"adapter": "lib", "config": {"directory": "library/prompts", "mode": "RW", "value_type": "text"}},
    }


def system_prompt_bindings():
    """Two explicit LIB mounts; no new adapter or storage authority."""
    return {
        "#P:system:bot:systemp": {"adapter": "lib", "config": {"directory": "system/library/bot/systemp", "mode": "R", "value_type": "text"}},
        "#P:bot:systemp": {"adapter": "lib", "config": {"directory": "library/bot/systemp", "mode": "RW", "value_type": "text"}},
    }


def library_bindings():
    """Optional extended local authoring mounts use the existing LIB adapter."""
    return {**base_library_bindings(),
        "#T:system": {"adapter": "lib", "config": {"directory": "system/library/tools", "mode": "R"}},
        "#T": {"adapter": "lib", "config": {"directory": "library/tools", "mode": "RW"}},
        "#MCP": {"adapter": "lib", "config": {"directory": "MCP", "mode": "RW"}},
    }


def role_library_bindings():
    """Optional Q authoring roots; historical system role files stay read-only."""
    return {
        "#ROLE:system": {"adapter": "lib", "config": {"directory": "system/library/roles", "mode": "R", "suffix": ".role"}},
        "#ROLE": {"adapter": "lib", "config": {"directory": "library/roles", "mode": "RW"}},
    }


def library_directory(root, relative):
    """Fixed owner-relative paths only; never traverse a linked directory."""
    if relative != "library/expressions" and relative not in {spec["config"]["directory"] for spec in {**library_bindings(), **role_library_bindings(), **system_prompt_bindings()}.values()}:
        raise ValueError("Unselected definition library")
    path = Path(root).resolve()
    for part in relative.split("/"):
        path = path / part
        if path.is_symlink() or not path.is_dir():
            raise ValueError("Invalid definition library directory")
    return path


def provision_user_libraries(root):
    """Create missing user definition directories without replacing content."""
    root = Path(root).resolve()
    for relative in ("library/routines", "library/prompts", "library/tools", "MCP", "library/roles", "library/bot/systemp"):
        path = root
        for part in relative.split("/"):
            path = path / part
            if not os.path.lexists(path):
                path.mkdir(mode=0o700)
            if path.is_symlink() or not path.is_dir():
                raise ValueError("Invalid user library directory")


def existing_exposes(root):
    """Read an existing owner document during trusted local provisioning.

    Absence is distinct from malformed, unreadable or linked content.
    No raw configuration is exposed through a general CS file operation.
    """
    directory = Path(root) / "config"
    if not os.path.lexists(directory):
        return None
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        try:
            child = os.open("exposes.json", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                            dir_fd=fd)
        except FileNotFoundError:
            return None
        with os.fdopen(child, "r", encoding="utf-8") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError("Invalid existing Expose document")
            value = json.load(stream)
        if type(value) is not dict:
            raise ValueError("Invalid existing Expose document")
        return value
    finally:
        os.close(fd)


def replace_exposes(root, expected, candidate):
    """Explicit local owner replacement; never rewrite a running binding."""
    root = Path(root).resolve()
    directory = root / "config"
    if existing_exposes(root) != expected:
        raise ValueError("Expose configuration changed; restart AIGMos")
    if candidate == expected:
        return
    staged = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                         dir=directory, prefix=".exposes.",
                                         delete=False) as stream:
            staged = Path(stream.name)
            json.dump(candidate, stream, indent=2, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        if existing_exposes(root) != expected:
            raise ValueError("Expose configuration changed; restart AIGMos")
        os.replace(staged, directory / "exposes.json")
        staged = None
    finally:
        if staged is not None:
            staged.unlink(missing_ok=True)


def publish(root, config, exposes, validate):
    """Provision two protected documents; system config is the commit marker.

    Validate both before writes. Publish the Expose owner first and the
    system document last, without replacing existing documents. An
    interrupted provisioning may leave an owner document, but cannot
    boot a half-written new system. Existing config directory contents
    are not silently replaced or removed.
    """
    root = Path(root).resolve()
    directory = root / "config"
    destination = directory / "config.json"
    owner = directory / "exposes.json"
    if not callable(validate) or validate(config, exposes) is not True:
        raise ValueError("Invalid selected configuration")
    if os.path.lexists(destination):
        raise FileExistsError("Configuration already exists")
    existing = existing_exposes(root)
    if existing is not None and existing != exposes:
        raise ValueError("Existing Expose configuration changed")
    payloads = (config,) if existing is not None else (exposes, config)
    encoded = tuple(json.dumps(value, indent=2, allow_nan=False) + "\n"
                    for value in payloads)
    created_directory = False
    if not os.path.lexists(directory):
        directory.mkdir(mode=0o700)
        created_directory = True
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError("Invalid protected config directory")
    published_owner = False
    published_root = False
    temporaries = []
    try:
        # Prepare both files before publishing either. No replacement.
        for payload in encoded:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                             dir=directory, prefix=".config.",
                                             delete=False) as stream:
                temporaries.append(stream.name)
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
        if existing is None:
            os.link(temporaries[0], owner)
            published_owner = True
        elif existing_exposes(root) != exposes:
            raise ValueError("Existing Expose configuration changed")
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            os.fsync(fd)
            os.link(temporaries[-1], destination)
            published_root = True
            os.fsync(fd)
        finally:
            os.close(fd)
        fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    finally:
        # Only clean our own owner publication if no root was committed.
        # A committed pair remains intact even after an uncertain fsync.
        if published_owner and not published_root:
            try:
                owner.unlink()
            except OSError:
                pass
        for temporary in temporaries:
            os.unlink(temporary)
        if created_directory and not published_root:
            try:
                directory.rmdir()
            except OSError:
                pass


def import_system_library(root, source_root):
    """Install the build-selected bundled System Library, without a network fetch.

    Only listed, bounded regular file bytes are imported. Existing copies
    must match exactly for selected files; never merge differing code or
    load/execute source on import. BOOT config remains the commit marker.
    """
    root, source_root = Path(root).resolve(), Path(source_root).resolve()
    source = source_root / "system/library"
    target = root / "system/library"
    limit = 16 * 1024 * 1024
    budget = 64 * 1024 * 1024

    def checked_file(base, relative):
        if (type(relative) is not str or not relative or len(relative) > 1024
                or "\x00" in relative or "\\" in relative):
            raise ValueError("Invalid system library file")
        parts = relative.split("/")
        if any(part in ("", ".", "..") for part in parts) or len(parts) > 64:
            raise ValueError("Invalid system library file")
        path = base
        for part in parts:
            path = path / part
            if path.is_symlink():
                raise ValueError("Linked system library path")
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > limit:
                raise ValueError("Unsafe system library source")
            data = stream.read(limit + 1)
        if len(data) > limit:
            raise ValueError("System library file too large")
        return data

    if source.parent.is_symlink() or source.is_symlink() or not source.is_dir():
        raise ValueError("Bundled system library unavailable")
    raw = checked_file(source, "manifest.json")
    selection = json.loads(raw.decode("utf-8"))
    if (type(selection) is not dict or set(selection) != {"kind", "version", "files"}
            or selection["kind"] != "AIGMOS_SYSTEM_LIBRARY_FILE_SELECTION"
            or selection["version"] != 1 or type(selection["files"]) is not list
            or not 1 <= len(selection["files"]) <= 8192
            or any(type(name) is not str for name in selection["files"])
            or len(set(selection["files"])) != len(selection["files"])
            or "manifest.json" not in selection["files"]):
        raise ValueError("Invalid bundled System Library selection")
    files = {}
    total = 0
    for name in selection["files"]:
        data = raw if name == "manifest.json" else checked_file(source, name)
        total += len(data)
        if total > budget:
            raise ValueError("System Library exceeds import bound")
        files[name] = data
    # In-place checkout: it already owns these exact source files.
    if target == source:
        return
    if target.parent.is_symlink() or target.is_symlink():
        raise ValueError("Linked System Library destination")
    if os.path.lexists(target):
        if not target.is_dir() or any(checked_file(target, name) != data
                                      for name, data in files.items()):
            raise ValueError("Existing System Library differs; explicit restore required")
        return
    created_dirs, created_files = [], []
    try:
        if not target.parent.exists():
            target.parent.mkdir(mode=0o700)
            created_dirs.append(target.parent)
        # Exclusive mkdir/file creation. Do not overwrite another copy.
        target.mkdir(mode=0o700)
        created_dirs.append(target)
        for name, data in files.items():
            dest = target / name
            current = target
            for part in name.split("/")[:-1]:
                current = current / part
                if current not in created_dirs:
                    current.mkdir(mode=0o700)
                    created_dirs.append(current)
            with dest.open("xb") as stream:
                created_files.append(dest)
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
    except BaseException:
        for path in reversed(created_files):
            path.unlink()
        for directory in reversed(created_dirs):
            directory.rmdir()
        raise


def startup_menu(execute):
    """Use the ordinary selected dialogs; return to start after every test."""
    base = "#SETUPS:menupanel:onboarding:dialog:"
    while True:
        choice = execute("dialog " + base + "startup.json").require_success().value
        if choice is None:
            return False
        if type(choice) is not int:
            raise ValueError("Invalid startup selection")
        if choice == 1:
            return True
        if choice != 0:
            raise ValueError("Invalid startup selection")
        execute("setup.test").require_success()
        execute("dialog " + base + "tests.json").require_success()

