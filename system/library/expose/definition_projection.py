# deps: ["HC.CS"]
# libs: ["ERROR", "REST", "REST_HTTP", "SYMBOL_SYNTAX"]
# target: CP
"""Explicit trusted local authoring projection; no arbitrary remote CS or paths."""
import json
import os
import stat
import re
from pathlib import Path
from system.hc.cs.outcome import success
from system.hc.cs.parser import parse_line
from system.lib.contracts.symbol_syntax import bot_identity
from system.library.expose.rest import Rest
from system.library.expose.rest_http_cp import LocalRESTBinding

_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_-]*\Z")
_SEG = r"[A-Za-z0-9_-]+"
_ADDRESS = {
    "routine": re.compile(r"(?:&|#R:(?!system(?:[.:]|$)))[A-Za-z0-9_]+(?:[.:][A-Za-z0-9_]+)*\Z", re.I),
    "prompt": re.compile(r"#P:(?!system(?:[.:]|$))" + _SEG + r"(?:[.:]" + _SEG + r")*\Z", re.I),
    "tool": re.compile(r"#T:(?!system:)" + _SEG + ":" + _SEG + r"\Z", re.I),
    "mcp": re.compile(r"#MCP:" + _SEG + ":" + _SEG + r"\Z"),
    "memory": re.compile(r"\$" + _SEG + ":memory:" + _SEG + r"\Z"),
    "chat": re.compile(r"#BOT\Z"),
    "role": re.compile(r"#ROLE\Z"),
    "alias": re.compile(r"Q\Z"),
    "layout": re.compile(r"[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*\.tmpl\Z"),
}
_COLLECTION_ROOTS = {
    "routine": "&", "prompt": "#P", "tool": "#T", "mcp": "#MCP",
    "memory": "$studio:memory", "chat": "#BOT", "role": "#ROLE", "alias": "Q",
}
for _mode, _root in _COLLECTION_ROOTS.items():
    _ADDRESS[_mode] = re.compile("(?:" + _ADDRESS[_mode].pattern + ")|" + re.escape(_root) + r"\Z")
_LIMIT = 32768
_DEFAULTS = {"routine": {"lines": [], "calls": {}}, "prompt": "", "tool": {}, "mcp": {"endpoint":"http://127.0.0.1:9999/mcp","tools":[]}, "memory": None}
_HTML = b"""<!doctype html><html lang="en" data-theme="dark"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AIGMos Studio</title><link rel="stylesheet" href="/style/style.css">
<link rel="stylesheet" href="/authoring.css"><link rel="stylesheet" href="/authoring-overrides.css"><script type="module" src="/lib/webengine/diagnostics.js" data-backend-errors="true"></script><script type="module" src="/authoring.js"></script>
</head><body><main id="app"></main></body></html>"""


def _encode(value):
    return json.dumps(value, ensure_ascii=True, allow_nan=False, separators=(",", ":"))


def error_report(errors):
    """Bounded read-only projection of the existing BOOT ErrorSystem buffer."""
    source = errors.snapshot()
    records, used = [], 0
    for row in reversed(source[-200:]):
        # Original diagnostic records already contain redacted CS context.
        # Large records are shortened only in this detached projection.
        if len(_encode(row)) > 65536:
            message = str(row.get("message", ""))
            row = {"code": row.get("code"), "source": row.get("source"),
                   "message": message[:12000] + "\n[... report shortened ...]\n" + message[-12000:],
                   "truncated": True}
        size = len(_encode(row))
        if used + size > 1048576:
            break
        records.append(row)
        used += size
    return success({"records": list(reversed(records)), "total": len(source),
                    "omitted": len(source) - len(records)})


def routine_name(name):
    return (type(name) is str and 0 < len(name) <= 128 and
            all(part and all(c.isascii() and (c.isalnum() or c in "_-") for c in part)
                for part in name.split(".")))


def routine_inventory(restricted):
    """Project active arrays and native library definitions separately."""
    names = {}
    refs = (restricted("ls &*").require_success().value +
            restricted("ls #R*").require_success().value)
    for ref in refs:
        if type(ref) is not str:
            continue
        if ref.startswith("&"):
            name = ref[1:]
        elif ref.startswith("#R:"):
            name = ref[3:]
        else:
            continue
        if not all(routine_name(part) for part in name.split(":")):
            continue
        result = restricted("cat " + ref)
        if (not result.is_failure() and type(result.value) is list
                and all(type(line) is str and line.strip() for line in result.value)):
            names[ref] = ref.startswith("#R:system:")
            if len(names) > 512:
                raise ValueError("Routine inventory exceeds bounds")
    return names


def routine_document(restricted, ref, allowed=None):
    """Project exact native CS lines and their literal run references; never execute."""
    remaining = [512, _LIMIT]

    def document(lines, ancestors):
        calls = {}
        for line in lines:
            head, raw = parse_line(line)
            if head != "run" or not raw.startswith("&") or any(c.isspace() for c in raw):
                continue
            if not all(routine_name(part) for part in raw[1:].split(":")) or line in calls:
                continue
            child = {"target": raw}
            calls[line] = child
            if allowed is not None and not allowed(raw):
                child["status"] = "Outside entity scope"
                continue
            if raw in ancestors:
                child["status"] = "Cycle"
                continue
            if len(ancestors) >= 32 or min(remaining) <= 0:
                child["status"] = "Projection limit"
                continue
            result = restricted("cat " + raw)
            if result.is_failure() or type(result.value) is not list:
                child["status"] = "Unavailable"
                continue
            size = len(json.dumps(result.value, ensure_ascii=False).encode("utf-8"))
            if len(result.value) > remaining[0] or size > remaining[1]:
                child["status"] = "Projection limit"
                continue
            remaining[0] -= len(result.value)
            remaining[1] -= size
            child["document"] = document(result.value, ancestors + (raw,))
        return {"lines": lines, "calls": calls}

    lines = restricted("cat " + ref).require_success().value
    if type(lines) is not list:
        raise ValueError("Routine list required")
    return document(lines, (ref,))


def routine_entities(restricted, inventory):
    """Installed entity names and native namespaces; no separate registry."""
    result = restricted("get $system.install:modules")
    records = {} if result.is_failure() and result.error.record["code"] == "STATE_MISSING" else result.require_success().value
    names = {name for name in records if re.fullmatch(r"[A-Za-z0-9_]+", name)}
    for ref in inventory:
        match = re.match(r"&MM\.([A-Za-z0-9_]+)\.", ref)
        if match:
            names.add(match[1])
    return [{"name": name, "prefix": "&MM." + name + "."} for name in sorted(names)] + [
        {"name": "Active arrays", "prefix": "&"},
        {"name": "Library", "prefix": "#R:"}, {"name": "System", "prefix": "#R:system:"}]


def routine_value(raw):
    if type(raw) is not str or len(raw.encode("utf-8")) > _LIMIT:
        raise ValueError("Invalid routine text")
    lines = raw.splitlines()
    if not lines or any(not line.strip() or "\x00" in line for line in lines):
        raise ValueError("One command per line required")
    return lines


_COLOR_TOKENS = frozenset(("page-bg","surface-bg","surface-raised-bg","text-primary","text-secondary",
                           "text-muted","border-color","control-bg","control-bg-hover","control-fg",
                           "control-border","accent-bg","accent-fg","status-info","focus-ring"))
_SIZE_TOKENS = frozenset(("font-size-sm","font-size-md","font-size-lg","space-1","space-2","space-3",
                          "space-4","space-6","space-8","radius-sm","radius-md","control-height"))


def component_tokens(directory, module):
    """Selected trusted package data, typed CSS values scoped to a single component."""
    path = directory / "style/tokens.json"
    if not os.path.lexists(path):
        return ""
    if path.parent.is_symlink() or path.is_symlink():
        raise ValueError("Linked component style")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 8192:
            raise ValueError("Unsafe component tokens")
        data = json.loads(stream.read(8193).decode("utf-8"))
    if type(data) is not dict or set(data) - (_COLOR_TOKENS | _SIZE_TOKENS):
        raise ValueError("Unselected component token")
    rules = []
    for key, value in sorted(data.items()):
        valid = type(value) is str and (re.fullmatch(r"#[0-9a-fA-F]{6}", value) if key in _COLOR_TOKENS
                                        else re.fullmatch(r"(?:[0-4](?:\.[0-9]{1,2})?)rem", value))
        if not valid:
            raise ValueError("Invalid component token value")
        rules.append("--" + key + ":" + value + ";")
    return '.authoring-page[data-module="' + module + '"]{' + "".join(rules) + "}\n"


def tool_template(ref, target, *, listing=False):
    """Inactive draft only; Tool owner validates before publication."""
    return {"kind":"AIGMOS_TOOL", "protocol":"AIGMOS_TOOL_V1", "version":1,
            "id":ref[3:], "status":"inactive", "summary":"List shared symbolic memory" if listing else "Read the selected symbol",
            "handler":{"kind":"command_module","ref":"ls" if listing else "get","arguments":[{"literal":target}]},
            "input_schema":{"type":"object","properties":{},"required":[],"additionalProperties":False},
            "output_schema":({"type":"array","items":{"type":"string"}} if listing else {"type":"string"}),
            "scope_contract":{"resources":[target]},
            "effect_contract":{"effect_class":"read_only","confirmation_policy":"none_when_role_granted","dry_run_supported":True},
            "permission_contract":{"permissions":["read"]},
            "runtime_limits":{"timeout_ms":5000,"calls_per_minute":4,"concurrency":1,
                              "max_payload_size":1024,"max_output_size":16384,"retry":"none"},
            "audit_contract":{"required":True,"persistent":False}}


def prompt_inventory(restricted, collection=None):
    """Project exact text leaves of the explicitly admitted prompt collections."""
    from system.lib.contracts.symbol_syntax import system_prompt_roots, system_prompt_reference
    result = set()
    for root in system_prompt_roots(collection):
        for ref in restricted("ls " + root + "*").require_success().value:
            if not ref.startswith(root + ":"):
                continue
            try:
                system_prompt_reference(ref, collection)
            except ValueError:
                continue
            outcome = restricted("get " + ref).require_success()
            if type(outcome.value) is str:
                result.add(ref)
    return sorted(result)


class DefinitionProjection:
    """One selected document per installed component. Only fixed CS heads;
    request suffixes select existing declarations, never symbolic addresses.
    """
    def __init__(self, root, source, port, errors, execute, restricted, *, selected_layouts, public_assets, composition="studio", tool_commands=None, chat_target=None):
        self.root, self.source = Path(root), Path(source)
        self.execute, self.restricted, self.errors = execute, restricted, errors
        self.composition = composition
        self.tool_commands = tool_commands
        if chat_target not in (None, "#BOT"):
            raise ValueError("Invalid selected chat owner")
        self.chat_target = chat_target
        self.selected_layouts, self.public_assets = selected_layouts, public_assets
        self.docs = {}
        self._discovery_response = None
        mapping = Rest("#", self.read, errors, self.write, self._responds,
                       max_body_bytes=60000)
        self.binding = LocalRESTBinding(mapping, port, public_assets=self.assets)

    def assets(self):
        layouts = self.selected_layouts(self.composition)
        docs, pages, overrides = {}, [], []
        for module, layout in layouts:
            if not _NAME.fullmatch(module):
                raise ValueError("Invalid selected component")
            # Trusted package-definition file, never selected by a request.
            directory = self.root / "library/metamodules" / module
            path = directory / "web.json"
            for part in (directory.parent.parent, directory.parent, directory, path):
                if part.is_symlink():
                    raise ValueError("Unsafe authoring package")
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            with os.fdopen(fd, "rb") as stream:
                info = os.fstat(stream.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 4096:
                    raise ValueError("Unsafe authoring declaration")
                raw = stream.read(4097)
            if len(raw) > 4096:
                raise ValueError("Authoring declaration too large")
            spec = json.loads(raw.decode("utf-8"))
            if (type(spec) is not dict or set(spec) != {"title","mode","target","body"}
                    or spec["mode"] not in _ADDRESS or type(spec["target"]) is not str
                    or not _ADDRESS[spec["mode"]].fullmatch(spec["target"])
                    or type(spec["title"]) is not str or not 1 <= len(spec["title"]) <= 80
                    or type(spec["body"]) is not str):
                raise ValueError("Invalid authoring declaration")
            if spec["mode"] == "chat":
                if self.chat_target is None:
                    continue
                spec["target"] = self.chat_target
            elif spec["mode"] == "memory" and spec["target"] == "$studio:memory" and self.chat_target == "#BOT":
                spec["target"] = "#BOT:SM"
            ids = []
            def visit(node):
                if node["type"] == "panel":
                    ids.append(node["id"])
                for child in node.get("children", node.get("cells", [])):
                    visit(child)
            visit(layout)
            if spec["body"] not in ids:
                raise ValueError("Unselected authoring panel")
            docs[module] = spec
            overrides.append(component_tokens(directory, module))
            pages.append({"id": module, **spec, "layout": layout, "panels": ids})
        if not pages:
            raise ValueError("No selected authoring documents")
        payload = _encode(pages)
        data = ("export default JSON.parse(" + _encode(payload) + ");\n").encode("ascii")
        web = self.source / "system/library/web"
        result = self.public_assets(self.source, {
            "/": ("text/html; charset=utf-8", _HTML),
            "/authoring.js": ("text/javascript; charset=utf-8", (web / "authoring.js").read_bytes()),
            "/authoring.css": ("text/css; charset=utf-8", (web / "authoring.css").read_bytes()),
            "/authoring-overrides.css": ("text/css; charset=utf-8", "".join(overrides).encode("ascii")),
            "/authoring-data.js": ("text/javascript; charset=utf-8", data),
        })
        self.docs = docs
        return result

    def _doc(self, address, prefix):
        if not address.startswith(prefix):
            self.errors.fail("EXP_MISSING", "Unselected authoring route", "WEBENGINE")
        key = address[len(prefix):]
        if key not in self.docs:
            self.errors.fail("EXP_MISSING", "Unselected authoring route", "WEBENGINE")
        return self.docs[key]

    @staticmethod
    def _collection_name(mode, name):
        if type(name) is not str or len(name) > 256:
            return False
        if mode == "chat":
            return bot_identity(name)
        if mode == "routine":
            return ((name.startswith("&") or name.startswith("#R:"))
                    and all(routine_name(part) for part in (name[1:] if name.startswith("&") else name[3:]).split(":"))
                    and "-" not in name)
        leaf = _SEG + (r"(?:\." + _SEG + r")*" if mode == "prompt" else "")
        if not re.fullmatch(_SEG + r"(?::" + _SEG + r")*:" + leaf, name) and not re.fullmatch(leaf, name):
            return False
        if mode in ("chat", "alias", "memory"):
            return ":" not in name and len(name) <= 64
        if mode == "mcp" and name.count(":") != 1:
            return False
        return True

    @staticmethod
    def _readonly(mode, name):
        if mode == "routine":
            return name.startswith("#R:system:") or name == "#R:system"
        return mode in ("role", "prompt", "tool") and re.split(r"[:.]", name)[0].casefold() == "system"

    def _root(self, mode):
        if mode == "chat":
            return self.chat_target
        if mode == "memory" and self.chat_target == "#BOT":
            return "#BOT:SM"
        return _COLLECTION_ROOTS.get(mode)

    def _name_allowed(self, mode, name):
        if mode == "memory" and self.chat_target == "#BOT":
            return (name == "#" or (type(name) is str and len(name) <= 256
                    and re.fullmatch(_SEG + r"(?::" + _SEG + r")*", name) is not None
                    and all(len(part) <= 64 for part in name.split(":"))))
        return self._collection_name(mode, name)

    def _collection(self, address, prefix):
        base, _, suffix = address.rpartition(":")
        if not base.startswith(prefix):
            return None
        spec = self._doc(base, prefix)
        if spec["target"] != self._root(spec["mode"]):
            return None
        if suffix == "list":
            return spec, None
        if not suffix.startswith("item-") or len(suffix) > 517:
            raise ValueError("Invalid collection selection")
        name = bytes.fromhex(suffix[5:]).decode("ascii")
        if name.encode("ascii").hex() != suffix[5:] or not self._name_allowed(spec["mode"], name):
            raise ValueError("Invalid definition name")
        return spec, name

    @staticmethod
    def _item_target(spec, name):
        if spec["mode"] == "memory" and spec["target"] == "#BOT:SM" and name == "#":
            return spec["target"]
        if spec["mode"] == "routine":
            return name
        return spec["target"] + ("." if spec["mode"] == "chat" else ":") + name

    def _discover_target(self, address, prefix):
        base = address[:-9]
        if ":item-" in base:
            spec, name = self._collection(base, prefix)
            if spec["mode"] != "mcp" or name is None:
                raise ValueError("Unselected discovery")
            return spec["target"] + ":" + name
        spec = self._doc(base, prefix)
        if spec["mode"] != "mcp" or spec["target"] == "#MCP":
            raise ValueError("Unselected discovery")
        return spec["target"]

    def _responds(self, address):
        if address.endswith(":discover"):
            self._discover_target(address, "?REST:document:")
            return True
        return False

    def _routine_value(self, value):
        return routine_value(value)

    def read(self, address):
        if address == "?REST:diagnostics:errors":
            return error_report(self.errors)
        if address.endswith(":system-prompts") and ":item-" in address:
            spec, name = self._collection(address[:-15], "?REST:document:")
            if spec["mode"] != "chat" or self.chat_target != "#BOT" or name is None:
                raise ValueError("Unselected system prompt selector")
            declaration = self.restricted("get #BOT." + name).require_success().value
            refs = prompt_inventory(self.restricted, declaration.get("prompt_collection"))
            selected = self.restricted("get #BOT." + name + ":system")
            active = ("" if selected.is_failure() and selected.error.record["code"] == "STATE_MISSING"
                      else selected.require_success().value)
            return success({"items": sorted(set(refs)), "active": active})
        if address.endswith(":commands"):
            spec = self._doc(address[:-9], "?REST:document:")
            if spec["mode"] != "tool" or not callable(self.tool_commands):
                raise ValueError("Unselected command inventory")
            return success(self.tool_commands())
        if address.endswith(":discover"):
            self._discover_target(address, "?REST:document:")
            payload, self._discovery_response = self._discovery_response, None
            if payload is None or payload[0] != address:
                self.errors.fail("EXP_MISSING", "No current discovery response", "WEBENGINE")
            return success(payload[1])
        if ":item-" in address and ":models-" in address:
            base, provider = address.rsplit(":models-", 1)
            spec, name = self._collection(base, "?REST:document:")
            rows = self.restricted("q.aliases").require_success().value
            if spec["mode"] != "alias" or name not in rows or not re.fullmatch(_SEG, provider):
                raise ValueError("Unselected model catalog")
            return self.restricted("q.alias.models " + provider)
        if address.endswith(":list") or ":item-" in address:
            selected = self._collection(address, "?REST:document:")
            if selected is None:
                raise ValueError("Unselected definition collection")
            spec, name = selected
            target, mode = spec["target"], spec["mode"]
            if mode == "alias":
                rows = self.restricted("q.aliases").require_success().value
                if name is None:
                    return success(sorted(rows))
                row = rows[name]
                return success({key: row[key] for key in ("provider", "model", "digest", "num_ctx", "max_tokens",
                                                          "temperature", "top_p", "presence_penalty") if key in row})
            if mode == "routine":
                inventory = routine_inventory(self.restricted)
                if name is None:
                    entities = routine_entities(self.restricted, inventory)
                    prefixes = tuple(row["prefix"] for row in entities)
                    return success({"entities": entities,
                                    "items": [{"name": ref, "read_only": readonly}
                                              for ref, readonly in sorted(inventory.items())
                                              if ref.startswith(prefixes)]})
                if name not in inventory:
                    return success({"lines": [], "calls": {}})
                return success(routine_document(self.restricted, name))
            if name is None:
                refs = self.restricted("ls " + target + "*").require_success().value
                prefix = target + ("." if mode == "chat" else ":")
                entries = [{"name": ref[len(prefix):], "read_only": self._readonly(mode, ref[len(prefix):])}
                           for ref in refs if type(ref) is str and ref.startswith(prefix)
                           and self._name_allowed(mode, ref[len(prefix):])]
                if mode == "memory" and target == "#BOT:SM":
                    entries.insert(0, {"name": "#", "read_only": False})
                return success(entries)
            result = self.restricted("cat " + self._item_target(spec, name))
            if result.is_failure() and result.error.record["code"] == "STATE_MISSING":
                if mode == "chat":
                    draft = {"alias":"default", "root":"#BOT."+name, "input":"$"+name+":input",
                             "role":"#ROLE:system:jeeves"}
                    if "." not in name:
                        draft.update(prompt_scope="#P:"+name, tool_scope="#T:"+name, mcp_scope="#MCP:"+name)
                    return success(draft)
                if mode == "role":
                    return success({"kind":"role", "protocol":"AIGMOS_ROLE_V1", "version":1,
                                    "role_id":name.split(":")[-1], "system_prompt":"You are a helpful assistant."})
                if mode == "tool":
                    return success(tool_template(target + ":" + name, "$studio:memory:architecture"))
                return success(_DEFAULTS[mode])
            return result
        spec = self._doc(address, "?REST:document:")
        mode, target = spec["mode"], spec["target"]
        if target == self._root(mode):
            raise ValueError("Select an exact collection item")
        if mode == "layout":
            draft = "$studio:drafts:" + target.replace("/", ":")
            result = self.restricted("cat " + draft)
            if result.is_failure() and result.error.record["code"] == "STATE_MISSING":
                result = self.restricted("site.open " + target).require_success()
                return success(result.value["draft"]["raw"])
            return result
        result = self.restricted("cat " + target)
        if result.is_failure() and result.error.record["code"] == "STATE_MISSING":
            return success(_DEFAULTS[mode])
        if mode == "routine" and not result.is_failure():
            return success(routine_document(self.restricted, target))
        return result

    def write(self, address, value):
        if address.endswith(":system-prompts") and ":item-" in address:
            spec, name = self._collection(address[:-15], "#REST:document:")
            if spec["mode"] != "chat" or self.chat_target != "#BOT" or name is None or type(value) is not str:
                raise ValueError("Unselected system prompt selector")
            return self.execute("set #BOT." + name + ":system " + _encode(value))
        if address.endswith(":discover"):
            target = self._discover_target(address, "#REST:document:")
            if value != {}:
                raise ValueError("Unselected discovery operation")
            self._discovery_response = None
            result = self.execute("mcp.discover " + target).require_success()
            self._discovery_response = ("?" + address[1:], result.value)
            return success()
        if ":item-" in address:
            removing = address.endswith(":delete")
            selected = self._collection(address[:-7] if removing else address, "#REST:document:")
            if selected is None:
                raise ValueError("Unselected definition collection")
            spec, name = selected
            mode = spec["mode"]
            if name is None or len(_encode(value)) > _LIMIT or self._readonly(mode, name):
                raise ValueError("Invalid writable definition")
            target = self._item_target(spec, name)
            if mode == "routine":
                inventory = routine_inventory(self.restricted)
                if inventory.get(name, False) or name.startswith("#R:system:"):
                    raise ValueError("Read-only System routine")
                if removing and name not in inventory:
                    raise ValueError("Unselected routine")
                target = name
            if removing:
                if mode == "alias" or value != {}:
                    raise ValueError("Invalid deletion")
                return self.execute("delete " + target)
            if mode == "alias":
                if type(value) is not dict:
                    raise ValueError("Alias selection must be an object")
                return self.execute("q.alias " + _encode({"alias":name, "selection":value}))
            if mode == "routine":
                value = self._routine_value(value)
            elif mode == "prompt" and type(value) is not str:
                raise ValueError("Prompt must be text")
            elif mode in ("role", "chat", "tool", "mcp") and type(value) is not dict:
                raise ValueError("Object definition required")
            return self.execute("set " + target + " " + _encode(value))
        spec = self._doc(address, "#REST:document:")
        mode, target = spec["mode"], spec["target"]
        if target == self._root(mode):
            raise ValueError("Select an exact collection item")
        if len(_encode(value)) > 60000 or (type(value) is str and len(value.encode("utf-8")) > _LIMIT):
            raise ValueError("Authoring document too large")
        if mode in ("routine", "prompt", "layout") and type(value) is not str:
            raise ValueError("Text document required")
        if mode == "layout":
            return self.execute("set $studio:drafts:" + target.replace("/", ":") + " " + _encode(value))
        if mode == "routine":
            value = self._routine_value(value)
        if mode in ("tool", "mcp"):
            if type(value) is not dict:
                raise ValueError("Object definition required")
        return self.execute("set " + target + " " + _encode(value))
