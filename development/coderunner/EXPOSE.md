# CodeRunner HTTPS Expose — first runnable composition

UNLOCKED development installation. This launcher selects the existing AIGMos BOOT,
HC.EXPOSE, HTTPS REST, CS, TER, Q/QC, IAM/AC, STATE, DWH and SQLite. No standalone
runtime, no production policy changes, no arbitrary CS endpoint.

## Normal launch (recommended)

```bash
python3 AIGMos.py
```

On an unprovisioned checkout, select **2: AIGMos Coder**. Select a new
private installation directory outside the source checkout or enter the path of
an already provisioned Coder root. For a new installation, select an installed
local Ollama model (the exact digest is selected automatically), the installation
network address, exact browser host, port (80 by default) and existing TLS
certificate/key. The launcher does not download models or generate certificates.
If a local AIGMos installation is already configured in this checkout, it is
preserved; use `python3 AIGMos.py --profile coder` once to choose the separate
Coder installation.

After successful BOOT, the checkout-local, ignored `.aigmos-instance` file
remembers only the selected directory. Subsequent **`python3 AIGMos.py`**
launches that instance without repeating configuration or passing CLI options.
The actual model, IP and TLS/Expose settings are read from the selected root's
owner configuration. Expose is still started manually from `/expose` →
`>webengine` → S. Copy the volatile HTTPS bearer token from the local console.
To run the ordinary local installation without changing the saved selection,
use `--profile local`. To forget the selection, remove only the local
`.aigmos-instance` file; the private installation and its grants remain intact.

The selected profile is still the protected development composition, not a
migration into an existing non-AC local runtime. Older Coder roots retain their
scope and grants; select a fresh root to get both current editors.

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

## Normal console: protected Coder development profile

Owner-test now uses the normal entry point with an explicit development
composition, rather than a separate Coder HTTP process. Use a fresh separate
installation directory; the normal existing installation is not migrated.

```bash
python3 AIGMos.py --profile coder --root /path/to/new-coder-test \
  --initialize --model <installed-ollama-model> --digest <model-sha256> \
  --cert /path/to/server-cert.pem --key /path/to/server-key.pem \
  --port 8443
```

TLS is mandatory for the bearer token. Use a certificate trusted by your
browser and matching its exact host. For LAN use choose `--bind` and
`--host` explicitly at initialization, rather than embedding a machine IP
in source. No need to run AIGMos as root. The default recommendation is 80;
8443 is an example of a nonprivileged HTTPS port.

Copy the ephemeral operator token shown locally; enter the normal console,
type `/expose`, select `>webengine`, S. Open the reported HTTPS URL, enter
the token and submit an architecture task with manually supplied evidence.
Stop with X. Restart the same isolated installation without initialization:

```bash
python3 AIGMos.py --profile coder --root /path/to/new-coder-test
```

New installations select all seven routines by default. Choose a narrower set with
`--routine architecture` (or any individual routine) at initialization. The browser
selects a workflow without restarting BOOT. Older single-routine roots retain their
original paths, roles and grants; no automatic upgrade of private policy.
The development profile uses its existing one-user fixture admission and
the pinned local Ollama adapter. Do not treat it as a production multiuser
deployment. The existing public transport of the ordinary local profile is
unchanged. The full Coder editors, generic DWH page provider, live MCP
loop and sandbox are not yet integrated. Owner checks:
`PYTHONPATH=. python3 tests/coderunner_expose.py`; native authenticated
Expose cases include EXPOSE.guarded_local_control. No tests were run in
the coding session.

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
