# deps: []
# libs: ["ERROR"]
# target: CP
"""Q-owned exact backend profiles; CLEAN-006, Q-02/04/08/09.

The selected provider inventory is trusted composition, not a discovery
or grant surface. config/q.json contains the alias map (q.default is its
default entry). No fallback, role-derived model selection or credentials.
Provider-specific endpoint/secret setup belongs to selected adapters.
"""
from system.cm.q.queue import alias_name


def _text(value):
    return (type(value) is str and 0 < len(value) <= 512
            and not any(c.isspace() or c in "\x00" for c in value))


def _digest(value):
    if type(value) is not str:
        return False
    if value.startswith("sha256:"):
        value = value[7:]
    return len(value) == 64 and all(c in "0123456789abcdef" for c in value)


_REQUIRED = {"provider", "model", "digest", "timeout_seconds", "max_tokens",
             "num_ctx", "stream", "think", "view_thinking"}


_SAMPLING = {"temperature": (0, 2), "top_p": (0, 1), "presence_penalty": (-2, 2)}


class Profiles:
    """Immutable-by-copy profile snapshot; restart/recompose on change."""

    def __init__(self, config, providers):
        if (type(providers) is not dict or not providers
                or any(not alias_name(k) or v not in ("local", "remote")
                       for k, v in providers.items())
                or type(config) is not dict or "default" not in config):
            raise ValueError("Invalid selected Q configuration")
        self._profiles = {}
        for alias, row in config.items():
            if (not alias_name(alias) or type(row) is not dict
                    or not _REQUIRED.issubset(row)
                    or not set(row).issubset(_REQUIRED | {"remote_enabled"} | set(_SAMPLING))
                    or not _text(row["provider"]) or row["provider"] not in providers
                    or not _text(row["model"])):
                raise ValueError("Invalid Q profile")
            locality = providers[row["provider"]]
            if ((locality == "local" and not _digest(row["digest"]))
                    or (locality == "remote" and row["digest"] is not None
                        and not _digest(row["digest"]))):
                raise ValueError("Invalid model digest")
            for key, maximum in (("timeout_seconds", 86400),
                                 ("max_tokens", 1048576), ("num_ctx", 16777216)):
                if type(row[key]) is not int or not 1 <= row[key] <= maximum:
                    raise ValueError("Invalid Q budget")
            if row["max_tokens"] > row["num_ctx"]:
                raise ValueError("Invalid Q context budget")
            for key in ("stream", "think", "view_thinking"):
                if type(row[key]) is not bool:
                    raise ValueError("Invalid Q flag")
            for key, (low, high) in _SAMPLING.items():
                if key in row and (type(row[key]) not in (int, float) or not low <= row[key] <= high):
                    raise ValueError("Invalid Q sampling parameter")
            remote = row.get("remote_enabled", False)
            if type(remote) is not bool or (remote and locality != "remote"):
                raise ValueError("Invalid remote selection")
            if alias == "default" and locality == "remote" and not remote:
                raise ValueError("Disabled default Q profile")
            clean = dict(row)
            if clean["digest"] is not None and clean["digest"].startswith("sha256:"):
                clean["digest"] = clean["digest"][7:]
            clean["remote_enabled"] = remote
            self._profiles[alias] = (locality, clean)

    def aliases(self):
        return tuple(sorted(self._profiles))

    def resolve(self, alias):
        if type(alias) is not str or alias not in self._profiles:
            raise ValueError("Unknown Q alias")
        locality, row = self._profiles[alias]
        if locality == "remote" and not row["remote_enabled"]:
            raise ValueError("Remote inference disabled")
        # A profile enables selection only; live AC is still required.
        return dict(row)


def chat_model_profile(base, selection, providers):
    """Overlay only a chat's model pin and budgets on its selected provider.

    This is not a provider registry or a mutable Q owner configuration.
    Legacy installations use the boot profile until selecting an override.
    """
    if selection is None:
        return dict(base)
    keys = {"model", "digest", "num_ctx", "max_tokens"}
    if (type(selection) is not dict or not keys.issubset(selection)
            or not set(selection).issubset(keys | {"provider", "stream", "think", "view_thinking"} | set(_SAMPLING))):
        raise ValueError("Invalid chat model selection")
    # Earlier local chat overrides were always pinned on the implicit Ollama
    # provider. Never reinterpret that digest under a different endpoint.
    chosen = dict(selection)
    chosen.setdefault("provider", "ollama")
    if providers.get(chosen["provider"]) != "local":
        raise ValueError("Unselected local provider")
    return Profiles({"default": dict(base, **chosen)}, providers).resolve("default")


def local_owner(config):
    """Unpack the explicit local Q owner format; legacy maps stay valid.

    The provider map describes adapters, not chat models. The profiles map
    retains existing queue/boot defaults and is what the legacy Q core sees.
    This format is selected only by the AC-free CP composition.
    """
    if type(config) is not dict:
        raise ValueError("Invalid local Q owner")
    if type(config.get("version")) is int:
        if config["version"] != 2 or set(config) != {"version", "providers", "profiles"}:
            raise ValueError("Invalid local Q owner version")
        providers = config["providers"]
        profiles = config["profiles"]
    else:
        providers = {"ollama": {"type": "ollama", "port": 11434}}
        profiles = config
    if (type(providers) is not dict or not 1 <= len(providers) <= 32
            or any(not alias_name(alias) or len(alias) > 64 or alias.startswith("-") or type(row) is not dict
                   or set(row) != {"type", "port"} or row["type"] != "ollama"
                   or type(row["port"]) is not int or not 1 <= row["port"] <= 65535
                   for alias, row in providers.items())):
        raise ValueError("Invalid local provider aliases")
    Profiles(profiles, {alias: "local" for alias in providers})
    return ({alias: dict(row) for alias, row in providers.items()},
            {alias: dict(row) for alias, row in profiles.items()})


def owner_validator(providers):
    """Register as owners['q'] only in selected Q-containing BOOT."""
    if type(providers) is not dict:
        raise ValueError("Invalid Q provider inventory")
    inventory = dict(providers)

    def validate(config):
        try:
            Profiles(config, inventory)
        except (ValueError, TypeError):
            return False
        return True

    return validate
