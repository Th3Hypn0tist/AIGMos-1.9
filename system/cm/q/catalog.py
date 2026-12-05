# deps: ["Q"]
# libs: []
# target: CP
"""Read-only local model catalog projection (Q-08), UNLOCKED.

Trusted inventory callbacks are independent of inference adapters. No
model discovery grants, profile mutation, loading, download or fallback.
The resource resolver must map the same provider/model/digest identity
as QC admission. Permission and installed/resident state are independent.
"""
from system.cm.q.queue import alias_name
from system.cm.q.profiles import _digest


def _count(value):
    return value if type(value) is int and value >= 0 else None


def _text(value):
    return value if type(value) is str and len(value) <= 512 else None


def _rows(snapshot):
    if (type(snapshot) is not dict or type(snapshot.get("models")) is not list
            or type(snapshot.get("runtime_available")) is not bool
            or len(snapshot["models"]) > 4096):
        raise ValueError("Invalid model inventory")
    available = snapshot["runtime_available"]
    result, seen, installed = [], set(), set()
    for row in snapshot["models"]:
        if type(row) is not dict:
            raise ValueError("Invalid model row")
        name, digest = row.get("model"), row.get("digest")
        if (type(name) is not str or not 1 <= len(name) <= 512
                or any(c.isspace() or c in "\x00*" for c in name)
                or not _digest(digest) or type(row.get("installed")) is not bool
                or (available and type(row.get("resident")) is not bool)
                or (not available and row.get("resident") is not None)):
            raise ValueError("Invalid model identity or state")
        digest = digest.removeprefix("sha256:")
        key = (name, digest)
        if key in seen or (row["installed"] and name in installed):
            raise ValueError("Ambiguous model identity")
        seen.add(key)
        if row["installed"]:
            installed.add(name)
        resident, runtime = row.get("resident"), row.get("runtime")
        if (not row["installed"] and resident is not True
                or (resident is True and type(runtime) is not dict)
                or (resident is not True and runtime is not None)):
            raise ValueError("Inconsistent model residency")
        if runtime is not None and (runtime.get("model") != name
                or runtime.get("digest") not in (digest, "sha256:" + digest)):
            raise ValueError("Runtime pin mismatch")
        result.append({"model": name, "digest": digest,
                       "installed": row["installed"], "resident": resident,
                       "size_bytes": _count(row.get("size_bytes")),
                       "parameter_size": _text(row.get("parameter_size")),
                       "quantization": _text(row.get("quantization")),
                       "family": _text(row.get("family")),
                       "runtime": None if runtime is None else {
                           "size_vram_bytes": _count(runtime.get("size_vram_bytes")),
                           "context_length": _count(runtime.get("context_length")),
                           "expires_at": _text(runtime.get("expires_at"))}})
    return available, sorted(result, key=lambda row: (row["model"], row["digest"]))


class ModelCatalog:
    def __init__(self, sources):
        if (type(sources) is not dict or not sources
                or any(not alias_name(k) or not callable(v) for k, v in sources.items())):
            raise ValueError("Invalid model inventory sources")
        self._sources = dict(sources)

    def validate_selection(self, locality):
        if any(locality.get(name) != "local" for name in self._sources):
            raise ValueError("Catalog requires selected local inventory bindings")

    def project(self, resource, authorize):
        def allowed(action, kind, value):
            try:
                ident = resource(kind, value)
                return (type(ident) is str and bool(ident)
                        and authorize(action, ident) is True)
            except Exception:
                return False

        providers = []
        for provider in sorted(self._sources):
            # A denied provider must not even perform its inventory query.
            if not allowed("read", "inventory", provider):
                continue
            try:
                available, rows = _rows(self._sources[provider]())
                status = True
            except Exception:
                available, rows, status = None, [], False
            if not allowed("read", "inventory", provider):
                continue
            visible = []
            for row in rows:
                identity = {"provider": provider, "model": row["model"],
                            "digest": row["digest"]}
                if not allowed("read", "model", dict(identity)):
                    continue
                infer = allowed("infer", "model", dict(identity))
                if not allowed("read", "model", dict(identity)):
                    continue
                visible.append(dict(row, editor_visible=True, infer_allowed=infer))
            if allowed("read", "inventory", provider):
                # No global counts/VRAM totals: they would expose hidden models.
                providers.append({"provider": provider, "inventory_available": status,
                                  "runtime_available": available, "models": visible})
        return {"providers": providers, "mode": "read_only"}
