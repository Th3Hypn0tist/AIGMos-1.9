# deps: []
# libs: []
# target: CP
"""Pinned inert #ROLES definitions, Q-02. UNLOCKED structured-QC subset.

Historical #ROLES path mapping is retained. The selected installation
supplies definition files; loading is not execution or authorization.
One exact pinned definition per request, no fallback to another role.
"""
import hashlib
import json
from pathlib import Path


_ALLOWED = {"kind", "protocol", "version", "role_id", "system_prompt",
            "developer_prompt", "default_alias", "temperature", "tool_grants",
            "mode", "metadata", "output_schema"}
_REQUIRED = {"kind", "protocol", "version", "role_id"}
_SEGMENT = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-"


def _unique(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("Duplicate role field")
        out[key] = value
    return out


def _constant(value):
    raise ValueError("Invalid role number")


def _json(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True,
                      allow_nan=False, separators=(",", ":"))


def _path(parts):
    if not parts or any(not part or any(c not in _SEGMENT for c in part) for part in parts):
        raise ValueError("Invalid role path")
    return ":".join(parts)


def _symbol(ref):
    if type(ref) is str and ref.startswith("#ROLE:"):
        _path(ref[6:].split(":"))
        return "#ROLES:" + ref[6:] + ".role"
    if type(ref) is not str or not ref.startswith("#ROLES:") or not ref.endswith(".role"):
        raise ValueError("Exact role reference required")
    _path(ref[7:-5].split(":"))
    return ref


def _validate(row):
    if (type(row) is not dict or not _REQUIRED.issubset(row)
            or not set(row).issubset(_ALLOWED)
            or any(type(row[k]) is not str or not row[k].strip()
                   for k in ("kind", "protocol", "role_id"))
            or type(row["version"]) is not int or row["version"] < 1):
        raise ValueError("Invalid role package")
    for key in ("system_prompt", "developer_prompt", "default_alias", "mode"):
        if key in row and (type(row[key]) is not str or not row[key].strip()):
            raise ValueError("Invalid role text")
    if "temperature" in row and (type(row["temperature"]) not in (int, float)
                                 or not 0 <= row["temperature"] <= 2):
        raise ValueError("Invalid role temperature")
    if "metadata" in row and type(row["metadata"]) is not dict:
        raise ValueError("Invalid role metadata")
    grants = row.get("tool_grants", [])
    if (type(grants) is not list or any(type(x) is not str or not x.startswith("#T:")
            or not x[3:] or any(not p or any(c not in _SEGMENT for c in p)
                                for p in x[3:].split(":")) for x in grants)
            or len(set(grants)) != len(grants)):
        raise ValueError("Invalid role tool references")
    if "output_schema" in row and (type(row["output_schema"]) is not dict
                                   or not row["output_schema"]):
        raise ValueError("Invalid role output schema")
    return _json(row)


def resolve_prompt(value, resolve_symbol):
    """Existing bounded whole-symbol prompt resolution, shared by Q and QC."""
    seen = set()
    for _ in range(16):
        if not value.startswith(("$", "#", "&", "?")) or any(c.isspace() for c in value):
            return value
        if value in seen:
            raise ValueError("Recursive role prompt")
        seen.add(value)
        value = resolve_symbol(value)
        if type(value) is not str or not value.strip():
            raise ValueError("Missing role prompt")
    if value.startswith(("$", "#", "&", "?")) and not any(c.isspace() for c in value):
        raise ValueError("Role prompt depth")
    return value


class Roles:
    """Definition snapshot, separate from runtime roles and policy grants."""

    def __init__(self, definitions):
        if type(definitions) is not dict:
            raise ValueError("Invalid role inventory")
        self._rows = {}
        folded = set()
        for ref, row in definitions.items():
            ref = _symbol(ref)
            if ref.casefold() in folded:
                raise ValueError("Role identity collision")
            folded.add(ref.casefold())
            encoded = _validate(row)
            self._rows[ref] = (hashlib.sha256(encoded.encode("ascii")).hexdigest(), encoded)

    @classmethod
    def from_roots(cls, system_root, user_root):
        """Read explicit trusted roots; reject symlinks and collisions.

        System files map under #ROLES:system; user cannot claim that
        namespace. No directory discovery outside selected roots.
        """
        definitions = {}
        for root, prefix in ((system_root, ("system",)), (user_root, ())):
            if root is None:
                continue
            root = Path(root)
            if root.is_symlink() or not root.is_dir():
                raise ValueError("Invalid role source root")
            for path in sorted(root.rglob("*")):
                if path.is_symlink():
                    raise ValueError("Role symlink rejected")
                if not path.is_file() or path.suffix != ".role":
                    continue
                parts = path.relative_to(root).parts
                names = parts[:-1] + (path.stem,)
                if not prefix and names[0].casefold() == "system":
                    raise ValueError("Reserved system role namespace")
                ref = "#ROLES:" + _path(prefix + names) + ".role"
                with path.open("rb") as stream:
                    raw = stream.read(1048577)
                if len(raw) > 1048576 or ref in definitions:
                    raise ValueError("Role source bound or collision")
                definitions[ref] = json.loads(raw.decode("utf-8"),
                                              object_pairs_hook=_unique,
                                              parse_constant=_constant)
        return cls(definitions)

    def pin(self, ref):
        ref = _symbol(ref)
        if ref not in self._rows:
            raise ValueError("Unknown role")
        return self._rows[ref][0]

    def resolve(self, ref, digest):
        if self.pin(ref) != digest:
            raise ValueError("Role digest mismatch")
        return json.loads(self._rows[_symbol(ref)][1])

    def structured(self, ref, digest, resolve_symbol):
        """Resolve trusted prompt references only at request construction.

        This initial subset supports whole-prompt symbol references.
        TEXT/DEFINITION never pass through this function. Schema is a
        single source for the provider constraint and worker validation.
        """
        row = self.resolve(ref, digest)
        if "output_schema" not in row or "system_prompt" not in row:
            raise ValueError("Structured role contract missing")
        system = self._prompt(row, resolve_symbol)
        system += "\n\nReturn only JSON conforming to this output schema:\n" + _json(row["output_schema"])
        return {"system": system, "schema": row["output_schema"],
                "role_id": row["role_id"], "version": row["version"],
                "digest": digest}

    @staticmethod
    def _prompt(row, resolve_symbol):
        if not callable(resolve_symbol):
            raise ValueError("Role resolver required")

        system = resolve_prompt(row["system_prompt"], resolve_symbol)
        if "developer_prompt" in row:
            system += "\n\n" + resolve_prompt(row["developer_prompt"], resolve_symbol)
        return system

    def chat(self, ref, digest, resolve_symbol):
        row = self.resolve(ref, digest)
        if "system_prompt" not in row or "output_schema" in row or row.get("tool_grants"):
            raise ValueError("Plain chat role required")
        return {"system": self._prompt(row, resolve_symbol),
                "role_id": row["role_id"], "version": row["version"], "digest": digest}

    def tool(self, ref, digest, resolve_symbol):
        row = self.resolve(ref, digest)
        if "system_prompt" not in row or "output_schema" in row:
            raise ValueError("Plain tool role required")
        return {"system": self._prompt(row, resolve_symbol),
                "digest": digest, "tool_grants": row.get("tool_grants", [])}
