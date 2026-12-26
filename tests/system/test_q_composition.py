# deps: ["Q", "BOOT", "HC.CS", "AC", "IAM", "DWH", "SQLITE", "MEM"]
# libs: ["STRUCTURED", "PRIVATE_STORE"]
# target: CP
"""Standalone selected Q on the actual protected CP foundation.

Temporary installation, local private IAM/AC store, explicit role pins,
real config files, scripted provider. No application integration.
"""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from system.cm.q.composition import SelectedQ
from system.cm.q.chat import Chat
from system.cm.q.roles import Roles
from system.library.foundation_cp import build
from system.library.adapters.sqlite import create_adapter as sqlite
from system.library.security.composition import SecurityComposition
from system.lib.private_store import PrivateStore
from system.lib.contracts.errors import Error

ROLE = "#ROLES:system:structured.role"
CHAT = "#ROLES:system:chat.role"
DIGEST = "a"*64
MODEL = "model:local:fixture:" + DIGEST
PROFILE = {"provider":"local", "model":"fixture", "digest":DIGEST,
           "timeout_seconds":10, "max_tokens":128, "num_ctx":1024,
           "stream":False, "think":False, "view_thinking":False}


def resource(kind, value):
    if kind == "model":
        assert set(value) == {"provider", "model", "digest"}
        return "model:" + value["provider"] + ":" + value["model"] + ":" + value["digest"]
    if kind in ("role", "target"):
        return value
    raise ValueError("Undeclared resource")


class Provider:
    def __init__(self):
        self.trace = []

    def check_pin(self, profile):
        return profile["digest"] == DIGEST

    def invoke(self, request, deadline):
        self.trace.append(request)
        return {"request_id":request["request_id"], "model":"fixture",
                "digest":DIGEST, "json":"false"}

    def chat(self, request, deadline):
        self.trace.append(request)
        return {"request_id":request["request_id"], "model":"fixture",
                "digest":DIGEST, "text":"answer"}


def roles_at(root):
    path = root / "roles"
    path.mkdir()
    row = {"kind":"role", "protocol":"fixture", "version":1,
           "role_id":"structured", "system_prompt":"Review evidence."}
    (path/"structured.role").write_text(json.dumps(dict(row, output_schema={"type":"boolean"})))
    (path/"chat.role").write_text(json.dumps(dict(row, role_id="chat")))
    return Roles.from_roots(path, None)


def select(root, provider):
    roles = roles_at(root)
    return SelectedQ({"local":provider}, {"local":"local"}, roles,
        {"default":{"role":ROLE,"role_digest":roles.pin(ROLE),
                    "definition":"$definition"}},
        resource, lambda plan,value: type(value) is bool,
        chats={"default":Chat("$Q",CHAT,roles.pin(CHAT))})


def installation(root, q, *, definition_read=True, config=None, missing=False,
                 model_resource=MODEL):
    root = Path(root)
    (root/"config").mkdir()
    (root/"config/config.json").write_text(json.dumps({
        "state":{"backend":"mem","bindings":{"$MEM":{"adapter":"mem","config":{}}}},
        "event":{"capacity":4},"runner":{"capacity":4},"ac":{"enabled":True}}))
    if not missing:
        (root/"config/q.json").write_text(json.dumps(
            {"default":PROFILE,"other":PROFILE} if config is None else config))
    policy = {
        "commands":{name:{"execute":{"user":["u"]}} for name in
                    ("get","set","qc","qc.default","qc.other","qc.status","qc.cancel","q","q.default","q.live")},
        "resources":{key:{action:{"user":["u"]} for action in actions} for key,actions in (
            ("$text",("read","write")),("$out",("read","write")),
            ("$Q:ch",("read","write")),("$definition",("write","read") if definition_read else ("write",)),
            (ROLE,("read",)),(CHAT,("read",)),(model_resource,("infer",)))}}
    path = str(root/"security.sqlite")
    private = sqlite(path)
    try:
        PrivateStore(private,"iam","local").provision({"users":{"u":{"groups":[]},"v":{"groups":[]}},
                                                        "groups":{}})
        PrivateStore(private,"ac","local").provision(policy)
    finally:
        private.close()
    sessions = {"session-u":"u","session-v":"v"}

    def actions(target, action):
        return action in policy["resources"].get(target, {})

    def structure(instance,user,action,target,context):
        return "allow" if (action=="execute" and target in policy["commands"]
                           or actions(target,action)) else "deny"

    security = SecurityComposition("local",lambda:sqlite(path),lambda mount,key:key,
                                   lambda target:(target,),structure,actions,
                                   verify_local=sessions.get)

    def restore(state, components):
        state.set("$text","initial")
        state.set("$definition",{"ids":["a"]})
        state.set("$out",True)
        state.set("$Q:ch",{})
        return {},{},{}

    def declare(mount,key):
        row = policy["resources"].get(key)
        if mount=="$MEM" and row:
            return key,("storage",),tuple(a for a in row if a in ("read","write"))
        return None

    return build(str(root),("$MEM",),(),"$MEM",security=security,
                 declare_state=declare,restore=restore,
                 check_dependencies=lambda cfg,components:
                     cfg["state"]["backend"]=="mem" and set(components)==({"q"} if q else set()),
                 **(q.boot_options() if q else {}))


def advance(boot):
    for _ in range(25):
        boot.step()


def test_boot():
    with TemporaryDirectory() as path:
        root=Path(path)
        provider=Provider()
        q=select(root,provider)
        boot=installation(root,q)
        try:
            boot.start()
            assert boot.execute("qc.other $out $text","session-u").is_failure()
            assert boot.execute("qc $out $text","session-v").is_failure()
            admitted=boot.execute("qc $out $text","session-u").require_success()
            boot.execute('set $text "changed"',"session-u").require_success()
            boot.execute('set $definition {"ids":["b"]}',"session-u").require_success()
            advance(boot)
            assert admitted.poll().require_success().value is False
            assert provider.trace[0]["input"]=={"TEXT":"changed","DEFINITION":{"ids":["b"]}}
            assert boot.execute("get $out","session-u").value is False
            job=boot.execute("q $Q $text","session-u").require_success()
            advance(boot)
            assert job.poll().require_success().value["message"]=="answer"
            assert boot.execute("get $Q:ch","session-u").value=={
                "1":{"prompt":"changed","response":"answer","done":1}}
            assert len(provider.trace)==2
            job=boot.execute("qc $out $text $definition $text","session-u").require_success()
            advance(boot)
            assert job.poll().require_success().value is False
            assert provider.trace[2]["input"] == {
                "TEXT":'changed\n\n{"ids":["b"]}\n\nchanged', "DEFINITION":{"ids":["b"]}}
        finally:
            boot.close()


def test_denied_definition():
    with TemporaryDirectory() as path:
        root=Path(path)
        provider=Provider()
        boot=installation(root,select(root,provider),definition_read=False)
        try:
            boot.start()
            job=boot.execute("qc $out $text","session-u").require_success()
            advance(boot)
            assert job.poll().is_failure()
            assert not provider.trace
            assert boot.execute("get $out","session-u").value is True
        finally:
            boot.close()


def test_config():
    for missing, config in ((True,None),(False,{"other":PROFILE}),
                            (False,{"default":dict(PROFILE,stream=True)})):
        with TemporaryDirectory() as path:
            root=Path(path)
            provider=Provider()
            boot=installation(root,select(root,provider),config=config,missing=missing)
            try:
                boot.start()
            except Error:
                assert boot.status()=="failed" and not provider.trace
            else:
                raise AssertionError("Invalid selected Q config booted")
            finally:
                boot.close()
    # Q-free foundation needs neither q.json nor a Q service selection.
    with TemporaryDirectory() as path:
        boot=installation(Path(path),None,missing=True)
        try:
            boot.start()
            assert boot.execute("get $text","session-u").value=="initial"
            assert boot.execute("qc $out $text","session-u").is_failure()
        finally:
            boot.close()


def test_selection():
    with TemporaryDirectory() as path:
        root=Path(path)
        q=select(root,Provider())
        validator=q.validator()
        assert validator({"default":PROFILE}) is True
        assert validator({"default":dict(PROFILE,stream=True)}) is False
        assert validator({"default":dict(PROFILE,digest="x")}) is False
        assert validator({"default":dict(PROFILE,provider="unknown")}) is False
        try:
            q.boot_options({"q":lambda cfg: True})
        except ValueError:
            pass
        else:
            raise AssertionError("Conflicting Q owner accepted")
        # No model call or implicit profile selection in preflight.
        assert not q.providers["local"].trace


COMPOSITION_CASES=(("Q_COMPOSITION.boot",test_boot),
                   ("Q_COMPOSITION.denied_definition",test_denied_definition),
                   ("Q_COMPOSITION.config",test_config),
                   ("Q_COMPOSITION.selection",test_selection))
