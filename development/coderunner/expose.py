"""Explicit CodeRunner development composition on AIGMos BOOT / Expose.

Fresh isolated installation, one local operator, authenticated HTTPS, no
arbitrary CS ingress, model-selected permissions, source writes or shell.
The operator supplies repository evidence; FS-MCP tool loop is a later slice.
"""
import argparse
import json
import ipaddress
import secrets
import time
from pathlib import Path
from system.cm.q.composition import SelectedQ
from system.cm.q.roles import Roles
from system.cm.q.profiles import Profiles
from system.library.foundation_cp import build
from system.library.adapters.sqlite import create_adapter as sqlite
from system.library.adapters.lib import create_adapter as lib
from system.library.adapters.ollama import Ollama
from system.library.expose.rest import AuthenticatedRest
from system.library.expose.rest_http_cp import AuthenticatedRESTBinding
from system.library.expose.webengine import public_assets
from system.library.security.composition import SecurityComposition
from system.lib.private_store import PrivateStore
from system.lib.contracts.errors import Error

HERE = Path(__file__).resolve().parent
TASK = "#REST:task"
EVIDENCE = "#REST:evidence"
SUBMIT = "#REST:run"
OUTPUT = "#CODERUNNER:ARCHITECTURE"
STATUS = "#CODERUNNER:STATUS"
ROUTINE = "&R.system:coderunner.architecture"
DRAFT = "&R:coder.draft"
ROLE = "#ROLES:system:coderunner_architect.role"
EVENT = "coderunner:architecture"
RUNNER = "coderunner:architecture"
SELECTIONS = {
  "architecture": [
    "ARCHITECTURE",
    "architect"
  ],
  "review": [
    "REVIEW",
    "review"
  ],
  "plan": [
    "PLAN",
    "plan"
  ],
  "implementation": [
    "IMPLEMENTATION_DRAFT",
    "implementation"
  ],
  "routine": [
    "ROUTINE_DRAFT",
    "routine"
  ],
  "role": [
    "ROLE_DRAFT",
    "role"
  ],
  "tool": [
    "TOOL_DRAFT",
    "tool"
  ]
}


def selected(name):
    output, alias = SELECTIONS[name]
    return ("#CODERUNNER:" + output, alias, "&R.system:coderunner." + name,
            "#ROLES:system:coderunner_" + alias + ".role")


REST = {name: "get " + address for name, address in {
    "status": STATUS, "architecture": OUTPUT, "task": TASK, "evidence": EVIDENCE,
    "run": SUBMIT}.items()}


def model_id(profile):
    return "model:" + ":".join(profile[k] for k in ("provider", "model", "digest"))


def resource(kind, value):
    if kind == "model": return model_id(value)
    if kind in ("role", "target"): return value
    raise ValueError("Undeclared Q resource")


def initialize(root, profile, selection="architecture", console_config=None):
    output, alias, routine_ref, role_ref = selected(selection)
    # Explicit fresh development installation only. Refuse all overwrites.
    root.mkdir(mode=0o700, parents=True, exist_ok=False)
    (root / "config").mkdir()
    (root / "MCP/filesystem").mkdir(parents=True)
    (root / "system/library/routines").mkdir(parents=True)
    (root / "library/routines").mkdir(parents=True)
    (root / "roles").mkdir()
    fixture=json.loads((HERE / "vertical.json").read_text(encoding="utf-8"))
    (root / "MCP/filesystem/FS.json").write_text(json.dumps(fixture["mcp"]), encoding="utf-8")
    system_library = HERE.parents[1] / "system/library"
    for name in SELECTIONS:
        _, _, _, ref = selected(name)
        filename = ref.rsplit(":", 1)[1]
        (root / "roles" / filename).write_bytes((system_library / "roles" / filename).read_bytes())
    (root/"system/library/routines/coderunner.json").write_bytes((system_library/"routines/coderunner.json").read_bytes())
    bindings={"$MEM":{"adapter":"mem","config":{}},
              "#REST":{"adapter":"sqlite","config":{"path":str(root/"requests.sqlite")}},
              "#CODERUNNER":{"adapter":"sqlite","config":{"path":str(root/"state.sqlite")}},
              "&R.system":{"adapter":"lib","config":{"directory":str(root/"system/library/routines"),"mode":"R"}},
              "&R":{"adapter":"lib","config":{"directory":str(root/"library/routines"),"mode":"RW"}},
              "#MCP":{"adapter":"lib","config":{"directory":str(root/"MCP"),"mode":"R"}}}
    config={"state":{"backend":"mem","structured":True,"bindings":bindings},
            "event":{"capacity":4},"runner":{"capacity":4},"ac":{"enabled":True},
            "exp":{"source":"coderunner","path":"rest"}}
    (root/"config/config.json").write_text(json.dumps(config),encoding="utf-8")
    (root/"config/q.json").write_text(json.dumps({"default":profile,alias:profile}),encoding="utf-8")
    if console_config is not None:
        config["instance_name"] = "AIGMos Coder (development)"
        config["ip"] = console_config["bind"]
        (root/"config/config.json").write_text(json.dumps(config), encoding="utf-8")
        expose = {"instances": {">webengine": {"type": "webengine",
                  "port": console_config["port"], "host": console_config["host"],
                  "cert": console_config["cert"], "key": console_config["key"]}},
                  "boot_order": []}
        (root/"config/exposes.json").write_text(json.dumps(expose, indent=2), encoding="utf-8")
        (root/"config/coder.json").write_text(json.dumps({
            "selection": selection, "ollama_port": console_config["ollama_port"]
        }, indent=2), encoding="utf-8")
    policy = declared_policy(profile, selection, console_config is not None)
    private=sqlite(str(root/"security.sqlite"))
    try:
        PrivateStore(private,"iam","coderunner").provision({"users":{"operator":{"groups":[]}},"groups":{}})
        PrivateStore(private,"ac","coderunner").provision(policy)
    finally:
        private.close()
    return policy


def declared_policy(profile, selection, console=False):
    """Fixture declaration/initial grants; actual grants load from private AC."""
    output, alias, routine_ref, role_ref = selected(selection)
    actions={TASK:("read","write"),EVIDENCE:("read","write"),SUBMIT:("read","write"),
             output:("read","write"),STATUS:("read","write"),routine_ref:("read","write"),
             DRAFT:("read","write"),
             "#MCP:filesystem:FS":("read",),role_ref:("read",),model_id(profile):("infer",),
             "@"+EVENT:("write",),"%"+RUNNER:("write",)}
    actions.update({"?REST:"+name:("read",) for name in REST})
    commands = ["get", "set", "delete", "state.eq", "run.start", "run.validate", "qc."+alias]
    if console:
        actions[">webengine"] = ("read", "start", "stop")
        commands.extend(("ls", "expose.status", "expose.start", "expose.stop"))
    policy={"commands":{name:{"execute":{"user":["operator"]}} for name in
             commands},
            "resources":{ref:{action:{"user":["operator"]} for action in allowed}
                         for ref,allowed in actions.items()}}
    return policy


def compose(root, profile, provider, policy, token, endpoint, selection="architecture",
            console_docs=None):
    output, alias, routine_ref, role_ref = selected(selection)
    rest = dict(REST, architecture="get " + output)
    roles=Roles.from_roots(root/"roles",None)
    q=SelectedQ({profile["provider"]:provider},{profile["provider"]:"local"},roles,
                {alias:{"role":role_ref,"role_digest":roles.pin(role_ref),"definition":EVIDENCE}},
                resource,lambda plan,value:type(value) is str and bool(value.strip()))
    def canonical(mount,key):
        if mount in ("#REST","#CODERUNNER","#MCP","&R.system","&R") and key:
            return mount+":"+key
        raise ValueError("Undeclared resource")
    def actions(target,action):
        return action in policy["resources"].get(target,{})
    def structure(instance,user,action,target,context):
        return "allow" if (action=="execute" and target in policy["commands"] or actions(target,action)) else "deny"
    security=SecurityComposition("coderunner",lambda:sqlite(str(root/"security.sqlite")),
        canonical,lambda target:(target,),structure,actions,
        verify_local=lambda credential:"operator" if secrets.compare_digest(credential,token) else None)
    def declare(mount,key):
        try: target=canonical(mount,key)
        except ValueError: return None
        row=policy["resources"].get(target)
        if row: return target,("storage",),tuple(a for a in row if a in ("read","write"))
        return None
    def restore(state,components):
        for address,value in ((TASK,"Inspect the supplied repository evidence and describe its architecture."),
                              (EVIDENCE,""),(SUBMIT,False),(STATUS,"ready"),(output,"")):
            if not state.get_entry(address)[0]: state.set(address,value)
        found,routine=state.get_entry(routine_ref)
        if not found: raise ValueError("System routine missing")
        return {"coderunner:submit":("state.eq "+SUBMIT+" true",EVENT)}, {EVENT:RUNNER}, {RUNNER:routine}
    def ter_setup(boundary,config,components):
        controls={("event",EVENT):"@"+EVENT,("runner",RUNNER):"%"+RUNNER}
        return boundary.ter_context(lambda name:token if name=="coderunner:submit" else None,
                                    lambda kind,name:controls[(kind,name)])
    def expose_setup(config,components,errors,ingress,restricted,authenticated):
        mapping=AuthenticatedRest("#",restricted,errors,authenticated,ingress,
                                  lambda address:False,max_body_bytes=262144)
        assets={url:(mime,(HERE/"web"/name).read_bytes()) for url,mime,name in
                (("/","text/html; charset=utf-8","index.html"),
                 ("/app.js","text/javascript; charset=utf-8","app.js"),
                 ("/style.css","text/css; charset=utf-8","style.css"))}
        if selection != "architecture":
            mime, page = assets["/"]
            page = page.decode("utf-8").replace("Architecture task", selection.title()+" task").replace("Run architecture routine", "Run "+selection+" routine").replace(OUTPUT, output).replace("Inspect the supplied repository evidence and describe its architecture.", "Complete the selected task using supplied evidence.")
            assets["/"] = (mime, page.encode("utf-8"))
        if console_docs is not None:
            assets = public_assets(HERE.parents[1], assets)
        host = endpoint["host"] + ("" if endpoint["port"] == 443 else ":"+str(endpoint["port"]))
        binding=AuthenticatedRESTBinding(mapping,endpoint["port"],endpoint["cert"],endpoint["key"],
            [host],bind_ip=endpoint["bind"],public_assets=assets)
        return {(">webengine" if console_docs is not None else ">coderunner"):binding}
    mounts=("$MEM","#REST","#CODERUNNER","&R.system","&R","#MCP")
    owners = None
    if console_docs is not None:
        owners = {name: (lambda value, expected=doc: value == expected)
                  for name, doc in console_docs.items()}
    return build(str(root),mounts,mounts,"$MEM",security=security,declare_state=declare,
        restore=restore,ter_context_setup=ter_setup,authenticated_expose_setup=expose_setup,
        adapter_extensions={"lib":(lib,("storage","navigation"))},
        expression_sources={"coderunner":lambda path:lambda key:rest.get(key[5:]) if key.startswith("REST:") else None},
        expression_resource=lambda address:address,
        check_dependencies=lambda cfg,components: cfg["state"]["backend"]=="mem" and
            set(components)==({"q"} if console_docs is None else {"q", "exposes", "coder"}) and
            (console_docs is None or cfg.get("ip")==endpoint["bind"]),
        authenticated_expose_control=(None if console_docs is None else
                                      lambda name: ">webengine" if name == ">webengine" else None),
        expose_clock=lambda: time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()),
        **q.boot_options(owners))


def prepare_console(root, args):
    """Normal console development profile; explicit fresh initialization."""
    if args.initialize:
        if root.exists():
            raise ValueError("Coder initialization requires a new root")
        if not all((args.model, args.digest, args.cert, args.key)):
            raise ValueError("Coder initialization requires model pin and TLS certificate/key")
        profile = Profiles({"default": {"provider": "ollama", "model": args.model,
            "digest": args.digest, "num_ctx": args.num_ctx, "max_tokens": args.max_tokens,
            "timeout_seconds": args.timeout, "stream": False, "think": False,
            "view_thinking": False}}, {"ollama": "local"}).resolve("default")
        provider = Ollama(port=args.ollama_port, mode="generate")
        if not provider.check_pin(profile):
            raise ValueError("Selected installed model pin unavailable")
        bind = args.bind
        host = args.host or bind
        if (ipaddress.ip_address(bind).version != 4 or host == "0.0.0.0"
                or not host or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-" for c in host)):
            raise ValueError("Select IPv4 bind and an exact browser host")
        cert, key = str(Path(args.cert).resolve()), str(Path(args.key).resolve())
        if not Path(cert).is_file() or not Path(key).is_file():
            raise ValueError("TLS identity unavailable")
        if not 1 <= args.port <= 65535:
            raise ValueError("Invalid WebEngine port")
        initialize(root, profile, args.routine, {"bind": bind, "host": host,
            "cert": cert, "key": key, "port": args.port, "ollama_port": args.ollama_port})

    def read(name):
        return json.loads((root / "config" / (name+".json")).read_text(encoding="utf-8"))

    cfg, expose, coder, qcfg = (read(name) for name in ("config", "exposes", "coder", "q"))
    if type(cfg) is not dict or type(qcfg) is not dict:
        raise ValueError("Invalid selected instance configuration")
    if (type(coder) is not dict or set(coder) != {"selection", "ollama_port"}
            or coder["selection"] not in SELECTIONS or type(coder["ollama_port"]) is not int
            or not 1 <= coder["ollama_port"] <= 65535):
        raise ValueError("Invalid selected Coder profile")
    if (type(expose) is not dict or set(expose) != {"instances", "boot_order"}
            or type(expose["instances"]) is not dict or set(expose["instances"]) != {">webengine"}
            or expose["boot_order"] not in ([], [">webengine"])):
        raise ValueError("Invalid selected WebEngine catalog")
    row = expose["instances"][">webengine"]
    if (type(row) is not dict or set(row) != {"type", "port", "host", "cert", "key"}
            or row["type"] != "webengine" or type(row["port"]) is not int
            or not 1 <= row["port"] <= 65535
            or any(type(row[k]) is not str or not row[k] for k in ("host", "cert", "key"))
            or cfg.get("ac") != {"enabled": True} or row["host"] == "0.0.0.0"):
        raise ValueError("Invalid selected WebEngine endpoint")
    bind = cfg.get("ip")
    if type(bind) is not str or ipaddress.ip_address(bind).version != 4:
        raise ValueError("Invalid installation network address")
    selection = coder["selection"]
    _, alias, _, _ = selected(selection)
    profile = Profiles(qcfg, {"ollama": "local"}).resolve(alias)
    provider = Ollama(port=coder["ollama_port"], mode="generate")
    if not provider.check_pin(profile):
        raise ValueError("Selected installed model pin unavailable")
    token = secrets.token_urlsafe(32)
    endpoint = dict(row, bind=bind)
    boot = compose(root, profile, provider, declared_policy(profile, selection, True),
                   token, endpoint, selection, {"exposes": expose, "coder": coder})
    url = "https://" + row["host"] + ("" if row["port"] == 443 else ":" + str(row["port"]))
    return boot, token, url


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,required=True,help="New isolated development installation directory")
    parser.add_argument("--routine",choices=tuple(SELECTIONS),default="architecture")
    parser.add_argument("--model",required=True)
    parser.add_argument("--digest",required=True)
    parser.add_argument("--cert",required=True)
    parser.add_argument("--key",required=True)
    parser.add_argument("--bind",default="127.0.0.1")
    parser.add_argument("--host",default="127.0.0.1",help="Exact browser host, without port")
    parser.add_argument("--port",type=int,default=8885)
    parser.add_argument("--ollama-port",type=int,default=11434)
    parser.add_argument("--num-ctx",type=int,default=24576)
    parser.add_argument("--max-tokens",type=int,default=4096)
    parser.add_argument("--timeout",type=int,default=900)
    args=parser.parse_args()
    profile={"provider":"ollama","model":args.model,"digest":args.digest,"num_ctx":args.num_ctx,
             "max_tokens":args.max_tokens,"timeout_seconds":args.timeout,"stream":False,
             "think":False,"view_thinking":False}
    profile=Profiles({"default":profile},{"ollama":"local"}).resolve("default")
    provider=Ollama(port=args.ollama_port,mode="generate")
    if not provider.check_pin(profile): parser.error("Selected installed model pin unavailable")
    for path in (args.cert,args.key):
        if not Path(path).is_file(): parser.error("TLS certificate and key are required")
    root=args.root.resolve()
    if root.exists(): parser.error("Choose a new --root; existing installations are not changed")
    policy=initialize(root,profile,args.routine)
    token=secrets.token_urlsafe(32)
    boot=compose(root,profile,provider,policy,token,{"bind":args.bind,"host":args.host,
        "port":args.port,"cert":args.cert,"key":args.key},args.routine)
    try:
        boot.start()
        boot.execute("run.start "+RUNNER,token).require_success()
        print("CodeRunner Expose: https://"+args.host+":"+str(args.port),flush=True)
        print("Selected routine: "+args.routine,flush=True)
        print("Operator bearer token: "+token,flush=True)
        print("Source evidence is supplied manually; FS-MCP model tools not yet selected.",flush=True)
        while True:
            result=boot.step()
            if isinstance(result,Error):
                boot.execute("set "+STATUS+' "error"',token).require_success()
            time.sleep(.005)
    except KeyboardInterrupt:
        pass
    finally:
        boot.close()


if __name__=="__main__":
    main()
