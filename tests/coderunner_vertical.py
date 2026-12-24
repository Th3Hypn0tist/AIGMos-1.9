"""CodeRunner protected vertical fixture using the existing AIGMos runtime.

No standalone runtime, real repository access, generated production policy,
implicit model selection or automatic retry.
"""
import argparse
import json
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from system.cm.q.composition import SelectedQ
from system.cm.q.roles import Roles
from system.cm.q.profiles import Profiles
from system.library.foundation_cp import build
from system.library.adapters.file import create_adapter as file_adapter
from system.library.adapters.sqlite import create_adapter as sqlite
from system.library.adapters.ollama import Ollama
from system.library.security.composition import SecurityComposition
from system.lib.private_store import PrivateStore

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "development/coderunner/vertical.json"
DIGEST = "a" * 64
PROFILE = {"provider": "local", "model": "fixture", "digest": DIGEST,
           "num_ctx": 24576, "max_tokens": 1024, "timeout_seconds": 10,
           "stream": False, "think": False, "view_thinking": False}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


class ScriptedProvider:
    def __init__(self, value):
        self.value = value
        self.trace = []

    def check_pin(self, profile):
        return profile["digest"] == DIGEST

    def invoke(self, request, deadline):
        self.trace.append(request)
        return {"request_id": request["request_id"], "model": "fixture",
                "digest": DIGEST, "json": json.dumps(self.value)}


def model_resource(profile):
    return "model:" + ":".join(profile[k] for k in ("provider", "model", "digest"))


def resource(kind, value):
    if kind == "model":
        return model_resource(value)
    if kind in ("role", "target"):
        return value
    raise ValueError("Undeclared resource")


def provision(root, fixture, profile):
    ids = fixture["symbols"]
    (root / "config").mkdir()
    file_mount = fixture["mounts"]["#MCP:filesystem"]
    directory = root / file_mount["directory"]
    directory.mkdir(parents=True)
    (directory / file_mount["documents"]["FS"]).write_text(json.dumps(fixture["mcp"]), encoding="utf-8")
    role_path = root / "roles"
    role_path.mkdir()
    (role_path / "coderunner_architect.role").write_text(json.dumps(fixture["role"]["definition"]), encoding="utf-8")
    config = {"state": {"backend": "mem", "structured": True, "bindings": {
        "$MEM": {"adapter": "mem", "config": {}},
        "#CODERUNNER": {"adapter": fixture["mounts"]["#CODERUNNER"]["adapter"], "config": {"path": str(root / "state.sqlite")}},
        "#MCP:filesystem": {"adapter": file_mount["adapter"], "config": {
            "root": str(directory.parent), "directory": directory.name, "documents": file_mount["documents"]}}}},
        "event": {"capacity": 4}, "runner": {"capacity": 4}, "ac": {"enabled": True}}
    (root / "config/config.json").write_text(json.dumps(config), encoding="utf-8")
    (root / "config/q.json").write_text(json.dumps({"default":profile, fixture["qc"]["alias"]: profile}), encoding="utf-8")
    actions = {ids["task"]: ("read",), ids["definition"]: ("read",),
               ids["architecture"]: ("read", "write"), ids["status"]: ("read", "write"),
               ids["filesystem"]: ("read",), fixture["role"]["symbol"]: ("read",),
               model_resource(profile): ("infer",),
               "@" + fixture["event"]: ("write",), "%" + fixture["runner"]: ("write",)}
    policy = {"commands": {name: {"execute": {"user": ["operator"]}} for name in
                           ("get", "set", "run.start", "event.emit", "qc." + fixture["qc"]["alias"])},
              "resources": {name: {action: {"user": ["operator"]} for action in allowed}
                            for name, allowed in actions.items()}}
    private = sqlite(str(root / "security.sqlite"))
    try:
        PrivateStore(private, "iam", "coderunner").provision(
            {"users": {"operator": {"groups": []}, "other": {"groups": []}}, "groups": {}})
        PrivateStore(private, "ac", "coderunner").provision(policy)
    finally:
        private.close()
    return policy


def composition(root, fixture, profile, provider, policy):
    ids = fixture["symbols"]
    role = fixture["role"]["symbol"]
    roles = Roles.from_roots(root / "roles", None)
    alias = fixture["qc"]["alias"]
    q = SelectedQ({profile["provider"]: provider}, {profile["provider"]: "local"}, roles,
                  {alias: {"role": role, "role_digest": roles.pin(role),
                           "definition": fixture["qc"]["definition"]}},
                  resource, lambda plan, value: type(value) is str and bool(value.strip()))

    def canonical(mount, key):
        if mount in ("#CODERUNNER", "#MCP:filesystem") and key:
            return mount + ":" + key
        raise ValueError("Undeclared STATE resource")

    def actions(target, action):
        return action in policy["resources"].get(target, {})

    def structure(instance, user, action, target, context):
        return "allow" if (action == "execute" and target in policy["commands"]
                           or actions(target, action)) else "deny"

    credentials = {"session-operator": "operator", "session-other": "other"}
    security = SecurityComposition("coderunner", lambda: sqlite(str(root / "security.sqlite")),
                                   canonical, lambda target: (target,), structure, actions,
                                   verify_local=credentials.get)

    def declare(mount, key):
        try:
            target = canonical(mount, key)
        except ValueError:
            return None
        row = policy["resources"].get(target)
        if row is not None:
            return target, ("storage",), tuple(a for a in row if a in ("read", "write"))
        return None

    def restore(state, components):
        # Trusted fixture provisioning only; never overwrite existing STATE.
        for key, value in ((ids["task"], fixture["fixture"]["task"]),
                           (ids["definition"], fixture["fixture"]["definition"]),
                           (ids["status"], "ready")):
            if not state.get_entry(key)[0]:
                state.set(key, value)
        return {}, {fixture["event"]: fixture["runner"]}, {fixture["runner"]: fixture["routine"]}

    def ter_context(boundary, config, components):
        controls = {("event", fixture["event"]): "@" + fixture["event"],
                    ("runner", fixture["runner"]): "%" + fixture["runner"]}
        # No trigger actor selected. Only the authenticated event caller can admit a job.
        return boundary.ter_context(lambda name: None, lambda kind, name: controls[(kind, name)])

    return build(str(root), ("$MEM", "#CODERUNNER", "#MCP:filesystem"),
                 ("#CODERUNNER", "#MCP:filesystem"), "$MEM", security=security,
                 declare_state=declare, restore=restore, ter_context_setup=ter_context,
                 adapter_extensions={"file": (file_adapter, ("storage", "navigation"))},
                 check_dependencies=lambda cfg, components:
                     cfg["state"]["backend"] == "mem" and set(components) == {"q"},
                 **q.boot_options())


def run(profile, provider, fixture=None):
    fixture = json.loads(FIXTURE.read_text(encoding="utf-8")) if fixture is None else fixture
    alias = fixture["qc"]["alias"]
    profile = Profiles({"default":profile, alias: profile}, {profile["provider"]: "local"}).resolve(alias)
    require(provider.check_pin(profile) is True, "Selected model pin unavailable")
    ids = fixture["symbols"]
    operator = "session-operator"
    other = "session-other"
    with TemporaryDirectory(prefix="aigmos-coderunner-") as directory:
        root = Path(directory)
        policy = provision(root, fixture, profile)
        boot = composition(root, fixture, profile, provider, policy)
        try:
            boot.start()
            require(boot.execute("get " + ids["filesystem"], operator).require_success().value
                    == fixture["mcp"], "MCP symbol binding mismatch")
            require(boot.execute("get " + ids["filesystem"], other).is_failure(),
                    "MCP definition exposed across users")
            require(boot.execute("set " + ids["filesystem"] + " {}", operator).is_failure(),
                    "MCP definition writable without a grant")
            require(boot.execute("get " + ids["architecture"], operator).is_failure(),
                    "Unexpected preexisting output")
            require(boot.execute("run.start " + fixture["runner"], other).is_failure(),
                    "Unauthorized runner start")
            boot.execute("run.start " + fixture["runner"], operator).require_success()
            require(boot.execute("event.emit " + fixture["event"], other).is_failure(),
                    "Unauthorized event admission")
            boot.execute("event.emit " + fixture["event"], operator).require_success()
            deadline = time.monotonic() + profile["timeout_seconds"] + 15
            while boot.execute("get " + ids["status"], operator).require_success().value != "complete":
                if time.monotonic() >= deadline:
                    raise TimeoutError("Vertical completion deadline")
                boot.step()
                # A nonempty output must already exist before the following
                # routine command is permitted to publish completion.
                status = boot.execute("get " + ids["status"], operator).require_success().value
                if status == "complete":
                    require(not boot.execute("get " + ids["architecture"], operator).is_failure(),
                            "Runner advanced before QC publication")
                time.sleep(0.001)
            output = boot.execute("get " + ids["architecture"], operator).require_success().value
            require(type(output) is str and bool(output.strip()), "Empty or invalid architecture")
            require(boot.execute("get " + ids["architecture"], other).is_failure(),
                    "Output exposed across users")
            if isinstance(provider, ScriptedProvider):
                require(output == fixture["fixture"]["expected"], "Scripted publication mismatch")
                require(len(provider.trace) == 1, "Unexpected inference count")
                require(provider.trace[0]["input"] == {
                    "TEXT": fixture["fixture"]["task"], "DEFINITION": fixture["fixture"]["definition"]},
                    "Input binding mismatch")
        finally:
            boot.close()
        restarted = composition(root, fixture, profile, provider, policy)
        try:
            restarted.start()
            require(restarted.execute("get " + ids["architecture"], operator).require_success().value
                    == output, "Architecture not durable across restart")
            require(restarted.execute("get " + ids["status"], operator).require_success().value
                    == "complete", "Status not durable")
        finally:
            restarted.close()
        require((root / "MCP/filesystem/FS.json").read_text(encoding="utf-8")
                == json.dumps(fixture["mcp"]), "MCP configuration unexpectedly changed")
        return {"architecture": output, "mode": "fixture" if isinstance(provider, ScriptedProvider) else "live"}


def rejected_output(fixture):
    """Regression: a QC result violating its selected role cannot advance TER."""
    provider = ScriptedProvider(False)
    ids = fixture["symbols"]
    with TemporaryDirectory(prefix="aigmos-coderunner-denied-") as directory:
        root = Path(directory)
        policy = provision(root, fixture, PROFILE)
        boot = composition(root, fixture, PROFILE, provider, policy)
        try:
            boot.start()
            boot.execute("run.start " + fixture["runner"], "session-operator").require_success()
            boot.execute("event.emit " + fixture["event"], "session-operator").require_success()
            for _ in range(50):
                boot.step()
            require(len(provider.trace) == 1, "Failure fixture never reached the backend")
            require(boot.execute("get " + ids["architecture"], "session-operator").is_failure(),
                    "Invalid architecture published")
            require(boot.execute("get " + ids["status"], "session-operator").require_success().value
                    == "ready", "Routine advanced after failed QC")
        finally:
            boot.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model")
    parser.add_argument("--digest")
    parser.add_argument("--port", type=int, default=11434)
    parser.add_argument("--num-ctx", type=int, default=24576)
    parser.add_argument("--max-tokens", type=int, default=1024)
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args()
    fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
    if bool(args.model) != bool(args.digest):
        parser.error("--model and --digest must be provided together")
    if args.model:
        profile = dict(PROFILE, provider="ollama", model=args.model, digest=args.digest,
                       num_ctx=args.num_ctx, max_tokens=args.max_tokens, timeout_seconds=args.timeout)
        provider = Ollama(port=args.port, mode="generate")
    else:
        profile = PROFILE
        provider = ScriptedProvider(fixture["fixture"]["expected"])
    try:
        result = run(profile, provider, fixture)
        if not args.model:
            rejected_output(fixture)
    except Exception as error:
        from system.lib.contracts.errors import Error
        code = error.record["code"] if isinstance(error, Error) else type(error).__name__
        print("CODERUNNER VERTICAL | ERROR | " + code)
        if not args.model:
            raise
        return 1
    print("CODERUNNER VERTICAL | OK | " + result["mode"])
    print(result["architecture"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
