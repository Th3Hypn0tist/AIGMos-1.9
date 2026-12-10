# AIGMos.py — first local CP runtime

Status: UNLOCKED. Current runtime baseline and instructions are in the 2026-12-10 section below; earlier dated sections are historical. Latest recorded owner suite 276/276; expected 290, not yet verified. Interactive acceptance pending. This is the actual BOOT and
HardCore runtime, not development_host.py and not a production-ready full
build. Initial console is POSIX CP (e.g. Debian).

## Current native testing (2026-12-05, supersedes earlier host notes)

`development_host.py` has been removed. Start `python3 AIGMos.py` and issue `test all`, `test input`, `test cs`, `test state`, `test ter`, `test expose` or another selected group through actual CS. The CP development checkout explicitly selects TEST and TEST_RUNNER; native test catalog is a library, not a second runtime. Pre-BOOT test action uses the same native command. Native fixtures are not a HardCore or MP dependency; full resource emission and secure build selection remain open. Synchronous fixture execution does not constitute live acceptance. Expected suite: 290, pending owner run (2026-12-10).

## Installation / first startup (historical before D-020/D-021; use current section below)

Owner clarification (2026-12-05): the onboarding tool creates config.json.
Manual copying of the example is not the installation workflow. The example
is retained as a development/test fixture only. Do not silently generate
configuration in AIGMos.py or the ConfigLoader. The first-install local CP Onboarding System View now opens automatically
on an interactive terminal when config.json is absent. Choose Setup, edit instance identity,
SQLite paths and queue capacities as needed, then select Review / create
config.json. Review the complete JSON and explicitly confirm creation.
Noninteractive startup with missing configuration fails with CONFIG_READ.
From the repository root:

    python3 AIGMos.py

Or select an already provisioned installation root:

    python3 AIGMos.py --root local-instance

No existing configuration is overwritten or reset by normal startup.

Example commands:

    CS> $system:boot = ready
    CS> get $system:boot
    CS> set $system:count 42
    CS> ls $system
    CS> $MEM:temporary = volatile
    CS> ls >

Ctrl-D closes the instance. Restart using the same root: ordinary $system
entries persist in state.sqlite; the explicitly mounted $MEM is volatile.
Optional boot.cs in the installation root is read by existing BOOT.
Relative SQLite paths resolve against the installation root.

Local-only trusted operator selection: no AC provider, DWH, network,
Q, external adapters, test command, user extensions or implicit modules.
Active AC config fails closed; no automatic reset or silent downgrade.
Optional unselected root settings fail the local dependency gate.
TER and all other HC mechanisms are instantiated and the scheduler advances
even while the console waits; no selected persisted TER definitions yet.
A failed CS invocation remains an error; subsequent independent local
commands may execute. EOF returns nonzero if any command/scheduler failed.

The launcher validates the selected ordinary system source closure using
the existing Snapshot and dependency validator before BOOT opens storage.
The shared local_profile mapping is provisional ownership, not a second
dependency declaration or official CW validation. Checkout host files,
physical installation emission, full source/resource closure and signed
provenance are not yet covered. No external dependencies added.
The POSIX line host uses UTF-8, max 65,536 bytes per line and 10 ms idle
poll; Windows/MP entrypoints and complete View host remain open.

Native test suite remains in development_host.py, not in this runtime.
Latest native owner acceptance: 257/257, 2657.368 ms. Interactive terminal
acceptance pending; no assistant-side tests executed.

## Selected setup storage (F10.1)

The development fixture now explicitly selects structured STATE and a
separate #SETUPS SQLite binding. In an already provisioned local instance,
`import.code library/setups #SETUPS` imports raw text retaining filenames.
F10.1 historical increment; automatic first-boot import and configuration
creation were subsequently implemented in F10.2. See below.

## F10.2 — actual first-install local Onboarding

Add bundled /library/setups/menupanel/onboarding menu and dialog JSON
resources and system/library/views/onboarding/view.tmpl. Use the existing
MenuPanel, ViewEngine, CursesDialogs and ordinary CS. AIGMos.py opens the
onboarding System View only when config.json is absent and stdin/stdout
are terminals. Existing or malformed configuration is never replaced;
noninteractive missing config retains CONFIG_READ. Existing installation
directory required; no silent defaults publication. Only the current
selected local CP SQLite/MEM/#SETUPS profile, explicitly no AC. User may
change event and runner capacities (1..9999; defaults 64) and explicitly
confirm publication. No target/module selection or secure provisioning yet.

Pre-BOOT uses a temporary in-memory composition of the actual Boot,
State and CS with a trusted synthetic config reader, no boot.cs, no network,
no scheduler execution, and no persistent database. Generic import.code
populates volatile #SETUPS from the bundled resource tree. Draft capacities
live in volatile STATE. setup.configure uses dialog and set through CS;
setup.commit reads draft and confirms through dialog, then trusted writer
validates against the selected local composition. Publish a mode-0600
temporary file, fsync, atomic no-replace hardlink, unlink and directory
fsync. No direct renderer write, no persistent secondary config store.
After cancel, close transient composition without creating config.
After commit, close it before ordinary BOOT.

Normal BOOT imports the same bundled resources via common import.code
before boot.cs if #SETUPS is selected, empty and initialization marker
absent. Exact trusted bundled source binding supports a separate instance
root; ordinary import source scope otherwise unchanged. A persisted
$system.setup:initialized=true marker prevents reimport; preserve already
nonempty legacy setup tree and mark initialized. Marker stored in basic
SQLite, not a second registry. A crash before marker may cause repeat
only when tree is empty; atomic replacement prevents partial imports.
No automatic import after marker exists; explicit import.code for updates.
Config publication and normal runtime initialization are separate gates:
successful config creation does not guarantee storage/BOOT acceptance.
Directory fsync failure after publication may leave a valid config;
do not roll back or overwrite it. POSIX filesystem hardlink support required.

4 additional BUILD native cases, expected TOTAL 256 (248 confirmed,
4 F09.1 pending, 4 F10.2 new). Headless onboarding test injects a host
driver, real CS, volatile Boot, persistent normal Boot/restart. Actual
interactive curses not yet tested. Existing menu host uses arrow selection
and Enter, Esc back/cancel; full direct shortcut handling, general
scheduler-safe runtime dialogs, resource closure and physical pruning open.
No Model, Q or HardCore changes. No assistant-side test execution.

## Owner acceptance — F09.1 / F10.2 (2026-12-05)

Owner reports:
- F09.1: TOTAL 252 | OK 252 | ERROR 0 | 2100.724 ms.
- F10.2: TOTAL 256 | OK 256 | ERROR 0 | 2647.377 ms.
Associated with requested baselines 5d892a5a0e247ad330a2a1b530cb9e6b3b7dbcf9 and 93d4ec196fae51702b906a70e9b7707a3cf686da, respectively. No independent local SHA attestation.
Native View, headless onboarding, configuration publication, cancellation,
first normal BOOT and persistent restart cases passed. Interactive terminal
acceptance remains pending. Earlier pending counts in dated notes are historical.

Next gate: launch the actual AIGMos.py on a fresh isolated instance directory
with a terminal, not the development host. Choose setup, optionally adjust
queue capacities, choose Create local CP configuration, select Create
configuration and confirm. Verify CS prompt, get $system.setup:initialized,
ls #SETUPS:menupanel:onboarding:menu, and persist a test value across restart.
Cancel in a separate fresh instance to confirm config.json is not created.
Do not overwrite or delete any existing instance configuration. No new code
changes or assistant-side test execution in this documentation commit.

## F10.3 — complete selected root configuration in Onboarding

Owner clarification: onboarding must present all config.json fields, including
instance name, not only queue sizes. Historical pinned 1.8 config.json uses
instance_name, ip, group. Restore these names in the local 1.9 root config
as validated metadata (ip is an address value, not a listener/bind setting;
group is not IAM). Existing local configs without identity remain valid.
No role/layout/AI/Q restoration; A19-016 and owner-specific configuration
boundaries remain unchanged. Root schema still UNLOCKED.

Seven editable values in the existing SETUPS menu: instance_name, ip, group,
state SQLite path, SETUPS SQLite path, event capacity, runner capacity.
Defaults AIGMos, 127.0.0.1, local, state.sqlite, setups.sqlite, 64, 64.
Text and integer dialogs load current volatile draft values. The existing
preview dialog shows the complete exact candidate JSON before explicit
publication, including build-fixed backend sqlite, structured=true,
custom=[], mount adapters/configs, runner.modes=once, input.root=$I and
ac.enabled=false. These fixed values are not arbitrary editable settings:
no unsupported backend, mount, mode, input or security capability is offered.
Validate draft, candidate, selected profile and distinct storage paths before
confirmation. Existing installation files are never overwritten by onboarding.
The selected SQLite files may already exist; actual database acceptance is
still normal BOOT. No direct state mirroring of protected config, no network
activation or role/group authorization implied. General selected-owner
configuration, custom builds and Expose/AC provisioning remain open.

Extend onboarding provision regression to verify identity, paths, preview,
fixed fields and actual runtime use of selected database paths; add one
validation case (expected 257, previous confirmed 256). No interactive
curses execution or assistant-side tests. No changes to Model, HC or Q.

## Owner acceptance — F10.3 (2026-12-05)

Owner report: TOTAL 257 | OK 257 | ERROR 0 | 2657.368 ms.
Associated with requested runtime baseline 07e7d72f0b79cf5131b674c28eed29372aab41e3; no independent local SHA attestation.
Native complete-local-config validation and extended onboarding provision
regression passed, including identity, chosen SQLite paths, configuration
preview and normal runtime startup. Interactive terminal acceptance remains
pending; no claim of custom-build, selected-owner, Expose or AC provisioning.
Next gate: start a new isolated instance in an actual terminal, edit instance
name and other selected values, review the complete JSON, explicitly create
the configuration and verify normal CS startup. Existing configurations must
not be removed or overwritten. Documentation-only acceptance update; no
assistant-side test execution.

## F10.4 — first onboarding dialog: Test all / Setup

Before setup navigation, show the selected startup.json dialog with Test all
and Setup. Test all invokes the pre-BOOT-only setup.test command, which runs
the actual development_host.py test all in an isolated subprocess using the
current Python executable, no shell, no interactive stdin, timeout 180s.
Native stdout/stderr and exit status are captured, the TOTAL line is shown
first in the existing scrollable preview dialog, and Back/Esc returns to the
same startup dialog. Both passed and failed suite results are visible;
neither creates config.json nor automatically enters Setup. Test modules
are not imported into the normal runtime. The test command is optional
checkout functionality, not a normal BOOT capability; missing/unavailable
test host reports failure. The action is synchronous, only pre-BOOT; no
live progress or asynchronous job introduced.

Setup enters existing MenuPanel; Esc back from its root returns to startup.
Existing draft remains in the same volatile STATE. Startup Esc cancels
onboarding without publishing config. New resources remain under the same
SETUPS dialog directory. New native regression checks both successful and
failed fake suite reports, repeated return to startup, Setup selection and
cancellation; the fake runner prevents recursion through test all. Existing
provision and cancellation regressions adapted to explicit startup choice.
Expected TOTAL 258; prior native owner acceptance 257/257. No Model, HC,
AC or Q changes. No assistant-side test execution or interactive curses
acceptance. Actual child test execution remains operator acceptance.

## F09.2 — restore 1.8 interactive startup and CS View

Owner requested clear -> original ASCII greeting -> View interface.
Reuse the greeting from pinned 1.8 system/boot.py and the monitor / label /
cs row sequence from system/library/layout/cs.tmpl at 20383e681. On successful
interactive BOOT, clear the screen, center the original greeting and wait for
a key (legacy 1.8 behavior), clear again, then render the CS View. Scheduler
continues stepping during the splash and input wait. The greeting is not
appended automatically to the monitor. The local instance name is the label.
The selected ViewEngine composes system/library/views/cs/view.tmpl, with
explicit monitor/label/cs factories and a CP curses host. Monitor occupies
remaining rows, bordered label and editor at bottom. History, cursor edit,
page scrolling, /clear, /greeting and /exit are local presentation controls.
All ordinary commands execute through existing BOOT CS. Local help and /help
are explicitly selected read commands listing the selected registry, with
initial usage text. No AC help projection or full recursive help yet.
Noninteractive input/output preserves the original plain line host. No new
runtime, dependencies, Model, HC or Q changes. First implementation supports
only the CS template's three-row renderer, not arbitrary panel layouts or
persistent View state. Three added native cases, expected 262 (258 owner
confirmed, one modal cleanup test pending, three new). Actual curses
rendering acceptance and modal repaint acceptance remain pending.

## F07.1 / F10.5 — Expose MenuPanel and startup order

Owner requests a separate Expose MenuPanel, also accessible from
Onboarding, to select boot bindings and their order. Show currently
occupied ports with known protocol-specific service names.
New #SETUPS:menupanel:expose resource is opened from Setup / Expose.
Boot order uses an explicit ordered subset of build-selected identities.
Draft stored in volatile STATE; final config.json.expose.boot_order is
an array (UNLOCKED provisional shape). No config write until existing
onboarding review and explicit commit. BOOT validates configured order
against the trusted registered bindings before restore/boot script;
HC.EXPOSE starts and polls only selected entries in requested order,
closes in reverse actual startup order, and preserves legacy sorted
order if no explicit list is present. Empty list starts none. No
transport dependencies added to Hardcore.

Port inventory is Linux /proc/net read-only TCP LISTEN and bound UDP,
IPv4/IPv6, protocol + port + local address + service label from common
conventions and OS service database. No socket probing, process
identification or claim that a port not shown is available. Partial or
truncated tables are reported. Snapshot refreshed per action.

Current selected local checkout has no integrated production transport
provider. Existing REST candidates require explicit EXP/REST binding
composition; OSC etc remain unselected. Accordingly the actual menu
permits an empty boot order only in this build; no fictitious selectable
transports or network startup. Generic ordered selection accepts
trusted catalogs when integrated. Standalone installed-instance Expose
configuration entrypoint and targeted config update are still pending;
current separate MenuPanel works from Onboarding. No generic runtime
config writer, no new network listener or AC bypass. Model unchanged.
Two additional native cases: ordered Expose lifecycle and menu/port
inventory; expected TOTAL 266. Owner test execution pending.

## F09.5 / F10.6 — Expose as its own View instance

Owner clarification: Expose tool is a MenuPanel and therefore requires
its own View instance, not a nested selection-dialog loop.
Added system/library/views/expose/view.tmpl, binding the generic
menupanel to #SETUPS:menupanel:expose. Shared ViewSession registers
trusted named instances |ONBOARDING and |EXPOSE. Setup / Expose
activates |EXPOSE; the same terminal host renders the focused panel.
Back at Expose root restores |ONBOARDING and its existing menu
selection/draft. Switching does not recreate or close either View.
Shutdown closes both. No nested curses wrapper or custom Expose menu
renderer. Removed obsolete Expose menu-dialog resource. Port and order
dialogs remain ordinary dialog resources, not View definitions.

ViewSession is an initial in-memory named-instance/navigation mechanism;
not yet a persistent installed-instance registry or global | symbol
resolver. Separate installed-instance Expose launch, runtime config
updates and concrete transport integration remain pending. No new
dependencies or Model changes. Existing Expose test now checks separate
View identity, reopening, return and port/order actions. One additional
ViewSession regression; expected TOTAL 267, owner execution pending.


## Current local CP operation — 2026-12-10 (supersedes earlier conflicting paths and transport notes)

Runtime source baseline: `5b302fcd35b91cbfc574743e3f2cc333d7ce95a7`. Active worklist and machine-readable handover are authoritative for progress. Native suite expected 290; last owner-confirmed 276/276 at requested 973709d. No current owner suite result received. Owner runs tests through CS, not assistant.

```text
<installation-root>/
    config/config.json
    config/exposes.json
    config/<selected-owner>.json
    boot.cs                  # optional
    library/statichtml/      # public static files
        index.html
```

D-020/D-021: ConfigLoader reads canonical system document and selected owner files. Missing config/config.json opens existing interactive onboarding even when exposes.json or obsolete root config.json exists. Present invalid document fails closed. Noninteractive missing system config reports onboarding requirement; missing/invalid selected owner document fails with CONFIG_READ/CONFIG_INVALID and trusted relative filename. Existing exposes.json is retained read-only during onboarding; explicit confirmation publishes new system config last; obsolete root file is not read as fallback. No silent migration or replacement. For an existing installation, the operator may explicitly move its existing system document into config/config.json and move the former expose object into config/exposes.json; remove that object from system document. Retain all other settings. Never overwrite an existing target. Config directory remains protected from the verified generic import.code boundary; broader future FILE/export policy still requires verification.

D-022: static HTML is a selected CP HTTP transport serving library/statichtml as bytes (GET/HEAD, index.html, no directory listing, no dynamic execution or CS ingress). It is not nanoCMS, WebEngine or REST. Selected local host requires config/exposes.json, which can be {"boot_order": []} with no configured transport. Example server deployment:

```json
{
  "static": {"bind_ip": "0.0.0.0", "port": 80},
  "boot_order": [">static:80"]
}
```

The implementation defaults to port 80 and bind 127.0.0.1 when static is declared; bind_ip is independent of instance IP. Current static endpoint accepts IPv4; 0.0.0.0 exposes on all IPv4 interfaces, so choose an explicit interface or firewall as appropriate. Port 80 may require OS bind privilege; do not run the whole runtime as root solely for that reason. Static root must exist as a real directory when started. No listener if static absent, or if boot_order explicitly excludes it; omitted order starts registered selected providers. Config changes require restart for now. With static declared, use actual CS commands:

```text
expose.status
expose.start >static:80
expose.stop >static:80
```

Identity matches configured port. Expose owns status and start time; CP clock supplies UTC. Current report uses identity, endpoint, started_at and status; stopped timestamp cleared. Legacy ls > inventory still exists. Expose.report does not claim arbitrary OS port ownership. OS port inventory is a distinct observation, not service lifecycle authority. Current start/stop does not persist boot order. No AC-enabled static composition or MP transport acceptance; no TLS or production hardening claim. Native regression exists for actual HTTP bytes, boundaries, manual restart and cleanup. Owner result not supplied.

D-023 next: flat system/library/views/{cs,onboarding,expose}.tmpl; expose.tmpl uses exposes Panel for D-019 four columns and CS-backed start/stop. Current installed CS View and onboarding MenuPanel hosts are not yet unified. Do not regress same-session return. D-024: TER Trigger reads STATE, Event reads Trigger, Event starts CS command; CS is the command executor. Preserve existing guarded CS boundary, queued routine semantics, no EXP. Images are deferred and not a normative architecture source.
