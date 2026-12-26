# deps: []
# libs: ["STRUCTURED"]
# target: CP
"""Inert #T definitions. T-01; restricted V1 descriptor subset, UNLOCKED.

Source roots: library/tools and system/library/tools. No execution,
permission source or handler imports. Branch expansion is selection
only; AccessCore still decides every leaf. Unsupported descriptor
features fail closed rather than silently dropping policy.
"""
from pathlib import Path
from system.lib.structured import decode, encode, check_schema, validate

_SEG = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-"
_FIELDS = {"kind", "protocol", "version", "id", "status", "summary",
           "handler", "input_schema", "output_schema", "scope_contract",
           "effect_contract", "permission_contract", "runtime_limits",
           "audit_contract"}


def _segment(value):
    return type(value) is str and bool(value) and all(c in _SEG for c in value)


def _symbol(value):
    if (type(value) is not str or not value.startswith("#T:")
            or not all(_segment(p) for p in value[3:].split(":"))):
        raise ValueError("Invalid tool identity")
    return value


def _closed(schema):
    check_schema(schema)
    if schema["type"] == "object":
        if schema.get("additionalProperties") is not False:
            raise ValueError("Tool object schema must be closed")
        for child in schema.get("properties", {}).values():
            _closed(child)
    elif schema["type"] == "array":
        _closed(schema["items"])


def _fixed_token(value):
    return (type(value) is str and bool(value) and len(value) <= 512
            and all(c in _SEG + "$#:.?" for c in value))


def _project_path(root, relative, allow_root=False):
    """Only literal colon segments; dots are names, never traversal."""
    def part(value):
        return (type(value) is str and 0 < len(value) <= 128
                and value not in (".", "..")
                and all(c in _SEG + "." for c in value))
    if (type(root) is not str or not root.startswith("#project:")
            or not all(part(item) for item in root[1:].split(":"))
            or len(root.split(":")) != 2):
        raise ValueError("Selected project symbol required")
    if type(relative) is not str or len(relative) > 512:
        raise ValueError("Invalid project path")
    if not relative and allow_root:
        return root
    if not all(part(item) for item in relative.split(":")):
        raise ValueError("Invalid project path")
    return root + ":" + relative


def project_read_tools(root):
    """Trusted composition creates two concrete #T definitions for its project.

    No model-supplied root, dynamic command, system scope or write capability.
    Selection and structural admission remain the caller's responsibility.
    """
    _project_path(root, "", True)
    rows = {}
    for name in ("ls", "cat"):
        ref = "#T:system:" + name
        rows[ref] = {
            "kind": "AIGMOS_TOOL", "protocol": "AIGMOS_TOOL_V1",
            "version": 1, "id": ref[3:], "status": "active",
            "summary": ("List direct children of the selected project (empty path lists root)."
                        if name == "ls" else "Read one exact value in the selected project as JSON text."),
            "handler": {"kind": "command_module", "ref": name,
                        "arguments": [{"project_relative": "path"}]},
            "input_schema": {"type": "object", "properties": {"path": {"type": "string", "maxLength": 512}},
                             "required": ["path"], "additionalProperties": False},
            "output_schema": ({"type": "array", "items": {"type": "string"}}
                              if name == "ls" else {"type": "string"}),
            "scope_contract": {"resources": [root]},
            "effect_contract": {"effect_class": "read_only",
                                "confirmation_policy": "none_when_role_granted", "dry_run_supported": True},
            "permission_contract": {"permissions": ["read"]},
            "runtime_limits": {"timeout_ms": 5000, "calls_per_minute": 30, "concurrency": 1,
                               "max_payload_size": 4096, "max_output_size": 65536, "retry": "none"},
            "audit_contract": {"required": True, "persistent": False}}
    return rows


def _definition(symbol, row):
    if (type(row) is not dict or not _FIELDS.issubset(row)
            or not set(row).issubset(_FIELDS | {"symbol"})
            or row["kind"] != "AIGMOS_TOOL" or row["protocol"] != "AIGMOS_TOOL_V1"
            or type(row["version"]) is not int or row["version"] != 1
            or row["id"] != symbol[3:] or row.get("symbol", symbol) != symbol
            or row["status"] not in ("active", "inactive")
            or type(row["summary"]) is not str or not row["summary"].strip()):
        raise ValueError("Invalid tool definition")
    handler = row["handler"]
    if (type(handler) is not dict or set(handler) != {"kind", "ref", "arguments"}
            or handler["kind"] != "command_module"
            or type(handler["ref"]) is not str
            or not all(_segment(p) for p in handler["ref"].split("."))):
        raise ValueError("Invalid tool handler")
    _closed(row["input_schema"])
    _closed(row["output_schema"])
    if row["input_schema"]["type"] != "object":
        raise ValueError("Tool input must be object")
    args = handler["arguments"]
    if type(args) is not list or len(args) > 16:
        raise ValueError("Invalid argument mapping")
    used = []
    for i, part in enumerate(args):
        if type(part) is not dict:
            raise ValueError("Invalid argument mapping")
        if set(part) == {"literal"} and _fixed_token(part["literal"]):
            continue
        if set(part) == {"project_relative"}:
            key = part["project_relative"]
            resources = row["scope_contract"].get("resources", [])
            if (len(args) != 1 or symbol != "#T:system:" + handler["ref"]
                    or handler["ref"] not in ("ls", "cat")
                    or len(resources) != 1 or key != "path"
                    or key not in row["input_schema"].get("required", [])):
                raise ValueError("Invalid project tool mapping")
            _project_path(resources[0], "", True)
            used.append(key)
            continue
        if set(part) == {"json"} and i == len(args) - 1:
            key = part["json"]
            if type(key) is str and key in row["input_schema"].get("required", []):
                used.append(key)
                continue
        raise ValueError("Unsupported argument mapping")
    if set(used) != set(row["input_schema"].get("properties", {})):
        raise ValueError("Unmapped tool input")
    scope = row["scope_contract"]
    if (type(scope) is not dict or set(scope) != {"resources"}
            or type(scope["resources"]) is not list or not scope["resources"]
            or not all(_fixed_token(r) for r in scope["resources"])
            or len(set(scope["resources"])) != len(scope["resources"])):
        raise ValueError("Invalid exact resource scope")
    # Initial execution subset is strictly read-only; reject all other
    # effects until their confirmation/dry-run policy is implemented.
    if row["effect_contract"] != {"effect_class": "read_only",
            "confirmation_policy": "none_when_role_granted", "dry_run_supported": True}:
        raise ValueError("Unsupported tool effect")
    if row["permission_contract"] != {"permissions": ["read"]}:
        raise ValueError("Unsupported tool permission")
    if row["audit_contract"] != {"required": True, "persistent": False}:
        raise ValueError("Unsupported tool audit")
    limits = row["runtime_limits"]
    bounds = {"timeout_ms": 60000, "calls_per_minute": 600,
              "concurrency": 1, "max_payload_size": 4194304,
              "max_output_size": 4194304}
    if (type(limits) is not dict or set(limits) != set(bounds) | {"retry"}
            or limits["retry"] != "none"
            or any(type(limits[k]) is not int or not 1 <= limits[k] <= n
                   for k, n in bounds.items())):
        raise ValueError("Invalid tool limits")
    return encode(row)


class Tools:
    def __init__(self, definitions, branches=(), locks=()):
        if type(definitions) is not dict:
            raise ValueError("Invalid tool inventory")
        self._rows, self._branches, self._locks = {}, set(), set(locks)
        for ref in branches:
            self._branches.add(_symbol(ref))
        for ref, row in definitions.items():
            _symbol(ref)
            self._rows[ref] = _definition(ref, decode(encode(row)))
            parts = ref.split(":")
            for n in range(2, len(parts)):
                self._branches.add(":".join(parts[:n]))
        nodes = set(self._rows) | self._branches
        if (set(self._rows) & self._branches or not self._locks <= self._branches
                or len({p.casefold() for p in nodes}) != len(nodes)):
            raise ValueError("Tool namespace collision")

    @classmethod
    def from_roots(cls, system_root, user_root):
        definitions, branches, locks = {}, set(), set()
        for source, prefix in ((system_root, ("system",)), (user_root, ())):
            if source is None:
                continue
            root = Path(source)
            if root.is_symlink() or not root.is_dir():
                raise ValueError("Invalid tool root")
            if prefix:
                branches.add("#T:system")
            def walk(directory, parts):
                for path in sorted(directory.iterdir()):
                    if path.is_symlink():
                        raise ValueError("Tool symlink rejected")
                    if path.name == ".lock":
                        if not path.is_file() or path.stat().st_size != 0:
                            raise ValueError("Invalid tool lock")
                        if parts:
                            locks.add("#T:" + ":".join(parts))
                        continue
                    if path.name.startswith(".") or path.name in ("README.md", "examples", "schemas", "tests"):
                        continue
                    leaf = path.name if path.is_dir() else path.stem
                    if not _segment(leaf) or (not parts and leaf.casefold() == "system"):
                        raise ValueError("Invalid tool namespace")
                    ref = "#T:" + ":".join(parts + (leaf,))
                    if path.is_dir():
                        branches.add(ref)
                        walk(path, parts + (leaf,))
                    elif path.is_file() and path.suffix == ".json":
                        with path.open("rb") as stream:
                            raw = stream.read(1048577)
                        if len(raw) > 1048576 or ref in definitions:
                            raise ValueError("Tool file bound or collision")
                        definitions[ref] = decode(raw.decode("utf-8"), 1048576)
                    else:
                        raise ValueError("Invalid tool source")
            walk(root, prefix)
        return cls(definitions, branches, locks)

    def resolve(self, symbol):
        _symbol(symbol)
        if symbol not in self._rows:
            raise ValueError("Unknown tool")
        return decode(self._rows[symbol])

    def expand(self, selection):
        if type(selection) not in (tuple, list):
            raise ValueError("Invalid tool selection")
        result = set()
        for ref in selection:
            _symbol(ref)
            if ref in self._rows:
                result.add(ref)
            elif ref in self._branches and ref not in self._locks:
                leaves = {key for key in self._rows if key.startswith(ref + ":")}
                if not leaves:
                    raise ValueError("Empty tool namespace")
                result.update(leaves)
            else:
                raise ValueError("Unknown or locked tool namespace")
        return tuple(sorted(result))

    def bind_arguments(self, symbol, arguments):
        row = self.resolve(symbol)
        if row["status"] != "active":
            raise ValueError("Inactive tool")
        arguments = decode(encode(arguments), row["runtime_limits"]["max_payload_size"])
        validate(row["input_schema"], arguments)
        pieces = []
        for part in row["handler"]["arguments"]:
            if "project_relative" in part:
                pieces.append(_project_path(row["scope_contract"]["resources"][0],
                                            arguments[part["project_relative"]],
                                            row["handler"]["ref"] == "ls"))
            else:
                pieces.append(part["literal"] if "literal" in part else encode(arguments[part["json"]]))
        return row["handler"]["ref"], " ".join(pieces)
