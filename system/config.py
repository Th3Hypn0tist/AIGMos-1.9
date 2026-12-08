# deps: []
# libs: ["ERROR"]
# target: MP
"""Privileged BOOT configuration loader (UNLOCKED development ABI).

A19-016, A19-077, CLEAN-005/006/007/008. No STATE or CS access.
The installation root and owner validators come from trusted composition,
never from a command, request, or the configuration being loaded.
"""

import json
from system.lib.contracts.errors import Error


def _read_text(path):
    with open(path, "r") as stream:
        return stream.read()


def _valid_owner(owner):
    if type(owner) is not str or not owner or owner.lower() == "config":
        return False
    for char in owner:
        if char not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-":
            return False
    return True


class ConfigLoader:
    """Read and validate selected configuration; never apply or publish it."""

    def __init__(self, errors, root=".", reader=None):
        self._errors = errors
        if type(root) is not str or not root:
            self._fail("CONFIG_ROOT", "Invalid installation root")
        if reader is not None and not callable(reader):
            self._fail("CONFIG_READER", "Invalid configuration reader")
        self._root = root.rstrip("/")
        self._read = _read_text if reader is None else reader

    def _fail(self, code, message):
        self._errors.fail(code, message, "CONFIG")

    def _load_object(self, relative):
        try:
            value = json.loads(self._read(self._root + "/" + relative))
        except Error:
            raise
        except Exception:
            # Only the trusted relative document name is safe to report.
            value = None
        if type(value) is not dict:
            self._fail("CONFIG_READ", relative + ": missing, unreadable or not a JSON object")
        return value

    def _validate(self, validator, value, relative):
        try:
            valid = validator(value)
        except Error:
            raise
        except Exception:
            valid = False
        if valid is not True:
            self._fail("CONFIG_INVALID", relative + ": configuration validation failed")

    def load(self, root_validator, owners):
        """Return (root, owner_configs) to trusted BOOT only.

        The system document is config/config.json; no installation-root fallback.
        Validators must return True explicitly. A registered owner requires
        config/<owner>.json. Unselected owners are never read or validated.
        The caller owns application, restart rules and public projection.
        """
        if not callable(root_validator) or type(owners) is not dict:
            self._fail("CONFIG_REGISTRY", "Invalid configuration composition")
        selected = tuple(owners.items())
        for owner, validator in selected:
            if not _valid_owner(owner) or not callable(validator):
                self._fail("CONFIG_REGISTRY", "Invalid owner configuration registration")

        root = self._load_object("config/config.json")
        for key in root:
            if key.lower() in ("role", "layout", "q", "ai", "expose", "exposes"):
                self._fail("CONFIG_OWNERSHIP", "Component-owned setting in root configuration")
        self._validate(root_validator, root, "config/config.json")

        components = {}
        for owner, validator in selected:
            relative = "config/" + owner + ".json"
            value = self._load_object(relative)
            self._validate(validator, value, relative)
            components[owner] = value
        return root, components
