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

