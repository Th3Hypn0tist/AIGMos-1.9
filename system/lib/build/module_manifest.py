# deps: []
# libs: []
# target: CP
"""Offline common-manifest preflight for the existing source builder.

CMM v0.1.0, MEC v0.1.0, BEM v0.1.0. No module execution or admission.
The pinned schema remains the only structural authority. This intentionally
supports only its keyword subset, not arbitrary JSON Schema documents.
"""
import hashlib
import json
import math
import re
from pathlib import Path


CONTRACT = "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json"
CONTRACT_BLOB = "a3334e54dcc732d244647a57d6573edabbeea5ee"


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
        self._check(manifest, self._schema, self._root_uri, "module.json")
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

    def preflight(self, owners, categories, manifests, declared_edges):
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
        surfaces = []
        for owner, m in parsed.items():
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
        return {"status": "partial_preflight", "schema_blob": CONTRACT_BLOB,
                "module_ids": sorted(selected), "external_communication": surfaces,
                "communication_implementation_evidence": "unverified",
                "admission": "not_performed",
                "remaining_gates": ["interface_and_artifact_resolution", "optional_and_noncode_dependencies",
                                    "target_and_policy_correspondence", "communication_binding_and_evidence",
                                    "registry_and_lifecycle"]}
