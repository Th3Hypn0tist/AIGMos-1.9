"""Explicit CodeRunner development composition on AIGMos BOOT / Expose.

Fresh isolated installation, one local operator, authenticated HTTPS, no
arbitrary CS ingress, model-selected permissions, source writes or shell.
The operator supplies repository evidence; FS-MCP tool loop is a later slice.
"""
import argparse
import json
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


def initialize(root, profile, selection="architecture"):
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
    actions={TASK:("read","write"),EVIDENCE:("read","write"),SUBMIT:("read","write"),
             output:("read","write"),STATUS:("read","write"),routine_ref:("read","write"),
             "#MCP:filesystem:FS":("read",),role_ref:("read",),model_id(profile):("infer",),
             "@"+EVENT:("write",),"%"+RUNNER:("write",)}
    actions.update({"?REST:"+name:("read",) for name in REST})
    policy={"commands":{name:{"execute":{"user":["operator"]}} for name in
             ("get","set","state.eq","run.start","qc."+alias)},
            "resources":{ref:{action:{"user":["operator"]} for action in allowed}
                         for ref,allowed in actions.items()}}
    private=sqlite(str(root/"security.sqlite"))
    try:
        PrivateStore(private,"iam","coderunner").provision({"users":{"operator":{"groups":[]}},"groups":{}})
        PrivateStore(private,"ac","coderunner").provision(policy)
    finally:
        private.close()
    return policy


def compose(root, profile, provider, policy, token, endpoint, selection="architecture"):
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
        binding=AuthenticatedRESTBinding(mapping,endpoint["port"],endpoint["cert"],endpoint["key"],
            [endpoint["host"]+":"+str(endpoint["port"])],bind_ip=endpoint["bind"],public_assets=assets)
        return {">coderunner":binding}
    mounts=("$MEM","#REST","#CODERUNNER","&R.system","&R","#MCP")
    return build(str(root),mounts,mounts,"$MEM",security=security,declare_state=declare,
        restore=restore,ter_context_setup=ter_setup,authenticated_expose_setup=expose_setup,
        adapter_extensions={"lib":(lib,("storage","navigation"))},
        expression_sources={"coderunner":lambda path:lambda key:rest.get(key[5:]) if key.startswith("REST:") else None},
        expression_resource=lambda address:address,
        check_dependencies=lambda cfg,components:cfg["state"]["backend"]=="mem" and set(components)=={"q"},
        **q.boot_options())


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
