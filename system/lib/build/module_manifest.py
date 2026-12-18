# deps: ["HC.CS"]
# libs: ["ADAPTER_REGISTRY", "ERROR"]
# target: CP
"""Offline common-manifest preflight for the existing source builder.

CMM v0.1.0 + adapter delta v0.1.1 + alias clarification v0.1.2, MEC v0.1.0, BEM v0.1.0. No module execution or admission.
The pinned schema remains the only structural authority. This intentionally
supports only its keyword subset, not arbitrary JSON Schema documents.
"""
import ast
from copy import deepcopy
import hashlib
import json
import math
import re
from pathlib import Path
from system.hc.cs.command_registry import command_name_from_source
from system.lib.adapter_registry import AdapterRegistry
from system.lib.contracts.errors import Error


CONTRACT = "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json"
CONTRACT_BLOB = "a3334e54dcc732d244647a57d6573edabbeea5ee"
ADAPTER_DELTA = "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.1.json"
ADAPTER_DELTA_BLOB = "71052f2879459bf4da0b622d3075f6c6ae4721c5"
ALIAS_CONTRACT = "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.2.json"
ALIAS_CONTRACT_BLOB = "dea9780b58c676f37b88e7610c3afec68d348e96"


class ManifestError(ValueError):
    pass


def _fail(path, reason):
    raise ManifestError(path + ": " + reason)


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            _fail(key, "duplicate JSON member")
        result[key] = value
    return result


def _constant(value):
    _fail("JSON", "non-finite number " + value)


def _float(value):
    number = float(value)
    if not math.isfinite(number):
        _fail("JSON", "non-finite number")
    return number


def _decode(raw):
    if type(raw) is not bytes or len(raw) > 16777216:
        _fail("JSON", "expected bounded UTF-8 bytes")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs,
                          parse_constant=_constant, parse_float=_float)
    except (UnicodeError, ValueError, RecursionError) as error:
        if isinstance(error, ManifestError):
            raise
        raise ManifestError("Invalid manifest JSON") from error


def _blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\x00" + raw).hexdigest()


def _pinned(root, relative, digest):
    path = (root / relative).resolve()
    if root not in path.parents or not path.is_file():
        _fail(relative, "missing pinned contract")
    raw = path.read_bytes()
    if _blob(raw) != digest:
        _fail(relative, "contract blob mismatch")
    return _decode(raw)


def _equal(a, b):
    # JSON booleans are not numbers. Object order is immaterial.
    if type(a) is bool or type(b) is bool:
        return type(a) is type(b) and a == b
    if type(a) is list and type(b) is list:
        return len(a) == len(b) and all(_equal(x, y) for x, y in zip(a, b))
    if type(a) is dict and type(b) is dict:
        return a.keys() == b.keys() and all(_equal(a[k], b[k]) for k in a)
    if type(a) is not type(b) and not (type(a) in (int, float) and type(b) in (int, float)):
        return False
    return a == b


def _key(value, depth=0):
    if depth > 64:
        _fail("JSON", "nested value exceeds bound")
    if type(value) is dict:
        return ("object", tuple((k, _key(v, depth+1)) for k, v in sorted(value.items())))
    if type(value) is list:
        return ("array", tuple(_key(v, depth+1) for v in value))
    if type(value) in (int, float):
        return ("number", value)
    return (type(value).__name__, value)


def _type(value, name):
    if name == "integer":
        return type(value) is int or (type(value) is float and value.is_integer())
    kinds = {"object": dict, "array": list, "string": str, "null": type(None)}
    if name not in kinds:
        _fail("schema", "unsupported type " + name)
    return type(value) is kinds[name]


# Only the pinned contract's schema vocabulary. Unknown keywords are a
# contract implementation error, never silently skipped.
_KEYWORDS = {"$schema", "$id", "$defs", "$ref", "type", "const", "enum",
             "pattern", "minLength", "minimum", "minItems", "minProperties",
             "uniqueItems", "items", "properties", "required", "propertyNames",
             "additionalProperties", "allOf", "if", "then"}


def _local_path(value):
    if (type(value) is not str or not value or "\\" in value or "\x00" in value
            or any(c.isspace() for c in value) or any(p in ("", ".", "..") for p in value.split("/"))):
        _fail("binding", "expected exact relative path")
    return value


def _resolve_local(manifest_path, manifest, reference, files, evidence):
    """Resolve candidate module-local JSON pointer from captured bytes only."""
    filename, separator, pointer = reference.partition("#")
    _local_path(filename)
    if not separator or not pointer.startswith("/") or not filename.endswith(".json"):
        _fail(reference, "expected module-local JSON pointer")
    if filename not in manifest["resources"]:
        _fail(reference, "reference file not declared in manifest resources")
    path = manifest_path.rsplit("/", 1)[0] + "/" + filename
    if path == manifest_path or path not in files:
        _fail(reference, "unresolved captured module reference")
    raw = files[path]
    value = _decode(raw)
    for key in pointer[1:].split("/"):
        # JSON Pointer escapes must be well-formed; no reference traversal
        # outside this one already captured JSON document.
        if re.search(r"~(?![01])", key):
            _fail(reference, "invalid JSON pointer escape")
        key = key.replace("~1", "/").replace("~0", "~")
        if type(value) is not dict or key not in value:
            _fail(reference, "unresolved module reference pointer")
        value = value[key]
    evidence[path] = hashlib.sha256(raw).hexdigest()
    return value


def _unique_typed_ports(ports, path):
    if type(ports) is not list:
        _fail(path, "typed ports must be explicit arrays")
    names = set()
    for port in ports:
        if (type(port) is not dict or set(port) != {"name", "type_ref"}
                or any(type(port[key]) is not str or not port[key].strip() for key in port)):
            _fail(path, "invalid typed port declaration")
        if port["name"] in names:
            _fail(path, "duplicate typed port name")
        names.add(port["name"])


def _static_export(path, export, raw):
    """Only a direct Python declaration, not proof of runtime callability."""
    parts = export.split(".")
    if (len(parts) not in (1, 2)
            or any(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", part) is None for part in parts)):
        _fail(path, "unsupported Python export identity")
    try:
        tree = ast.parse(raw.decode("utf-8"), filename=path)
    except (UnicodeError, SyntaxError, ValueError) as error:
        raise ManifestError(path + ": invalid selected Python binding source") from error
    definitions = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
    nodes = [node for node in tree.body if isinstance(node, definitions) and node.name == parts[0]]
    if len(nodes) != 1:
        _fail(path, "missing or ambiguous Python export " + export)
    node = nodes[0]
    if len(parts) == 2:
        if not isinstance(node, ast.ClassDef):
            _fail(path, "unsupported nested Python export " + export)
        nodes = [child for child in node.body if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef))
                 and child.name == parts[1]]
        if len(nodes) != 1:
            _fail(path, "missing or ambiguous Python method " + export)
        node = nodes[0]
    return node.lineno



def _static_alias_registration(source, export, raw, target, alias):
    """Recognize the existing explicit, straight-line Python registry binding.

    This is deliberately not a generic AST execution emulator. A different
    composition pattern needs separate evidence, not an inferred alias.
    """
    tree = ast.parse(raw.decode("utf-8"), filename=source)
    binders = [node for node in tree.body if isinstance(node, ast.FunctionDef)
               and node.name == export]
    if len(binders) != 1:
        _fail(alias, "alias binder must be one explicit function")
    calls = []
    for stmt in binders[0].body:
        if not isinstance(stmt, ast.Expr) or not isinstance(stmt.value, ast.Call):
            continue
        call = stmt.value
        if not isinstance(call.func, ast.Attribute) or not isinstance(call.func.value, ast.Name):
            continue
        if call.func.attr not in ("register", "register_source") or not call.args:
            continue
        name = call.args[0]
        if not isinstance(name, ast.Constant) or type(name.value) is not str:
            continue
        if (call.func.attr, name.value) in (("register", alias), ("register_source", "/" + source)):
            calls.append(call)
    regular = [call for call in calls if call.func.attr == "register_source"]
    aliases = [call for call in calls if call.func.attr == "register"]
    if len(regular) != 1 or len(aliases) != 1:
        _fail(alias, "missing or ambiguous explicit alias registration")
    primary, alternative = regular[0], aliases[0]
    def descriptor(call):
        if (len(call.args) != 2 or not isinstance(call.args[1], ast.Name)
                or len(call.keywords) != 1 or call.keywords[0].arg != "effect"
                or not isinstance(call.keywords[0].value, ast.Constant)
                or call.keywords[0].value.value not in ("read", "compute", "result", "write", "control")):
            _fail(alias, "unsupported explicit alias registration binding")
        return (call.func.value.id, call.args[1].id, call.keywords[0].value.value)
    if (command_name_from_source("/" + source) != target
            or descriptor(primary) != descriptor(alternative)):
        _fail(alias, "alias handler or effect differs from primary registration")
    return {"primary_line": primary.lineno, "alias_line": alternative.lineno,
            "effect": descriptor(primary)[2]}


def _manifest_bindings(owner, manifest, manifest_path, selected_sources, files, adapter_contract=None):
    """Candidate CP static reference evidence over the selected snapshot.

    This is not a loader, executable ABI, lifecycle completion, or permission.
    """
    evidence, bindings = {}, []
    def binding(entry, value, command=None):
        if (type(value) is not dict or set(value) != {"artifact_ref", "export"}
                or any(type(v) is not str or not v for v in value.values())):
            _fail(entry, "invalid implementation binding")
        source = _local_path(value["artifact_ref"])
        if selected_sources.get(source) != owner or not source.endswith(".py"):
            _fail(entry, "binding artifact not selected for declaring module")
        if command is not None:
            try:
                expected = command_name_from_source("/" + source)
            except ValueError as error:
                raise ManifestError(entry + ": invalid selected CS source identity") from error
            if expected != command:
                _fail(entry, "declared CS identity differs from source binding")
        raw = files[source]
        line = _static_export(source, value["export"], raw)
        record = {"entry": entry, "artifact_ref": source, "export": value["export"],
                  "line": line, "sha256": hashlib.sha256(raw).hexdigest()}
        bindings.append(record)
        return record

    def resolve(reference):
        return _resolve_local(manifest_path, manifest, reference, files, evidence)

    entries = manifest["entrypoints"]
    if adapter_contract is not None:
        binding("factory", entries["factory"])
        for method, value in sorted(entries["methods"].items()):
            if value["export"].rsplit(".", 1)[-1] != method:
                _fail(method, "adapter method export identity differs from interface method")
            binding("methods/" + method, value)
    for name, value in (() if adapter_contract is not None else sorted(entries.items())):
        if name in ("commands", "operations"):
            for identity, operation in sorted(value.items()):
                interface = resolve(operation["interface_ref"])
                if (type(interface) is not dict or interface.get("module_id") != owner
                        or interface.get("operation_id") != identity
                        or interface.get("type") != manifest["type"]):
                    _fail(identity, "interface identity differs from declared entrypoint")
                _unique_typed_ports(interface.get("inputs"), identity + "/inputs")
                _unique_typed_ports(interface.get("outputs"), identity + "/outputs")
                alias = None
                if "alias_of" in interface:
                    alias = interface["alias_of"]
                    if (name != "commands" or manifest["protocol"] != "AIGMOS_MODULE_V2"
                            or type(alias) is not str or alias == identity or alias not in value):
                        _fail(identity, "invalid explicit command alias target")
                    primary = value[alias]
                    primary_interface = resolve(primary["interface_ref"])
                    if (type(primary_interface) is not dict or "alias_of" in primary_interface
                            or primary_interface.get("operation_id") != alias
                            or {k: v for k, v in primary_interface.items() if k != "operation_id"}
                            != {k: v for k, v in interface.items() if k not in ("alias_of", "operation_id")}
                            or primary["implementation"] != operation["implementation"]
                            or primary.get("backend_operation") != operation.get("backend_operation")):
                        _fail(identity, "alias interface or implementation differs from primary")
                record = binding(name + "/" + identity, operation["implementation"],
                                 alias if alias is not None else identity if name == "commands" else None)
                if alias is not None:
                    record["alias_of"] = alias
                    record["alias_registration"] = _static_alias_registration(
                        record["artifact_ref"], record["export"], files[record["artifact_ref"]], alias, identity)
                record["interface_ref"] = operation["interface_ref"]
        else:
            binding(name, value)
    plan = resolve(manifest["lifecycle"]["cleanup_plan_ref"])
    if (type(plan) is not dict or plan.get("module_id") != owner
            or type(plan.get("actions")) is not list
            or any(type(action) is not str or not action.strip() for action in plan["actions"])):
        _fail(owner, "invalid local cleanup plan reference")
    adapter_release = False
    for resource in manifest["lifecycle"]["runtime_resources"]:
        release = resolve(resource["release_ref"])
        if (type(release) is not dict or release.get("module_id") != owner
                or release.get("resource_id") != resource["id"]
                or release.get("managed_by") != resource["managed_by"]):
            _fail(owner, "release reference differs from resource identity or owner")
        if "adapter_method" in release:
            if (adapter_contract is None or "implementation" in release
                    or type(release["adapter_method"]) is not str
                    or release["adapter_method"] not in entries["methods"]):
                _fail(owner, "invalid adapter release method reference")
            if resource["managed_by"] == "runtime" and release["adapter_method"] == "close":
                adapter_release = True
        elif "implementation" in release:
            if adapter_contract is not None and release["implementation"] == entries["methods"]["close"]:
                _fail(owner, "adapter close release must reference existing method binding")
            binding("resource/" + resource["id"] + "/release", release["implementation"])
        elif resource["managed_by"] == "module":
            _fail(owner, "module-managed release needs an implementation binding")
    if adapter_contract is not None and not adapter_release:
        _fail(owner, "adapter instance release must bind mandatory close method")
    result = {"bindings": bindings, "reference_files": dict(sorted(evidence.items())),
            "cleanup_plan_ref": manifest["lifecycle"]["cleanup_plan_ref"],
            "runtime_release_refs": [resource["release_ref"] for resource in manifest["lifecycle"]["runtime_resources"]],
            "status": "static_reference_evidence_only"}
    if adapter_contract is not None:
        result["adapter_profiles"] = adapter_contract
    return result


def _adapter_contract(owner, manifest, registry):
    if manifest["protocol"] != "AIGMOS_MODULE_V2":
        _fail(owner, "V1 adapter requires explicit factory/profile migration")
    if not isinstance(registry, AdapterRegistry):
        _fail(owner, "selected sealed adapter profile registry required")
    try:
        catalog = registry.profile_contracts()
    except Error as error:
        raise ManifestError(owner + ": adapter profile registry is not sealed") from error
    entry = manifest["entrypoints"]
    if not re.fullmatch(r"[a-z][a-z0-9_]*", entry["registry_name"]):
        _fail(owner, "invalid adapter registry name")
    profiles = entry["profiles"]
    if not set(profiles).issubset(catalog["profiles"]):
        _fail(owner, "unresolved selected adapter profile")
    required = set(catalog["lifecycle_methods"])
    for profile in profiles:
        required.update(catalog["profiles"][profile])
    if required != set(entry["methods"]):
        _fail(owner, "adapter method set differs from selected profiles and lifecycle")
    if set(manifest["provides"]) != set(profiles):
        _fail(owner, "adapter provides projection differs from selected profiles")
    return {"registry_name": entry["registry_name"],
            "profiles": {name: sorted(catalog["profiles"][name]) for name in sorted(profiles)},
            "required_methods": sorted(required)}


class ManifestSpec:
    def __init__(self, repository_root):
        root = Path(repository_root).resolve()
        contract = _pinned(root, CONTRACT, CONTRACT_BLOB)
        self._schema = contract["schema"]
        self._refs = {self._schema["$id"]: self._schema}
        for entry in contract["offline_ref_registry"]:
            uri = entry["uri"]
            if uri in self._refs:
                _fail(uri, "duplicate contract URI")
            self._refs[uri] = _pinned(root, entry["path"], entry["blob_sha"])
        self._root_uri = self._schema["$id"]
        delta = _pinned(root, ADAPTER_DELTA, ADAPTER_DELTA_BLOB)
        if delta["base_contract"] != {"path": CONTRACT, "blob_sha": CONTRACT_BLOB,
                                      "protocol": self._schema["properties"]["protocol"]["const"]}:
            _fail("schema", "adapter delta base contract mismatch")
        alias_contract = _pinned(root, ALIAS_CONTRACT, ALIAS_CONTRACT_BLOB)
        if (alias_contract["base_contract"] != {"path": CONTRACT, "blob_sha": CONTRACT_BLOB}
                or alias_contract["adapter_delta"] != {"path": ADAPTER_DELTA,
                    "blob_sha": ADAPTER_DELTA_BLOB, "protocol": delta["schema_delta"]["protocol"]}):
            _fail("schema", "alias clarification base contract mismatch")
        update = delta["schema_delta"]
        self._v2 = deepcopy(self._schema)
        self._v2["$id"] = update["schema_id"]
        self._v2["properties"]["protocol"] = {"const": update["protocol"]}
        adapters = [branch for branch in self._v2["allOf"]
                    if branch["if"]["properties"]["type"]["const"] == "adapter"]
        if len(adapters) != 1:
            _fail("schema", "ambiguous adapter delta target")
        adapters[0]["then"]["properties"]["entrypoints"] = update["replace_adapter_entrypoints"]
        if self._v2["$id"] in self._refs:
            _fail("schema", "duplicate adapter delta schema identity")
        self._refs[self._v2["$id"]] = self._v2
        self._schemas = {self._schema["properties"]["protocol"]["const"]: self._schema,
                         self._v2["properties"]["protocol"]["const"]: self._v2}

    def _ref(self, reference, uri):
        base, sep, pointer = reference.partition("#")
        base = base or uri
        if base not in self._refs or (sep and not pointer.startswith("/")):
            _fail(reference, "unresolved offline schema reference")
        node = self._refs[base]
        if sep:
            for key in pointer[1:].split("/"):
                key = key.replace("~1", "/").replace("~0", "~")
                if type(node) is not dict or key not in node:
                    _fail(reference, "unresolved schema pointer")
                node = node[key]
        return node, base

    def _check(self, value, schema, uri, path, depth=0):
        if depth > 64:
            _fail(path, "schema nesting limit")
        if type(schema) is not dict or set(schema) - _KEYWORDS:
            _fail("schema", "unsupported pinned schema vocabulary")
        def check(v, s, p, u=uri):
            self._check(v, s, u, p, depth + 1)
        if "$ref" in schema:
            target, base = self._ref(schema["$ref"], uri)
            check(value, target, path, base)
        if "type" in schema:
            types = schema["type"]
            if type(types) is str:
                types = [types]
            if not any(_type(value, kind) for kind in types):
                _fail(path, "wrong JSON type")
        if "const" in schema and not _equal(value, schema["const"]):
            _fail(path, "wrong constant")
        if "enum" in schema and not any(_equal(value, item) for item in schema["enum"]):
            _fail(path, "invalid enum value")
        if type(value) is str:
            if len(value) < schema.get("minLength", 0):
                _fail(path, "empty string")
            if "pattern" in schema and re.search(schema["pattern"], value) is None:
                _fail(path, "invalid string pattern")
        if type(value) in (int, float) and "minimum" in schema and value < schema["minimum"]:
            _fail(path, "number below minimum")
        if type(value) is list:
            if len(value) < schema.get("minItems", 0):
                _fail(path, "too few items")
            if schema.get("uniqueItems", False):
                keys = [_key(item) for item in value]
                if len(set(keys)) != len(keys):
                    _fail(path, "duplicate array item")
            if "items" in schema:
                for i, item in enumerate(value):
                    check(item, schema["items"], path + "/" + str(i))
        if type(value) is dict:
            if len(value) < schema.get("minProperties", 0):
                _fail(path, "too few properties")
            if set(schema.get("required", ())) - value.keys():
                _fail(path, "missing required property")
            properties = schema.get("properties", {})
            for key, item in value.items():
                child = path + "/" + key
                if "propertyNames" in schema:
                    check(key, schema["propertyNames"], child)
                if key in properties:
                    check(item, properties[key], child)
                elif schema.get("additionalProperties") is False:
                    _fail(child, "unexpected property")
                elif type(schema.get("additionalProperties")) is dict:
                    check(item, schema["additionalProperties"], child)
        for item in schema.get("allOf", ()):
            check(value, item, path)
        if "if" in schema:
            # The pinned if clauses contain only a type const predicate.
            predicate = schema["if"]
            if set(predicate) != {"properties"} or set(predicate["properties"]) != {"type"} or set(predicate["properties"]["type"]) != {"const"}:
                _fail("schema", "unsupported conditional predicate")
            if type(value) is dict and ("type" not in value or _equal(value["type"], predicate["properties"]["type"]["const"])):
                check(value, schema["then"], path)

    def parse(self, raw):
        """Strict metadata decode and structural validation; no code loading."""
        manifest = _decode(raw)
        if type(manifest) is not dict or type(manifest.get("protocol")) is not str or manifest["protocol"] not in self._schemas:
            _fail("module.json", "unknown manifest protocol")
        schema = self._schemas[manifest["protocol"]]
        self._check(manifest, schema, schema["$id"], "module.json")
        self._unique_ids(manifest["external_communication"], "external_communication")
        for surface in manifest["external_communication"]:
            labels = [surface[k] for k in ("id", "transport", "protocol", "purpose", "managed_by")]
            labels += surface["data_out"] + surface["data_in"]
            if surface["method"] is not None:
                labels.append(surface["method"])
            if any(not label.strip() or "\x00" in label for label in labels):
                _fail("external_communication", "blank communication detail")
        self._unique_ids(manifest["lifecycle"]["runtime_resources"], "runtime_resources")
        dependencies = manifest["requires"] + manifest["optional_requires"]
        keys = [(d["kind"], d["ref"]) for d in dependencies]
        if len(set(keys)) != len(keys):
            _fail("requires", "ambiguous dependency identity")
        return manifest

    @staticmethod
    def _unique_ids(entries, path):
        ids = [entry["id"] for entry in entries]
        if len(set(ids)) != len(ids):
            _fail(path, "duplicate local identity")

    def preflight(self, owners, categories, manifests, declared_edges, *,
                  manifest_paths, selected_sources, files, adapter_registry=None):
        """Validate metadata for exactly the selected module owners.

        declared_edges is the existing validated source report, not a
        manifest-authored graph. Explicit optional/binding/evidence resolution
        and actual registration/lifecycle remain separate gates.
        """
        module_classes = {"core", "system", "aigm_user", "user"}
        selected = {owner for owner in owners if categories[owner] in module_classes}
        if set(manifests) != selected:
            _fail("selection", "manifest coverage does not match selected module owners")
        parsed = {}
        for owner in sorted(selected):
            m = self.parse(manifests[owner])
            if m["module_id"] != owner or m["dependency_class"] != categories[owner]:
                _fail(owner, "manifest identity or class differs from selected owner")
            parsed[owner] = m
        header_refs = {owner: set() for owner in selected}
        for _, owner, kind, ref in declared_edges:
            if owner in selected:
                manifest_kind = "library" if kind == "libs" else (
                    "core_api" if categories[ref] == "hardcore" else "module")
                header_refs[owner].add((manifest_kind, ref))
        commands = set()
        adapter_names = set()
        adapters = {}
        surfaces = []
        for owner, m in parsed.items():
            if m["type"] == "adapter":
                descriptor = _adapter_contract(owner, m, adapter_registry)
                name = descriptor["registry_name"]
                if name in adapter_names:
                    _fail(owner, "duplicate selected adapter registry name")
                adapter_names.add(name)
                adapters[owner] = descriptor
            entry_key = {"command": "commands", "backend": "operations"}.get(m["type"])
            if entry_key is not None and set(m["provides"]) != set(m["entrypoints"][entry_key]):
                _fail(owner, "provides projection differs from declared entrypoint identities")
            dependencies = m["requires"] + m["optional_requires"]
            projected = {(d["kind"], d["ref"]) for d in dependencies if d["origin"] == "source_header"}
            if projected != header_refs[owner]:
                _fail(owner, "source-header dependency projection differs from selected sources")
            for name, binding in m["entrypoints"].get("commands", {}).items():
                if name in commands:
                    _fail(name, "duplicate selected CS command declaration")
                commands.add(name)
                backend = binding.get("backend_operation")
                if backend is not None:
                    peer, operation = backend["module_id"], backend["operation_id"]
                    target = parsed.get(peer)
                    if (target is None or target["type"] != "backend"
                            or operation not in target["entrypoints"]["operations"]
                            or ("module", peer) not in header_refs[owner]
                            or not any(d["kind"] == "module" and d["ref"] == peer
                                       for d in m["requires"])):
                        _fail(name, "unresolved or undeclared Backend operation dependency")
            for surface in sorted(m["external_communication"], key=lambda s: s["id"]):
                surfaces.append({"module_id": owner, "surface": surface})
        static_bindings = {owner: _manifest_bindings(owner, m, manifest_paths[owner], selected_sources, files, adapters.get(owner))
                           for owner, m in parsed.items()}
        return {"status": "partial_preflight", "static_bindings": static_bindings, "schema_blob": CONTRACT_BLOB, "adapter_delta_blob": ADAPTER_DELTA_BLOB, "alias_contract_blob": ALIAS_CONTRACT_BLOB,
                "module_ids": sorted(selected), "external_communication": surfaces,
                "communication_implementation_evidence": "unverified",
                "admission": "not_performed",
                "remaining_gates": ["runtime_abi_and_typed_interface_correspondence", "optional_and_noncode_dependencies",
                                    "target_and_policy_correspondence", "communication_binding_and_evidence",
                                    "registry_and_lifecycle"]}
