# deps: ["Q", "HC.CS", "AC"]
# libs: []
# target: CP
"""Native local model catalog, permission and selected CS regressions."""
from system.cm.q.catalog import ModelCatalog
from system.library.adapters.ollama import Ollama
from tests.system.test_qc_service import fixture


def row(name, digest="a", installed=True, resident=False):
    return {"model": name, "digest": digest*64,
            "installed": installed, "resident": resident, "size_bytes": 100,
            "runtime": {"model": name, "digest": digest*64,
                        "size_vram_bytes": 80, "context_length": 1024}
                       if resident else None}


def snapshot(rows, available=True):
    return {"models": rows, "runtime_available": available,
            "installed_count": 123, "reported_vram_bytes": 456}


def resource(kind, value):
    if kind == "inventory":
        return "inventory:" + value
    return "model:" + value["provider"] + ":" + value["model"] + ":" + value["digest"]


def test_permissions():
    calls = []
    def source():
        calls.append("visible")
        return snapshot([row("editor"), row("both", resident=True),
                         row("hidden"), row("both", "b", False, True)])
    def denied():
        calls.append("denied")
        raise AssertionError("Denied provider queried")
    catalog = ModelCatalog({"ollama": source, "other": denied})
    allowed = {("read", "inventory:ollama"),
               ("read", "model:ollama:editor:"+"a"*64),
               ("read", "model:ollama:both:"+"a"*64),
               ("infer", "model:ollama:both:"+"a"*64),
               ("infer", "model:ollama:hidden:"+"a"*64),
               ("read", "model:ollama:both:"+"b"*64)}
    result = catalog.project(resource, lambda a, r: (a, r) in allowed)
    assert calls == ["visible"]
    provider, = result["providers"]
    assert provider["provider"] == "ollama"
    first, old, editor = provider["models"]
    assert first["model"] == "both" and first["infer_allowed"] is True
    assert old["digest"] == "b"*64 and old["installed"] is False
    assert old["resident"] is True and old["infer_allowed"] is False
    assert editor["editor_visible"] is True and editor["infer_allowed"] is False
    assert "installed_count" not in provider and "reported_vram_bytes" not in provider
    assert "hidden" not in repr(result)
    try:
        catalog.validate_selection({"ollama": "local", "other": "remote"})
    except ValueError:
        pass
    else:
        raise AssertionError("Remote catalog accepted as local")


def test_unknown_and_malformed():
    def failed():
        raise ValueError("private backend detail")
    for source, expected in (
        (lambda: snapshot([row("a", resident=None)], False), True),
        (lambda: snapshot([row("a"), row("a", "b")]), False),
        (lambda: snapshot([row("a", resident=True, installed=False),
                           row("a", resident=True, installed=False)]), False),
        (lambda: snapshot([row("a", resident=False)], False), False),
        (failed, False)):
        result = ModelCatalog({"ollama": source}).project(resource, lambda *args: True)
        provider, = result["providers"]
        assert provider["inventory_available"] is expected
        assert provider["runtime_available"] is None if not expected else provider["runtime_available"] is False
        if expected:
            assert provider["models"][0]["resident"] is None
        else:
            assert provider["models"] == []
        assert "private backend detail" not in repr(result)


def test_native_inventory():
    calls = []
    def transport(route, payload, deadline):
        calls.append(route)
        if route == "/api/tags":
            return {"models": [{"name": "a", "digest": "a"*64, "size": 20,
                                "private": "do not expose"}]}
        assert route == "/api/ps"
        return {"models": [{"name": "a", "digest": "a"*64, "size_vram": 10}]}
    native = Ollama(transport)
    result = ModelCatalog({"ollama": native.inventory}).project(resource, lambda *args: True)
    provider, = result["providers"]
    model, = provider["models"]
    assert model["resident"] is True and model["runtime"]["size_vram_bytes"] == 10
    assert model["runtime"]["context_length"] is None
    assert "private" not in repr(result)
    assert calls == ["/api/tags", "/api/ps"]


def test_cs_catalog():
    calls = []
    def source():
        calls.append("inventory")
        return snapshot([row("fixture"), row("hidden")])
    boot, service, sessions, _, trace = fixture(catalog=ModelCatalog({"ollama": source}))
    try:
        assert boot.execute("q.models").is_failure()
        assert boot.execute("q.models extra", "token-a").is_failure()
        assert calls == []
        for token, expected in (("token-a", True), ("token-b", False)):
            result = boot.execute("q.models", token).require_success().value
            model, = result["providers"][0]["models"]
            assert model["model"] == "fixture" and model["infer_allowed"] is expected
            assert model["installed"] is True
        assert not trace and len(calls) == 2
        sessions.pop("token-a")
        assert boot.execute("q.models", "token-a").is_failure()
        assert len(calls) == 2
    finally:
        boot.close()
    boot, _, _, _, _ = fixture()
    try:
        assert boot.execute("q.models", "token-a").is_failure()
    finally:
        boot.close()


CATALOG_CASES = (("MODEL_CATALOG.permissions", test_permissions),
                 ("MODEL_CATALOG.unknown_malformed", test_unknown_and_malformed),
                 ("MODEL_CATALOG.native_inventory", test_native_inventory),
                 ("MODEL_CATALOG.cs_catalog", test_cs_catalog))
