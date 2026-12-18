# deps: []
# libs: ["json", "os"]
# target: BOTH
"""Explicit internal JSON FILE persistence, never a mirror of MEM.

Only trusted BOOT/semantic owners provide document-ID to path bindings.
No raw path from a CS command, external source, or INPUT is accepted here.
The selected filesystem must supply an atomic replacing operation and
exclusive temporary-file creation; no delete-old-file fallback is permitted.
"""

import json
import os


def _validate_json(value, active=None):
    kind = type(value)
    if value is None or kind in (bool, int, str):
        return
    if kind is float:
        if value != value or value == float("inf") or value == -float("inf"):
            raise ValueError("nonfinite JSON value")
        return
    if kind not in (list, dict):
        raise TypeError("unsupported FILE JSON value")
    if active is None:
        active = set()
    identity = id(value)
    if identity in active:
        raise ValueError("cyclic JSON value")
    active.add(identity)
    try:
        if kind is dict:
            for key, item in value.items():
                if type(key) is not str:
                    raise TypeError("JSON mapping key must be string")
                _validate_json(item, active)
        else:
            for item in value:
                _validate_json(item, active)
    finally:
        active.remove(identity)


def _missing(exc):
    return bool(exc.args) and exc.args[0] == 2  # ENOENT on CP/MP.


class FileSaveError(RuntimeError):
    """Preserve both the original operation failure and cleanup failure."""

    def __init__(self, operation_error, cleanup_error):
        super().__init__("FILE save failed and temporary cleanup failed")
        self.operation_error = operation_error
        self.cleanup_error = cleanup_error


class FileAdapter:
    def __init__(self, bindings, replace=None):
        self._bindings = dict(bindings)
        for key, path in self._bindings.items():
            if type(key) is not str or not key or type(path) is not str or not path:
                raise ValueError("invalid FILE binding")
        # No OS-specific fallback; target must prove replacement semantics.
        self._replace = replace if replace is not None else getattr(os, "replace", None)
        if self._replace is not None and not callable(self._replace):
            raise TypeError("invalid atomic replace binding")

    def _path(self, document_id):
        if type(document_id) is not str or document_id not in self._bindings:
            raise ValueError("unbound FILE document")
        return self._bindings[document_id]

    def _load_path(self, path):
        with open(path, "r") as stream:
            value = json.load(stream)
        _validate_json(value)
        return value

    def load_json(self, document_id):
        """Return (exists, value); missing file is normal, invalid JSON fails."""
        path = self._path(document_id)
        try:
            return True, self._load_path(path)
        except OSError as exc:
            if _missing(exc):
                return False, None
            raise

    def save_json_atomic(self, document_id, value):
        path = self._path(document_id)
        if self._replace is None:
            raise RuntimeError("atomic replace is unavailable on selected target")
        _validate_json(value)
        # A same-directory exclusive temp avoids clobbering another owner.
        temporary = path + ".tmp"
        owned = False
        try:
            stream = open(temporary, "x")
            owned = True
            with stream:
                json.dump(value, stream)
                stream.flush()
            # Validate the complete serialized candidate before replacement.
            loaded = self._load_path(temporary)
            if loaded != value:
                raise ValueError("FILE JSON round-trip mismatch")
            self._replace(temporary, path)
            owned = False
        except BaseException as operation_error:
            if owned:
                try:
                    os.remove(temporary)
                except OSError as cleanup_error:
                    if not _missing(cleanup_error):
                        raise FileSaveError(operation_error, cleanup_error)
            raise
