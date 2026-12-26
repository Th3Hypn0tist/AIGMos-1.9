# deps: ["HC.CS"]
# libs: ["ERROR", "REST"]
# target: CP
"""Explicit trusted local authoring projection; no arbitrary remote CS or paths."""
import json
import re
import secrets
from pathlib import Path
from system.hc.cs.outcome import success
from system.library.expose.rest import Rest
from system.library.expose.rest_http_cp import LocalRESTBinding

_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_-]*\Z")
_SEG = r"[A-Za-z0-9_-]+"
_ADDRESS = {
    "routine": re.compile(r"#R:(?!system(?:[.:]|$))" + _SEG + r"(?:[.:]" + _SEG + r")*\Z", re.I),
    "prompt": re.compile(r"#P:(?!system(?:[.:]|$))" + _SEG + r"(?:[.:]" + _SEG + r")*\Z", re.I),
    "tool": re.compile(r"#T:(?!system:)" + _SEG + ":" + _SEG + r"\Z", re.I),
    "mcp": re.compile(r"#MCP:" + _SEG + ":" + _SEG + r"\Z"),
    "memory": re.compile(r"\$" + _SEG + ":memory:" + _SEG + r"\Z"),
    "chat": re.compile(r"#CHAT\Z"),
    "role": re.compile(r"#ROLE\Z"),
    "alias": re.compile(r"Q\Z"),
    "layout": re.compile(r"[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*\.tmpl\Z"),
}
_LIMIT = 32768
_DEFAULTS = {"routine": "", "prompt": "", "tool": {}, "mcp": {"endpoint":"http://127.0.0.1:9999/mcp","tools":[]}, "memory": None}
_HTML = b"""<!doctype html><html lang="en" data-theme="dark"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AIGMos Studio</title><link rel="stylesheet" href="/style/style.css">
<link rel="stylesheet" href="/authoring.css"><script type="module" src="/authoring.js"></script>
</head><body><main id="app"></main></body></html>"""


def _encode(value):
    return json.dumps(value, ensure_ascii=True, allow_nan=False, separators=(",", ":"))


class DefinitionProjection:
    """One selected document per installed component. Only fixed CS heads;
    request suffixes select existing declarations, never symbolic addresses.
    """
    def __init__(self, root, source, port, errors, execute, restricted, *, selected_layouts, public_assets, composition="studio"):
        self.root, self.source = Path(root), Path(source)
        self.execute, self.restricted, self.errors = execute, restricted, errors
        self.composition = composition
        self.selected_layouts, self.public_assets = selected_layouts, public_assets
        self.docs = {}
        self._discovery_response = None
        mapping = Rest("#", self.read, errors, self.write, self._responds,
                       max_body_bytes=60000)
        self.binding = LocalRESTBinding(mapping, port, public_assets=self.assets)

    def assets(self):
        layouts = self.selected_layouts(self.composition)
        docs, pages = {}, []
        for module, layout in layouts:
            if not _NAME.fullmatch(module):
                raise ValueError("Invalid selected component")
            # Trusted package-definition file, never selected by a request.
            directory = self.root / "library/metamodules" / module
            for path in (directory, directory / "web.json"):
                if path.is_symlink():
                    raise ValueError("Unsafe authoring package")
            with (directory / "web.json").open("rb") as stream:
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

    def _responds(self, address):
        return address.endswith(":discover") and self._doc(address[:-9], "?REST:document:")["mode"] == "mcp"

    def _collection(self, address, prefix):
        base, _, suffix = address.rpartition(":")
        if not base.startswith(prefix):
            return None
        spec = self._doc(base, prefix)
        if spec["mode"] not in ("chat", "role", "alias"):
            return None
        if suffix == "list":
            return spec, None
        # Hex encodes one exact logical name; no user-controlled CS grammar.
        if not suffix.startswith("item-") or len(suffix) > 517:
            raise ValueError("Invalid collection selection")
        name = bytes.fromhex(suffix[5:]).decode("ascii")
        if name.encode("ascii").hex() != suffix[5:] or not re.fullmatch(_SEG + r"(?::" + _SEG + r")*", name):
            raise ValueError("Invalid definition name")
        if spec["mode"] in ("chat", "alias") and (":" in name or len(name) > 64):
            raise ValueError("Invalid chat identity")
        return spec, name

    def read(self, address):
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
            if name is None:
                refs = self.restricted("ls " + target + "*").require_success().value
                prefix = target + ":"
                return success([{"name": ref[len(prefix):], "read_only": mode == "role" and
                                  ref[len(prefix):].split(":")[0].casefold() == "system"}
                                for ref in refs if type(ref) is str and ref.startswith(prefix)
                                and re.fullmatch(_SEG + r"(?::" + _SEG + r")*", ref[len(prefix):])])
            result = self.restricted("cat " + target + ":" + name)
            if result.is_failure() and result.error.record["code"] == "STATE_MISSING":
                if mode == "chat":
                    return success({"alias":"default", "root":"$Q:"+name, "input":"$"+name+":input",
                                    "role":"#ROLE:system:jeeves", "prompt_scope":"#P:"+name,
                                    "tool_scope":"#T:"+name, "mcp_scope":"#MCP:"+name})
                return success({"kind":"AIGMOS_ROLE", "protocol":"AIGMOS_ROLE_V1", "version":1,
                                "role_id":name.split(":")[-1], "system_prompt":"You are a helpful assistant."})
            return result
        if address.endswith(":discover"):
            spec = self._doc(address[:-9], "?REST:document:")
            payload, self._discovery_response = self._discovery_response, None
            if spec["mode"] != "mcp" or payload is None or payload[0] != address:
                self.errors.fail("EXP_MISSING", "No current discovery response", "WEBENGINE")
            return success(payload[1])
        spec = self._doc(address, "?REST:document:")
        mode, target = spec["mode"], spec["target"]
        if mode in ("chat", "role", "alias"):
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
            return success("\n".join(result.value) + "\n")
        return result

    def write(self, address, value):
        if ":item-" in address:
            selected = self._collection(address, "#REST:document:")
            if selected is None:
                raise ValueError("Unselected definition collection")
            spec, name = selected
            if (name is None or type(value) is not dict or len(_encode(value)) > _LIMIT
                    or spec["mode"] == "role" and name.split(":")[0].casefold() == "system"):
                raise ValueError("Invalid writable definition")
            if spec["mode"] == "alias":
                return self.execute("q.alias " + _encode({"alias":name, "selection":value}))
            return self.execute("set " + spec["target"] + ":" + name + " " + _encode(value))
        if address.endswith(":discover"):
            spec = self._doc(address[:-9], "#REST:document:")
            if spec["mode"] != "mcp" or value != {}:
                raise ValueError("Unselected discovery operation")
            self._discovery_response = None
            result = self.execute("mcp.discover " + spec["target"]).require_success()
            self._discovery_response = ("?" + address[1:], result.value)
            return success()
        spec = self._doc(address, "#REST:document:")
        mode, target = spec["mode"], spec["target"]
        if mode in ("chat", "role", "alias"):
            raise ValueError("Select an exact collection item")
        if len(_encode(value)) > 60000 or (type(value) is str and len(value.encode("utf-8")) > _LIMIT):
            raise ValueError("Authoring document too large")
        if mode in ("routine", "prompt", "layout") and type(value) is not str:
            raise ValueError("Text document required")
        if mode == "layout":
            return self.execute("site.save " + _encode({"path": target, "raw": value}))
        if mode == "routine":
            lines = value.splitlines()
            if not lines or any(not line.strip() or "\x00" in line for line in lines):
                raise ValueError("One nonempty command per line required")
            # Existing TER validation against an isolated temporary entry.
            temp = "$definition_editor:routine:" + secrets.token_hex(16)
            self.execute("set " + temp + " " + _encode(lines)).require_success()
            try:
                self.execute("run.validate " + temp).require_success()
            finally:
                self.execute("delete " + temp).require_success()
            value = lines
        if mode in ("tool", "mcp"):
            if type(value) is not dict:
                raise ValueError("Object definition required")
        return self.execute("set " + target + " " + _encode(value))
