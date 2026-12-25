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
from system.cm.q.chat import Chat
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
EDITOR_SOURCE = "#REST:editor:draft"
EDITOR_SUBMIT = "#REST:editor:save"
EDITOR_STATUS = "#CODERUNNER:editor:STATUS"
EDITOR_ROUTINE = "&R.system:coderunner.editor.save"
EDITOR_RUNNER = "coderunner:editor:save"
EDITOR_TRIGGER = "coderunner:submit:editor"
CHAT_ROLE = "#ROLES:system:coderunner_editor.role"
PROMPT_DRAFT = "#P:coder.draft"
PROMPT_SAVE = "coderunner:prompt:save"
PROMPT_ROUTINE = "&R.system:coderunner.prompt_editor.save"


JEEVES_ROLE = "#ROLES:system:jeeves.role"


def authoring_chats(jeeves=False):
    # One Q Chat implementation and one pinned role; only the STATE roots
    # and explicitly selected event routes differ.
    rows = tuple({"alias":"editor_"+kind,"root":"$Q:coder:"+kind,"role":CHAT_ROLE,
                  "history":"$Q:coder:"+kind+":ch",
                  "route":route+":chat:",
                  "message":"#REST:"+route+":chat:message",
                  "status":"#REST:"+route+":chat:run",
                  "runner":"coderunner:"+kind+":chat",
                  "routine":"&R.system:coderunner."+definition+".chat"}
                 for kind,route,definition in (("routine","editor","editor"),
                                                ("prompt","prompt-editor","prompt_editor")))
    if jeeves:
        rows += ({"alias":"jeeves","role":JEEVES_ROLE,"root":"$Q:coder:jeeves",
                  "history":"$Q:coder:jeeves:ch","route":"jeeves:chat:",
                  "message":"#REST:jeeves:chat:message","status":"#REST:jeeves:chat:run",
                  "runner":"coderunner:jeeves:chat","routine":"&R.system:jeeves.chat"},)
    return rows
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


def selected_names(selection):
    if selection == "all":
        return tuple(SELECTIONS)
    if selection not in SELECTIONS:
        raise ValueError("Unknown Coder routine")
    return (selection,)


def flow(name, legacy=False, direct=True):
    output, alias, routine_ref, role_ref = selected(name)
    # Architecture keeps the original addresses; additional flows use
    # their own explicit STATE namespace. Existing roots keep their grants.
    shared = legacy or name == "architecture"
    prefix = "" if shared else name + ":"
    submit = "#REST:" + prefix + "run"
    return {"name": name, "output": output, "alias": alias,
            "routine": routine_ref, "role": role_ref,
            "task": "#REST:" + prefix + "task",
            "evidence": "#REST:" + prefix + "evidence",
            "submit": submit,
            "status": submit if direct and not legacy else (STATUS if shared else "#CODERUNNER:" + name + ":STATUS"),
            "route": prefix, "result_route": "architecture" if shared else prefix + "result",
            "runner": RUNNER if legacy else "coderunner:" + name,
            "trigger": "coderunner:submit" if legacy else "coderunner:submit:" + name}


def runner_names(selection, legacy=False, editor=True, authoring=True, jeeves=False):
    names = tuple(flow(name, legacy)["runner"] for name in selected_names(selection))
    names += ((EDITOR_RUNNER,) if editor and not legacy else ())
    if authoring and editor and not legacy:
        names += (PROMPT_SAVE,) + tuple(row["runner"] for row in authoring_chats(jeeves))
    return names


def rest_routes(rows, editor=False, direct=True, authoring=False, jeeves=False):
    routes = {}
    for row in rows:
        for route, field in (("task", "task"), ("evidence", "evidence"), ("run", "submit"),
                             ("status", "status")):
            routes[row["route"] + route] = "get " + row[field]
        routes[row["result_route"]] = "get " + row["output"]
    if editor:
        routes.update({"editor:draft": "get " + DRAFT,
                       "editor:save": "get " + EDITOR_SUBMIT,
                       "editor:status": "get " + (EDITOR_SUBMIT if direct else EDITOR_STATUS),
                       "editor:validate": "run.validate " + DRAFT})
        for row in rows:
            routes["editor:system:" + row["name"]] = "get " + row["routine"]
    if authoring:
        routes.update({"prompt-editor:draft":"get "+PROMPT_DRAFT,
                       "prompt-editor:status":"get #REST:prompt-editor:save"})
        for row in authoring_chats(jeeves):
            routes[row["route"]+"history"]="get "+row["history"]
            routes[row["route"]+"status"]="get "+row["status"]
    return routes


def model_id(profile):
    return "model:" + ":".join(profile[k] for k in ("provider", "model", "digest"))


def resource(kind, value):
    if kind == "model": return model_id(value)
    if kind in ("role", "target"): return value
    raise ValueError("Undeclared Q resource")


def initialize(root, profile, selection="all", console_config=None, jeeves=False):
    rows = tuple(flow(name) for name in selected_names(selection))
    # Explicit fresh development installation only. Refuse all overwrites.
    root.mkdir(mode=0o700, parents=True, exist_ok=False)
    (root / "config").mkdir()
    (root / "MCP/filesystem").mkdir(parents=True)
    (root / "system/library/routines").mkdir(parents=True)
    (root / "library/routines").mkdir(parents=True)
    (root / "library/prompts").mkdir(parents=True)
    (root / "roles").mkdir()
    fixture=json.loads((HERE / "vertical.json").read_text(encoding="utf-8"))
    (root / "MCP/filesystem/FS.json").write_text(json.dumps(fixture["mcp"]), encoding="utf-8")
    system_library = HERE.parents[1] / "system/library"
    for name in SELECTIONS:
        _, _, _, ref = selected(name)
        filename = ref.rsplit(":", 1)[1]
        (root / "roles" / filename).write_bytes((system_library / "roles" / filename).read_bytes())
    (root/"roles/coderunner_editor.role").write_bytes((system_library/"roles/coderunner_editor.role").read_bytes())
    if jeeves:
        (root/"roles/jeeves.role").write_bytes((system_library/"roles/jeeves.role").read_bytes())
        (root/"system/library/routines/jeeves.json").write_bytes((system_library/"routines/jeeves.json").read_bytes())
    (root/"system/library/routines/coderunner.json").write_bytes((system_library/"routines/coderunner.json").read_bytes())
    bindings={"$MEM":{"adapter":"mem","config":{}},
              "#REST":{"adapter":"sqlite","config":{"path":str(root/"requests.sqlite")}},
              "#CODERUNNER":{"adapter":"sqlite","config":{"path":str(root/"state.sqlite")}},
              "&R.system":{"adapter":"lib","config":{"directory":str(root/"system/library/routines"),"mode":"R"}},
              "&R":{"adapter":"lib","config":{"directory":str(root/"library/routines"),"mode":"RW"}},
              "#MCP":{"adapter":"lib","config":{"directory":str(root/"MCP"),"mode":"R"}},
              "#P":{"adapter":"lib","config":{"directory":str(root/"library/prompts"),"mode":"RW","value_type":"text"}},
              "$Q":{"adapter":"sqlite","config":{"path":str(root/"chat.sqlite")}}}
    config={"state":{"backend":"mem","structured":True,"bindings":bindings},
            "event":{"capacity":max(4,len(rows)+4)},"runner":{"capacity":4},"ac":{"enabled":True},
            "exp":{"source":"coderunner","path":"rest"}}
    (root/"config/config.json").write_text(json.dumps(config),encoding="utf-8")
    qprofiles = dict(default=profile, **{row["alias"]:profile for row in rows})
    qprofiles.update({row["alias"]:profile for row in authoring_chats(jeeves)})
    (root/"config/q.json").write_text(json.dumps(qprofiles),encoding="utf-8")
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
            "selection": selection, "ollama_port": console_config["ollama_port"], "scope_version": 6 if jeeves else 5
        }, indent=2), encoding="utf-8")
    policy = declared_policy(profile, selection, console_config is not None, jeeves=jeeves)
    private=sqlite(str(root/"security.sqlite"))
    try:
        PrivateStore(private,"iam","coderunner").provision({"users":{"operator":{"groups":[]}},"groups":{}})
        PrivateStore(private,"ac","coderunner").provision(policy)
    finally:
        private.close()
    return policy


def declared_policy(profile, selection, console=False, legacy=False, editor=True, direct=True, authoring=True, jeeves=False):
    """Fixture declaration/initial grants; actual grants load from private AC."""
    direct = direct and not legacy
    rows = tuple(flow(name, legacy, direct) for name in selected_names(selection))
    actions={DRAFT:("read","write"), "#MCP:filesystem:FS":("read",),
             model_id(profile):("infer",)}
    commands = ["get", "set", "run.start", "run.validate"]
    commands.append("event.emit" if direct else "state.eq")
    for row in rows:
        for field in ("task", "evidence", "submit", "output", "status", "routine"):
            actions[row[field]] = ("read", "write")
        actions[row["role"]] = ("read",)
        actions["@" + row["runner"]] = ("write",)
        actions["%" + row["runner"]] = ("write",)
        commands.append("qc." + row["alias"])
    editor = editor and not legacy
    if editor:
        commands.append("state.copy")
        actions.update({EDITOR_SOURCE:("read","write"), EDITOR_SUBMIT:("read","write"),
                        (EDITOR_SUBMIT if direct else EDITOR_STATUS):("read","write"), EDITOR_ROUTINE:("read",),
                        "@"+EDITOR_RUNNER:("write",), "%"+EDITOR_RUNNER:("write",)})
    authoring = authoring and direct and editor
    if authoring:
        actions.update({PROMPT_DRAFT:("read","write"),"#REST:prompt-editor:draft":("read","write"),
                        "#REST:prompt-editor:save":("read","write"),PROMPT_ROUTINE:("read",),
                        "@"+PROMPT_SAVE:("write",),"%"+PROMPT_SAVE:("write",),
                        CHAT_ROLE:("read",)})
        for row in authoring_chats(jeeves):
            commands.append("q."+row["alias"])
            actions[row["role"]] = ("read",)
            for field in ("history","message","status"):
                actions[row[field]]=("read","write")
            actions[row["routine"]]=("read",)
            actions["@"+row["runner"]]=("write",)
            actions["%"+row["runner"]]=("write",)
    actions.update({"?REST:"+name:("read",) for name in rest_routes(rows, editor, direct, authoring, jeeves)})
    if console:
        actions[">webengine"] = ("read", "start", "stop")
        commands.extend(("ls", "expose.status", "expose.start", "expose.stop"))
    policy={"commands":{name:{"execute":{"user":["operator"]}} for name in
             commands},
            "resources":{ref:{action:{"user":["operator"]} for action in allowed}
                         for ref,allowed in actions.items()}}
    return policy


def compose(root, profile, provider, policy, token, endpoint, selection="all",
            console_docs=None, legacy=False, editor=True, direct=True, authoring=True, jeeves=False):
    if legacy and selection == "all":
        raise ValueError("Legacy Coder installation selects one routine")
    direct = direct and not legacy
    rows = tuple(flow(name, legacy, direct) for name in selected_names(selection))
    editor = editor and not legacy
    authoring = authoring and direct and editor
    rest = rest_routes(rows, editor, direct, authoring, jeeves)
    editor_status = EDITOR_SUBMIT if direct else EDITOR_STATUS
    roles=Roles.from_roots(root/"roles",None)
    q=SelectedQ({profile["provider"]:provider},{profile["provider"]:"local"},roles,
                {row["alias"]:{"role":row["role"],"role_digest":roles.pin(row["role"]),
                               "definition":row["evidence"]} for row in rows},
                resource,lambda plan,value:type(value) is str and bool(value.strip()),
                chats={row["alias"]:Chat(row["root"],row["role"],roles.pin(row["role"]))
                       for row in authoring_chats(jeeves)} if authoring else None)
    def canonical(mount,key):
        if mount in ("#REST","#CODERUNNER","#MCP","&R.system","&R") + (("#P","$Q") if authoring else ()) and key:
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
        triggers, events, runners = {}, {}, {}
        for row in rows:
            fields = [("task",""),("evidence",""),("status","ready"),("output","")]
            if not direct:
                fields.append(("submit",False))
            for field,value in fields:
                address = row[field]
                if not state.get_entry(address)[0]:
                    state.set(address,value)
            # TER snapshots are volatile. Never replay a previous incomplete
            # submission on startup; leave its evidence/output for inspection.
            if (state.get_entry(row["status"])[1] in ("queued","running")
                    or (not direct and state.get_entry(row["submit"])[1] is True)):
                if not direct:
                    state.set(row["submit"],False)
                state.set(row["status"],"interrupted")
            found,routine=state.get_entry(row["routine"])
            if not found:
                raise ValueError("System routine missing: " + row["name"])
            runner = row["runner"]
            if not direct:
                triggers[row["trigger"]] = ("state.eq "+row["submit"]+" true",runner)
            events[runner] = runner
            runners[runner] = routine
        if editor:
            entries = [(EDITOR_SOURCE,[]),(editor_status,"ready"),(DRAFT,[])]
            if not direct:
                entries.append((EDITOR_SUBMIT,False))
            for address,value in entries:
                if not state.get_entry(address)[0]:
                    state.set(address,value)
            if (state.get_entry(editor_status)[1] in ("queued","saving")
                    or (not direct and state.get_entry(EDITOR_SUBMIT)[1] is True)):
                if not direct:
                    state.set(EDITOR_SUBMIT,False)
                state.set(editor_status,"interrupted")
            found,routine=state.get_entry(EDITOR_ROUTINE)
            if not found:
                raise ValueError("System editor save routine missing")
            if not direct:
                triggers[EDITOR_TRIGGER] = ("state.eq "+EDITOR_SUBMIT+" true",EDITOR_RUNNER)
            events[EDITOR_RUNNER] = EDITOR_RUNNER
            runners[EDITOR_RUNNER] = routine
        if authoring:
            for address,value in ((PROMPT_DRAFT,""),("#REST:prompt-editor:draft",""),
                                  ("#REST:prompt-editor:save","ready")):
                if not state.get_entry(address)[0]:
                    state.set(address,value)
            if state.get_entry("#REST:prompt-editor:save")[1] in ("queued","saving"):
                state.set("#REST:prompt-editor:save","interrupted")
            found,routine=state.get_entry(PROMPT_ROUTINE)
            if not found: raise ValueError("Prompt editor save routine missing")
            events[PROMPT_SAVE]=PROMPT_SAVE
            runners[PROMPT_SAVE]=routine
            for row in authoring_chats(jeeves):
                for address,value in ((row["history"],{}),(row["message"],""),(row["status"],"ready")):
                    if not state.get_entry(address)[0]:
                        state.set(address,value)
                if state.get_entry(row["status"])[1] in ("queued","running"):
                    state.set(row["status"],"interrupted")
                found,routine=state.get_entry(row["routine"])
                if not found: raise ValueError("Editor chat routine missing")
                events[row["runner"]]=row["runner"]
                runners[row["runner"]]=routine
        return triggers, events, runners
    def ter_setup(boundary,config,components):
        controls={(kind,row["runner"]):prefix+row["runner"] for row in rows
                  for kind,prefix in (("event","@"),("runner","%"))}
        triggers=set() if direct else {row["trigger"] for row in rows}
        if editor:
            controls[("event",EDITOR_RUNNER)] = "@"+EDITOR_RUNNER
            controls[("runner",EDITOR_RUNNER)] = "%"+EDITOR_RUNNER
            if not direct:
                triggers.add(EDITOR_TRIGGER)
        if authoring:
            for runner in (PROMPT_SAVE,)+tuple(row["runner"] for row in authoring_chats(jeeves)):
                controls[("event",runner)]="@"+runner
                controls[("runner",runner)]="%"+runner
        return boundary.ter_context(lambda name:token if name in triggers else None,
                                    lambda kind,name:controls[(kind,name)])
    def expose_setup(config,components,errors,ingress,restricted,authenticated):
        post_events = None
        if direct:
            post_events = {"/rest/"+row["route"].replace(":","/")+"run":row["runner"] for row in rows}
            if editor:
                post_events["/rest/editor/save"] = EDITOR_RUNNER
            if authoring:
                post_events["/rest/prompt-editor/save"]=PROMPT_SAVE
                for row in authoring_chats(jeeves):
                    post_events["/rest/"+row["route"].replace(":","/")+"run"]=row["runner"]
        mapping=AuthenticatedRest("#",restricted,errors,authenticated,ingress,
                                  lambda address:False,max_body_bytes=262144,
                                  post_events=post_events)
        assets={url:(mime,(HERE/"web"/name).read_bytes()) for url,mime,name in
                (("/","text/html; charset=utf-8","index.html"),
                 ("/app.js","text/javascript; charset=utf-8","app.js"),
                 ("/style.css","text/css; charset=utf-8","style.css"))}
        # Only trusted enumerated workflow names and symbolic addresses are
        # projected here; the browser selects a fixed route, never a CS line.
        options = "".join(
            '<option value="{name}" data-prefix="{prefix}" data-result="{result}" '
            'data-output="{output}">{label}</option>'.format(
                name=row["name"], prefix=row["route"].replace(":","/"),
                result=row["result_route"].replace(":","/"), output=row["output"],
                label=row["name"].title()) for row in rows)
        mime, page = assets["/"]
        page = page.decode("utf-8").replace("<!-- CODER_ROUTINES -->",options)
        if editor:
            page = page.replace('id="editor" hidden', 'id="editor"')
        if direct:
            page = page.replace("<body>", '<body data-direct="true">')
        if authoring:
            page = page.replace('id="editor-mode" hidden', 'id="editor-mode"').replace('id="authoring-chat" hidden', 'id="authoring-chat"')
        if authoring and jeeves:
            page = page.replace("<!-- CHAT_ROLES -->", '<option value="jeeves" selected>Jeeves</option>')
        assets["/"] = (mime,page.encode("utf-8"))
        if console_docs is not None:
            assets = public_assets(HERE.parents[1], assets)
        host = endpoint["host"] + ("" if endpoint["port"] == 443 else ":"+str(endpoint["port"]))
        binding=AuthenticatedRESTBinding(mapping,endpoint["port"],endpoint["cert"],endpoint["key"],
            [host],bind_ip=endpoint["bind"],public_assets=assets)
        return {(">webengine" if console_docs is not None else ">coderunner"):binding}
    mounts=("$MEM","#REST","#CODERUNNER","&R.system","&R","#MCP") + (("#P","$Q") if authoring else ())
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
    if (type(coder) is not dict
            or set(coder) not in ({"selection", "ollama_port"},
                                  {"selection", "ollama_port", "scope_version"})
            or type(coder.get("scope_version", 1)) is not int
            or coder.get("scope_version", 1) not in (1, 2, 3, 4, 5, 6)
            or coder["selection"] not in ("all", *SELECTIONS)
            or type(coder["ollama_port"]) is not int
            or not 1 <= coder["ollama_port"] <= 65535):
        raise ValueError("Invalid selected Coder profile")
    legacy = coder.get("scope_version", 1) == 1
    editor = coder.get("scope_version", 1) >= 3
    direct = coder.get("scope_version", 1) >= 4
    authoring = coder.get("scope_version", 1) >= 5
    jeeves = coder.get("scope_version", 1) >= 6
    if legacy and coder["selection"] == "all":
        raise ValueError("Legacy installation cannot select all routines")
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
    profiles = Profiles(qcfg, {"ollama": "local"})
    aliases = [selected(name)[1] for name in selected_names(selection)]
    if authoring:
        aliases.extend(row["alias"] for row in authoring_chats(jeeves))
    profile = profiles.resolve(aliases[0])
    if any(profiles.resolve(alias) != profile for alias in aliases):
        raise ValueError("This Coder composition requires one shared pinned model profile")
    provider = Ollama(port=coder["ollama_port"], mode="generate")
    if not provider.check_pin(profile):
        raise ValueError("Selected installed model pin unavailable")
    token = secrets.token_urlsafe(32)
    endpoint = dict(row, bind=bind)
    boot = compose(root, profile, provider, declared_policy(profile, selection, True, legacy, editor, direct, authoring, jeeves),
                   token, endpoint, selection, {"exposes": expose, "coder": coder}, legacy, editor, direct, authoring, jeeves)
    url = "https://" + row["host"] + ("" if row["port"] == 443 else ":" + str(row["port"]))
    return boot, token, url, runner_names(selection, legacy, editor, authoring, jeeves)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,required=True,help="New isolated development installation directory")
    parser.add_argument("--routine",choices=("all", *SELECTIONS),default="all")
    parser.add_argument("--jeeves",action="store_true",help="Select the offline Jeeves chat role and isolated history")
    parser.add_argument("--resume",action="store_true",help="Resume a matching previously initialized standalone Jeeves root")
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
    if args.resume:
        if not args.jeeves or not root.is_dir() or (root/"config/coder.json").exists():
            parser.error("Resume requires an existing standalone --jeeves root")
        try:
            qcfg=json.loads((root/"config/q.json").read_text(encoding="utf-8"))
            expected={"default",*(selected(name)[1] for name in selected_names(args.routine)),
                      *(row["alias"] for row in authoring_chats(True))}
            if set(qcfg)!=expected or any(value!=profile for value in qcfg.values()):
                raise ValueError("Selected model or alias profile differs")
            roles=Roles.from_roots(root/"roles",None)
            roles.pin(JEEVES_ROLE)
            if not (root/"security.sqlite").is_file() or not (root/"chat.sqlite").is_file():
                raise ValueError("Existing stores unavailable")
        except (OSError,ValueError,TypeError):
            parser.error("Resume rejected: use the same explicit model/profile and workflow selection")
        policy=declared_policy(profile,args.routine,jeeves=True)
    else:
        if root.exists(): parser.error("Choose a new --root; existing installations are not changed")
        policy=initialize(root,profile,args.routine,jeeves=args.jeeves)
    token=secrets.token_urlsafe(32)
    boot=compose(root,profile,provider,policy,token,{"bind":args.bind,"host":args.host,
        "port":args.port,"cert":args.cert,"key":args.key},args.routine,jeeves=args.jeeves)
    try:
        boot.start()
        for runner in runner_names(args.routine,jeeves=args.jeeves):
            boot.execute("run.start "+runner,token).require_success()
        print("CodeRunner Expose: https://"+args.host+":"+str(args.port),flush=True)
        print("Selected routine: "+args.routine,flush=True)
        print("Operator bearer token: "+token,flush=True)
        print("Source evidence is supplied manually; FS-MCP model tools not yet selected.",flush=True)
        while True:
            result=boot.step()
            if isinstance(result,Error):
                print(result, flush=True)
            time.sleep(.005)
    except KeyboardInterrupt:
        pass
    finally:
        boot.close()


if __name__=="__main__":
    main()
