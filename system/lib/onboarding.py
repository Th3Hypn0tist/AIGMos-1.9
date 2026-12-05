# deps: []
# libs: []
# target: CP
"""Explicit local CP configuration provisioning; no runtime or UI ownership."""
import json
import os
from pathlib import Path
import tempfile

CAPACITY_MIN = 1
CAPACITY_MAX = 9999


def configuration(event_capacity, runner_capacity):
    for capacity in (event_capacity, runner_capacity):
        if type(capacity) is not int or not CAPACITY_MIN <= capacity <= CAPACITY_MAX:
            raise ValueError("Invalid queue capacity")
    return {
        "state": {
            "backend": "sqlite", "structured": True,
            "bindings": {
                "$SQLITE": {"adapter": "sqlite", "config": {"path": "state.sqlite"}},
                "$MEM": {"adapter": "mem", "config": {}},
                "#SETUPS": {"adapter": "sqlite", "config": {"path": "setups.sqlite"}},
            },
        },
        "event": {"capacity": event_capacity},
        "runner": {"capacity": runner_capacity},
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
