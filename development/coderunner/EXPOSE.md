## INSTALL-owned EXP and REST event selection — 2026-12-28

Source implemented; owner-run acceptance pending. Existing version-2 install plans optionally declare `expressions` and `rest_events`. No new installer, CS command, endpoint registry, or runtime dependency.

Example for an explicitly selected package named `example` (merge these fields into its actual install.json):

```json
{
  "expressions": {
    "?REST:example:result": "expressions/result.cs"
  },
  "rest_events": {
    "/rest/example/apply": "example:apply"
  }
}
```

- The package's existing `events` must declare `example:apply`, with its existing runner/routine target. Native expression source is exactly one nonempty CS line in the package's expressions directory, e.g. `get $example:result`. Targets must be owned `?example:...` or `?REST:example:...`; route must be `/rest/example/...`. Package addresses use unambiguous ASCII segment names (no dotted document-member aliases). Explicit installed definition ownership and read/compute/result effect are checked against the selected sealed CS registry without executing the expression. Runtime still enforces the existing EXP restricted effect ceiling.
- Configure the existing EXP LIB source as documented previously; INSTALL writes missing definitions via that same selected adapter, not an independent store. Differing existing content is rejected, not overwritten. The existing `$system.install:modules` record stores the plan, and boot validates admitted definitions from the selected library rather than re-reading package source. No implicit package discovery.
- Existing view-only v2 packages can opt in using `install <module> composition` (or existing `site` migration for a published SITE): additive expression/event binding and previously absent routine activation only, no removal or silent replacement. Version-1 and other unchanged plans use their same install contract. Ordinary install remains exact/idempotent.
- For ordinary loopback # REST, explicitly configure the instance field `"rest_modules": ["example"]` instead of `post_events`. The two ownership selections are mutually exclusive. The existing REST binding reads the selected installed package maps once at listener start; no request-time route registration or package auto-discovery. Uninstalled or undeclared packages fail closed. Restart the listener explicitly to select newly installed additive bindings. Existing config-specified post_events uses the same canonical Rest mapping.
- Use `install example`, `run.start example:apply`, `expose.start >rest` through local CS/boot.cs as appropriate. POST writes #REST:example:apply and emits only the declared event; GET evaluates ?REST:example:result. HTTP success indicates admission, not asynchronous routine completion. No arbitrary request-body CS execution.
- New owner-run fixture METAMODULE.rest_bindings covers additive migration, invalid expression effects, foreign path rejection, preserved existing definitions, event -> actual TER routine, and restart without package source. No autonomous test execution.
- Still open: migrate actual existing panel actions to these bindings in complete package closures; Expose manager package, FlowChart and Jeeves graph, and Q/QC/MCP/#T work. Existing SITE/Definition callback actions have not yet been removed. No actual MetaModule package modified by this infrastructure commit, so no backup-package update required.

## REST/EXP and boot.cs implementation — 2026-12-28

The first correction layer is implemented in source; owner-run acceptance is pending. Ordinary CP now selects existing EXP and cooperative local REST transport. No alternate command parser or HTTP dispatch framework was added. Static/WebEngine detached public HTTP moved intact into the independent PUBLIC_HTTP library; REST_HTTP is independent of WEB_AUTHORING.

Explicit owner configuration (merge into existing documents; do not overwrite existing configuration/data):

- config/config.json: `"exp": {"source":"lib","path":"library/expressions"}`. Create the local `library/expressions/REST` directory. For example `library/expressions/REST/value.json` contains the JSON string `"get $example:value"`. The existing LIB adapter reads exact definitions; the existing EXP evaluator executes restricted CS. The configured definition directory is read-only to EXP and not a new symbol store or HTTP route registry.
- config/exposes.json instances: `">rest": {"type":"rest","mode":"$","bind_ip":"127.0.0.1","port":8887}`. Explicit boot_order required; use [] to start manually. GET /rest/value evaluates ?REST:value. For # mode select `"mode":"#"`, configure state.structured=true and an explicit #REST SQLite binding with its own file, e.g. `"#REST":{"adapter":"sqlite","config":{"path":"rest.sqlite"}}`. POST writes route-derived #REST address; optional `post_events` maps exact /rest/... paths to owner-selected TER events. No LAN/public binding or credential fallback added.
- boot.cs may contain `test all`, `expose.start >rest` or `expose.start >jeeves_chat lan` in explicit order. The owner-controlled boot script runs once after Expose control activation and before configured autostart, with no scheduler polling until boot succeeds. An explicit start and boot_order for the same service do not reopen it; if the script stops a configured autostart service, boot_order subsequently starts it. For fully script-controlled lifecycle use boot_order:[]. AC scripts remain rejected; hard fail and cleanup preserved.
- Successful CSo results appear in the interactive console buffer; ephemeral invitation data is not printed to redirected stdout or written into STATE or logs by this projection. Non-interactive boot has no invitation display.
- Owner regression fixtures: BUILD.real_closure and EXPOSE.local_rest_boot_script; existing REST/EXP/BOOT/Expose fixtures remain. No tests run by agent.
- Still open: migrate existing SITE and Definition authoring custom mappings in one coherent MetaModule/INSTALL change; pending exact expression/event/routine package ownership, FlowChart and Jeeves routine graph, tool vertical. Standalone REST plumbing does not itself fix Jeeves custom action handlers or MCP.

# CodeRunner HTTPS Expose — first runnable composition

UNLOCKED development installation. This launcher selects the existing AIGMos BOOT,
HC.EXPOSE, HTTPS REST, CS, TER, Q/QC, IAM/AC, STATE, DWH and SQLite. No standalone
runtime, no production policy changes, no arbitrary CS endpoint.

## Normal launch (owner correction)

```bash
python3 AIGMos.py
```

AIGMos has one ordinary instance. The previous installation profile chooser
and private Coder launch selection were incorrect and have been removed.
Onboarding's existing System Library import installs definition files and
selects `#R:system`, `#P:system` (R) and `#R`, `#P` (RW). They are
library definitions, not live `&` routines or TER runner registrations.
The separate optional CP install command now stages the module-owned definition plan,
validates command closure and publishes explicit runner/event definitions. Import never starts
a runner or opens an Expose. Roles remain in the existing System role library.

The normal `/expose` panel remains the entry to WebEngine. The protected
Coder fixture below is historical development evidence; the normal Coder
MetaModule's two save routines can be installed from local CS; authenticated
QC/event/WebEngine editor projections still require integration. Do not follow the older profile instructions
as normal installation steps.

## Historical explicit development launch

From the repository root on the coderunner branch, choose the actual LAN address
and installed Ollama tag. The exact model digest is read from the local inventory.

```bash
IP=192.168.0.18   # replace with homebrain's actual address
MODEL=gpt-oss:20b # replace with an installed tag
DIGEST=$(curl -fsS http://127.0.0.1:11434/api/tags | python3 -c 'import json,sys; print(next(x["digest"] for x in json.load(sys.stdin)["models"] if x["name"]==sys.argv[1]))' "$MODEL")
mkdir -p "$HOME/.local/share/aigmos-coderunner-tls"
TLS="$HOME/.local/share/aigmos-coderunner-tls"
if [ ! -e "$TLS/key.pem" ] && [ ! -e "$TLS/cert.pem" ]; then
  ( umask 077; openssl req -x509 -newkey rsa:2048 -nodes -days 30 \
    -subj "/CN=$IP" -addext "subjectAltName=IP:$IP" \
    -keyout "$TLS/key.pem" -out "$TLS/cert.pem" )
fi
PYTHONPATH=. python3 development/coderunner/expose.py \
  --root "$HOME/aigmos-coderunner-dev-1" --model "$MODEL" --digest "$DIGEST" \
  --bind 0.0.0.0 --host "$IP" --port 8885 --cert "$TLS/cert.pem" --key "$TLS/key.pem"
```

Open https://<actual-homebrain-ip>:8885. Verify/trust the certificate via the
browser's appropriate certificate trust mechanism. The terminal prints the
temporary operator bearer token. Paste it into the page; it is retained only
in page memory. Do not expose this development listener to the Internet.

Set a task, paste source evidence, and run. The browser POSTs only typed STATE
values; the selected TER trigger admits the immutable System routine. The Q
response is published to #CODERUNNER:ARCHITECTURE. The browser reads it through
the authenticated, restricted REST projection.

The launcher requires a **new** --root and never modifies an existing installation.
It uses persistent SQLite within that directory but restart/resume of that
directory is not yet implemented. Use an existing valid certificate if available;
do not overwrite existing TLS private keys. Production IAM/policy and full
WebEngine projectors are separate next increments.

## Library adapter

- &R.system → system/library/routines (R)
- &R → library/routines (RW)
- #MCP → MCP (R for this composition)
- &R.system:coderunner.architecture → coderunner.json → architecture array
- Colon segments select directories; final dotted segments select JSON members.
- R rejects set/delete before filesystem mutation, even when AC allows.
- JSON-only first slice; roles retain existing pinned .role loader. System/user
  TOOLS mounts and editor integration, routine manifests/build closure and
  migration from #T remain open.

## Verification

```bash
PYTHONPATH=. python3 tests/coderunner_expose.py
PYTHONPATH=. python3 tests/coderunner_vertical.py
```

Both deterministic integration fixtures pass. The HTTPS test generates an isolated
test certificate, authenticates the real REST ingress, submits a task, checks
STATE output, and demonstrates R/RW isolation. It uses a scripted provider; live
Ollama, browser acceptance and FS-MCP model tools still require owner testing.
The first web panel is a minimal same-origin HTML projection, not yet WebEngine.

## Starter library and short launcher

`sh development/coderunner/start.sh 192.168.0.18 gpt-oss:20b architecture`

The third argument selects one locked routine for the development instance:
architecture, review, plan, implementation, routine, role, tool. Each has a pinned
System role and a distinct symbolic output. Implementation and definition outputs
are text drafts only. The existing REST architecture projection key is retained
for compatibility and resolves to the selected output. The browser labels reflect
that selection. All seven definitions are copied into each fresh instance; only
the selected one is admitted by AC/TER. No FS-MCP calls or generated code execution.
The script creates a fresh private installation and TLS certificate on each run;
restart/resume is not implemented. PORT and NUM_CTX can be overridden in the environment.

## Normal AIGMos public transport smoke check (UNLOCKED)

The historical standalone development launcher is not the normal target.
After updating the `coderunner` branch, stop the local instance and retain
its existing owner configuration. For an existing installation, merge the
`>webengine` entry into `config/exposes.json` using the catalog format shown
in `development/config.exposes.json.example`. Preserve existing instances,
their endpoints, and boot order; migrate a legacy single static entry to
the catalog if needed. For example, an installation with no other selected
Expose services can use:

```json
{
  "instances": {
    ">static": {"type": "static", "port": 80},
    ">webengine": {"type": "webengine", "port": 80}
  },
  "boot_order": []
}
```

With a mixed catalog, omitted bind_ip comes from config/config.json's ip
(legacy missing ip: local loopback). Select 0.0.0.0 explicitly only when a
wildcard LAN bind is desired. Both entries may remain stopped on port 80.
Opening one takes the endpoint; opening the other on the same endpoint
must fail until it is released or the operator selects a different port.
If your OS denies an unprivileged bind to 80, select a permitted port.
Do not start the entire AIGMos process as root.

1. Run `python3 AIGMos.py` as normal.
2. Enter `/expose`, select `>webengine`, press S.
3. Open its displayed HTTP URL. The public front imports the actual
   WebEngine library and displays its version.
4. P shows local socket inventory; X stops the selected listener.
5. The native `test build` group includes the new transport checks.

This verifies the normal Expose lifecycle and public asset routing only.
Coder's protected edits, Q, TER and DWH page projections are not enabled
by this local non-AC profile. No cleartext credential or remote CS path
has been introduced. The next step is explicit authenticated foundation
selection and Coder composition through that boundary, not a second
runtime or listener specific to Coder.

## Retired Coder-specific console profile

The separate Coder startup profile is removed. Earlier scope-version fixture
tests are retained as development evidence only; they do not represent
module installation in the normal AIGMos instance.

## Seven-workflow increment (owner execution pending)

- Fresh normal Coder development roots default to `--routine all` and provision
  exact pinned QC aliases, System routines, event/runner identities and AC grants.
  All workflows run through one BOOT and selected HTTPS WebEngine instance.
- Architecture preserves the original symbolic addresses. Other workflows have
  separate task/evidence/submit/status keys and distinct STATE outputs. Results
  remain text drafts; no generated source is installed or executed. The browser
  selects a fixed route; it cannot send arbitrary commands.
- Reboot retains prior results but marks interrupted submissions instead of replaying
  volatile TER work. Same-workflow simultaneous submissions by multiple clients are
  not transactional; the fixture remains a single operator workflow. Model failure
  recovery in the browser, model profiles per workflow, FS-MCP and Studio authoring
  editors are future increments. An existing root is not silently granted new roles.
- Owner check: `PYTHONPATH=. python3 tests/coderunner_expose.py` now exercises all
  seven workflows, isolated input/output, command validation, unknown route denial,
  restart and prior LIB/Expose checks. Tests were not executed by the coding bot.

## Routine Editor (scope version 3)

Fresh Coder development roots now include the editor save runner at normal startup.
In the browser connect using the operator token, select a System workflow and
choose **Use selected System routine**, or load the existing User draft. Edit or
reorder the CS lines. **Save draft** submits the fixed editor TER workflow;
**Validate saved draft** checks the existing TER command closure without running
the draft. The same persistent slot is available from local CS:

```text
get &R:coder.draft
run.validate &R:coder.draft
```

The save input is ordinary REST STATE; the selected System save routine invokes
the registered `state.copy` command, which separately checks source read and
destination write through AC/STATE. No generic remote CS write endpoint or
System library write is introduced. Clearing every row and saving stores an
empty (invalid for execution) array. Existing version 1/2 roots retain their
private configuration and grants; the browser hides this editor in those roots.
This is the initial one-slot editor; no execution/admission, multi-client edit
transaction or .tmpl/DWH projector is claimed. Owner checks: `test boot`,
`test build`, and `PYTHONPATH=. python3 tests/coderunner_expose.py`.

## Direct REST events (scope version 4)

Fresh roots now use exact trusted POST bindings to the existing CS
`event.emit` command, after the route's STATE write. There are no trigger
definitions for Coder's selected workflows or editor save. Browser POSTs
"queued" to /run (or /editor/save); the routine updates that same #REST
symbol to running/saving and complete/saved. GET /status projects it.
Older roots (scope versions 1–3) keep their original trigger-based wiring
and grants until explicit owner migration.

An HTTP 204 confirms write and event admission, not completion. If emission
fails after the write, inspect the STATE status; a local operator can reset
a stale status after verifying no job is active. There is no implicit
rollback, deduplication or replay. Same-workflow multi-client admission
remains outside this single-operator fixture. Run the existing native REST
and authenticated Expose test groups and tests/coderunner_expose.py locally.

## Shared authoring editor (scope version 5)

A new root has Routine and Prompt modes in one panel. The routine draft remains
the existing `&R:coder.draft` array; prompt draft is a string at
`#P:coder.draft` in the selected User text LIB. Switch mode to see the
corresponding persistent chat history: `$Q:coder:routine:ch` or
`$Q:coder:prompt:ch`. Both chat aliases use the same pinned role/profile;
each turn is admitted through the existing direct REST event, TER and Q.
The shared chat does not execute generated code or alter the editor draft
unless the operator chooses Use generated result. The current tool selection
is empty for both; real FS-MCP tools, installation approval and generic
multi-document authoring remain separate increments. Existing roots are
not silently upgraded. Owner fixture: tests/coderunner_expose.py and native
Ollama tests; not executed in this session.

## Ordinary Expose management package (2026-12-28)

The separately installed `library/metamodules/expose` package uses the ordinary configured local REST # instance, not the Coder-specific implementation documented above. Its #SITE declares a generic `rest_list` panel, with `read`, `key`, `columns` and `action.<label>` bindings. The selected installation record admits the exact REST expressions and event paths. Start and stop are normal CS routines calling the existing Expose command with a single identity read from #REST through the existing restricted getter. REST does not grant LAN/PUBLIC sharing. The existing Expose owner is authoritative for runtime status and lifecycle. See package README for explicit setup and local acceptance; management configuration and other SITE migrations remain pending.
