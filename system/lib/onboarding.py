# deps: []
# libs: []
# target: CP
"""Explicit local CP configuration provisioning; no runtime or UI ownership."""
import json
import ipaddress
import os
from pathlib import Path
import tempfile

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
                  setups_path="setups.sqlite", expose_order=None):
    draft = dict(instance_name=instance_name, ip=ip, group=group,
                 state_path=state_path, setups_path=setups_path,
                 event=event_capacity, runner=runner_capacity,
                 expose_order=[] if expose_order is None else expose_order)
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
        "expose": {"boot_order": list(draft["expose_order"])},
        "ac": {"enabled": False},
    }


def publish(root, config, validate):
    """Publish a validated, complete file without replacing any existing path."""
    root = Path(root).resolve()
    destination = root / "config.json"
    if not callable(validate) or validate(config) is not True:
        raise ValueError("Invalid selected configuration")
    if os.path.lexists(destination):
        raise FileExistsError("Configuration already exists")
    encoded = json.dumps(config, indent=2, allow_nan=False) + "\n"
    temporary = None
    try:
        # Temporary file is mode 0600 and lives on the destination filesystem.
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                         dir=root, prefix=".config.",
                                         delete=False) as stream:
            temporary = stream.name
            stream.write(encoded)
            stream.flush()
            os.fsync(stream.fileno())
        # Atomic no-replace publication; a concurrent creator wins safely.
        os.link(temporary, destination)
        os.unlink(temporary)
        temporary = None
        fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    finally:
        if temporary is not None:
            os.unlink(temporary)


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

