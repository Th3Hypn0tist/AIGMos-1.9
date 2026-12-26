# deps: ["BOOT", "HC.CS", "Q", "MEM"]
# libs: ["ERROR"]
# target: CP
"""Native Q-owned configuration and pinned role selection regressions."""
import json
import tempfile
from pathlib import Path
from system.boot import Boot
from system.lib.contracts.errors import Error, ErrorSystem
from system.library.adapters.mem import create_adapter as mem
from system.library.commands.basic import register
from system.cm.q.profiles import Profiles, owner_validator, local_owner, chat_model_profile
from system.cm.q.roles import Roles


PROVIDERS = {"ollama": "local", "openai": "remote", "system1": "local"}
REF = "#ROLES:system:review.role"


def profile(provider="ollama", model="fixture:1", **changes):
    return dict({"provider": provider, "model": model, "digest": "a" * 64,
                 "timeout_seconds": 60, "max_tokens": 1024, "num_ctx": 8192,
                 "stream": False, "think": False, "view_thinking": False}, **changes)


def role(**changes):
    return dict({"kind": "role", "protocol": "fixture", "version": 1,
                 "role_id": "review", "system_prompt": "#PROMPTS:review",
                 "output_schema": {"type": "boolean"}}, **changes)


def rejects(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("Expected validation failure")


def test_profiles():
    config = {"default": profile(), "coarse": profile("system1", "fixture:s1"),
              "cloud": profile("openai", "remote-model", digest=None)}
    profiles = Profiles(config, PROVIDERS)
    assert profiles.aliases() == ("cloud", "coarse", "default")
    assert profiles.resolve("coarse")["provider"] == "system1"
    assert profiles.resolve("default")["model"] == "fixture:1"
    rejects(lambda: profiles.resolve("unknown"))
    rejects(lambda: profiles.resolve("cloud"))
    config["default"]["model"] = "changed"
    output = profiles.resolve("default")
    output["model"] = "changed again"
    assert profiles.resolve("default")["model"] == "fixture:1"
    config["cloud"]["remote_enabled"] = True
    assert Profiles(config, PROVIDERS).resolve("cloud")["digest"] is None
    assert Profiles({"default": profile(digest="sha256:" + "a" * 64)},
                    PROVIDERS).resolve("default")["digest"] == "a" * 64


def test_local_provider_owner():
    defaults = {"default": profile(), "second_chat": profile()}
    specs, rows = local_owner(defaults)
    assert specs == {"ollama":{"type":"ollama","port":11434}} and rows == defaults
    specs["other"] = {"type":"ollama","port":11435}
    config = {"version":2, "providers":specs, "profiles":defaults}
    selected, rows = local_owner(config)
    assert selected == specs and rows == defaults
    locality = {name:"local" for name in selected}
    base = Profiles(rows, locality).resolve("default")
    model = {"provider":"other","model":"fixture:2","digest":"b"*64,"num_ctx":4096,"max_tokens":512}
    assert chat_model_profile(base, model, locality)["provider"] == "other"
    assert chat_model_profile(base, model, locality)["digest"] == "b"*64
    assert Profiles(rows, locality).resolve("second_chat")["provider"] == "ollama"
    legacy = {key:value for key,value in model.items() if key != "provider"}
    assert chat_model_profile(base, legacy, locality)["provider"] == "ollama"
    rejects(lambda: chat_model_profile(base, dict(model, provider="unselected"), locality))
    rejects(lambda: local_owner(dict(config, providers={"ollama":{"type":"ollama","port":False}})))
    rejects(lambda: local_owner(dict(config, providers={"ollama":{"type":"ollama","port":11434,
                                                                 "host":"example.test"}})))


def test_invalid_profiles():
    for config in ({}, {"coarse": profile()}, {"default": {}},
                   {"default": profile("unknown")},
                   {"default": profile(digest=None)},
                   {"default": profile(max_tokens=True)},
                   {"default": profile(num_ctx=10)},
                   {"default": profile(stream="false")},
                   {"default": profile(remote_enabled=True)},
                   {"default": profile(api_key="not-allowed")},
                   {"default": profile("openai", digest=None)}):
        rejects(lambda: Profiles(config, PROVIDERS))
        assert owner_validator(PROVIDERS)(config) is False


def boot_fixture(root, selected, config):
    reads, seen = [], []
    base = {"state": {"backend": "mem", "bindings": {
                 "$MEM": {"adapter": "mem", "config": {}}}},
            "event": {"capacity": 4}, "runner": {"capacity": 4}}

    def reader(path):
        reads.append(path)
        if path.endswith("/config/q.json"):
            if config is None:
                raise OSError("No selected Q config")
            return json.dumps(config)
        if path.endswith("/config.json"):
            return json.dumps(base)
        raise AssertionError("Unexpected configuration read")

    def restore(state, components):
        seen.append(components)
        return {}, {}, {}

    boot = Boot("CP", root, ("$MEM",), (), "$MEM",
                {"mem": (mem, ("storage", "navigation"))},
                lambda registry, state, ter, expose: register(
                    registry, ErrorSystem(), state, ter, expose),
                restore, lambda *args: True,
                owners={"q": owner_validator(PROVIDERS)} if selected else {},
                reader=reader, script_reader=lambda root: None)
    return boot, reads, seen


def test_boot_selection():
    with tempfile.TemporaryDirectory() as root:
        for selected, config in ((False, None), (True, {"default": profile()})):
            boot, reads, seen = boot_fixture(root, selected, config)
            try:
                boot.start()
                assert boot.status() == "active"
                assert ("q" in seen[0]) is selected
                assert any(p.endswith("/config/q.json") for p in reads) is selected
                assert not boot.execute("set $value false").is_failure()
                assert boot.execute("get $value").value is False
            finally:
                boot.close()
        for config, code in ((None, "CONFIG_READ"), ({}, "CONFIG_INVALID")):
            boot, reads, seen = boot_fixture(root, True, config)
            try:
                boot.start()
            except Error as error:
                assert error.record["code"] == code and boot.status() == "failed"
                assert not seen
            else:
                raise AssertionError("Invalid selected Q config accepted")
            finally:
                boot.close()


def test_role_pins_and_prompt():
    original = role(tool_grants=["#T:analysis:read"])
    registry = Roles({REF: original})
    digest = registry.pin(REF)
    original["output_schema"]["type"] = "string"
    assert registry.resolve(REF, digest)["output_schema"]["type"] == "boolean"
    calls = []

    def resolve(symbol):
        calls.append(symbol)
        return {"#PROMPTS:review": "$instruction",
                "$instruction": "Review the supplied evidence."}.get(symbol)

    result = registry.structured(REF, digest, resolve)
    assert calls == ["#PROMPTS:review", "$instruction"]
    assert result["schema"] == {"type": "boolean"}
    assert result["system"].startswith("Review the supplied evidence.")
    assert '{"type":"boolean"}' in result["system"]
    assert "tool_grants" not in result
    rejects(lambda: registry.resolve(REF, "0" * 64))
    rejects(lambda: registry.resolve("#ROLES:missing.role", digest))
    rejects(lambda: registry.structured(REF, digest, lambda symbol: symbol))
    rejects(lambda: registry.structured(REF, digest, lambda symbol: None))
    rejects(lambda: Roles({REF: role(tool_grants=["#T:*"])}))
    rejects(lambda: Roles({REF: role(tool_grants=["#T"])}))
    rejects(lambda: Roles({REF: role(api_key="not-allowed")}))
    rejects(lambda: Roles({REF: role(), "#ROLES:system:REVIEW.role": role()}))


def test_role_sources():
    with tempfile.TemporaryDirectory() as tmp:
        system = Path(tmp) / "system"
        user = Path(tmp) / "user"
        system.mkdir()
        user.mkdir()
        (system / "review.role").write_text(json.dumps(role()), encoding="utf-8")
        (user / "mining").mkdir()
        path = user / "mining" / "classify.role"
        path.write_text(json.dumps(role(role_id="classify")), encoding="utf-8")
        registry = Roles.from_roots(system, user)
        ref = "#ROLES:mining:classify.role"
        digest = registry.pin(ref)
        assert registry.resolve(ref, digest)["role_id"] == "classify"
        assert registry.resolve(REF, registry.pin(REF))["role_id"] == "review"
        path.write_text(json.dumps(role(role_id="changed")), encoding="utf-8")
        assert registry.resolve(ref, digest)["role_id"] == "classify"
        changed = Roles.from_roots(system, user)
        rejects(lambda: changed.resolve(ref, digest))
        path.write_text('{"kind":"role","kind":"role"}', encoding="utf-8")
        rejects(lambda: Roles.from_roots(system, user))
        path.unlink()
        (user / "system.role").write_text(json.dumps(role()), encoding="utf-8")
        rejects(lambda: Roles.from_roots(system, user))
        (user / "system.role").unlink()
        path.symlink_to(system / "review.role")
        rejects(lambda: Roles.from_roots(system, user))


Q_PROFILE_CASES = (("Q_PROFILE.exact_selection", test_profiles),
                   ("Q_PROFILE.invalid_config", test_invalid_profiles),
                   ("Q_PROFILE.local_provider_owner", test_local_provider_owner),
                   ("Q_PROFILE.boot_selection", test_boot_selection),
                   ("Q_ROLE.pins_prompt", test_role_pins_and_prompt),
                   ("Q_ROLE.sources", test_role_sources))
