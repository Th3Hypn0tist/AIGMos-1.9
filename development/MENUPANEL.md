# MenuPanel — setup and dialog development notes

Status: UNLOCKED development evidence. 2026-12-05. No CW lock or code
implementation claim. Owner approved the menu structure and seven-type
dialog format in the session.

## Authoritative setup layout

    /library/setups/menupanel/<use-case>/menu/<main>/<sub>/action.json
    /library/setups/menupanel/<use-case>/dialog/<name>.json

    #SETUPS:menupanel:<use-case>:menu:<main>:<sub>:action.json
    #SETUPS:menupanel:<use-case>:dialog:<name>.json

Full build includes all selected-target setup resources and MenuPanel.
Custom builds can physically prune them. First boot imports
/library/setups/ into #SETUPS; explicit reimport uses import.code.
Normal boot restores persisted #SETUPS; CP SQLite storage via STATE.
No separate importer, store, menu tree or application-specific registry.
Example invocation root: #SETUPS:menupanel:onboarding.

Menu leaf JSON:
```json
{"label":"Initialize","shortcut":"i","command":"run &storage.initialize","order":20}
```
Main menu prefixes/shortcuts 1., 2., ... 9., 0. Recursive submenus and
action shortcuts. Exact directory ordering is still open; proposed
order ascending then file identity for leaves. No extra menu leaf fields.
Every command is an ordinary CS line. No implicit permissions.

## Dialog definitions

The following seven examples were accepted as the format direction.
References are resolved by existing CS/STATE mechanisms; fields must
not be evaluated as code. Sample addresses/command names are illustrative,
not registered capabilities. The renderer is not a storage owner.

```json
{"type":"select","title":"Select target","options":["MP","CP"],"selected":0}
```
```json
{"type":"multiselect","title":"Select modules","options":"#BUILD:available:modules","selected":[],"include_all":true,"all_label":"All"}
```
```json
{"type":"preview","title":"Select configuration","options":"#BUILD:configurations","preview":"#BUILD:previews","selected":0}
```
```json
{"type":"integer","title":"Event queue capacity","default":32,"minimum":1,"maximum":999}
```
```json
{"type":"text","title":"Hostname","initial":""}
```
```json
{"type":"directory","title":"Select installation directory","initial":"."}
```
```json
{"type":"progress","title":"Building AIGMos","render_lines":"#BUILD:progress:lines","is_done":"#BUILD:progress:done","poll_ms":200,"cancel":"build.cancel"}
```

Example menu action:
```json
{"label":"Select modules","shortcut":"m","command":"dialog #SETUPS:menupanel:onboarding:dialog:modules.json","order":20}
```
Single dialog command is accepted design direction; exact result binding
and execution ABI remain open. It must use actual active View/Panel
context. Cancel must not overwrite persistent accepted state. Empty
selection differs from cancellation. Existing host returns select/preview
index, multiselect set of indices, integer, string, Path, or None
(progress); normalize non-JSON values at boundary (candidate sorted
integer list/string path). Persistent application selection identity
must not silently shift with reordered options. Progress polling and
cancel use authorized references/CS, not injected Python callbacks.
Existing renderer is blocking; integration with Runner and cooperative
scheduler requires explicit suspend/resume ownership and tests.
No direct protected write through a UI callback. Validate shortcut
collisions and unknown type/fields, missing references, input types,
stale selection, permission changes and no host context.

## Source evidence

KE repository Th3Hypn0tist/KnownledgeEngine commit
a1b0b9b588235dc1eb3963c0cb2c66f57cf749bc, read-only:
lib/aigmos_panel/README.md, source.json, curses_host.py, preview_dialog.py,
path_dialog.py, modals.py, tab_registry.py, shortcut_registry.py, layout.py,
model.py, registry_split_host.py, split_host.py, events.py, __init__.py.
LMTS upstream Th3Hypn0tist/LMTS commit
659921bcbdedd56fc45cdc607dd1cf80c6def0ea.
Reuse existing neutral primitives and renderer. No KE application code.
choose, choose_many, choose_with_preview, input_integer, input_multiline,
choose_directory, progress_dialog were actually inspected. choose_many
has All toggle, Space, Enter, Esc. Current code uses Python 3.10+ and curses;
CP selection only until proven otherwise. Lazy dynamic import in
__init__.py must be reconciled with source build validation.

## Critical import compatibility finding

Historical import.code in Th3Hypn0tist/AIGMos at
20383e681dd49f3be33070dba41bbcdc4034ef63,
system/cs/lib/file_import.py, preserves filename suffixes and imports
file text; clears destination before setting entries. Filename preservation
is owner-confirmed, not a mismatch. JSON decoding/storage semantics remain
open. Restore the common import.code command with collision and safe atomic
replacement validation. Do not invent a parallel setups importer or copy
the destructive non-atomic legacy behavior. Exact generic import policy
and CS syntax must be verified against latest contracts; source-first,
destination-last is historical.

## Owner clarification — import.code (2026-12-05)

Preserve complete filenames, including extensions, when importing a
file tree through import.code. A STATE reference may end in .json, e.g.
#SETUPS:menupanel:onboarding:dialog:modules.json. Dots in the filename
are not separate structured-address segments. Do not strip extensions or
require a special setup import mode. The former extensionless requirement
was a misinterpretation and is superseded. Historical file-text storage is
source evidence; this clarification does not decide JSON decoding/storage
semantics. The general import.code path remains the only setup importer.
Atomicity and replacement safety remain open implementation requirements.

## Onboarding configuration ownership

Owner clarification 2026-12-05: onboarding creates config.json. It must
be possible to provision a new instance before normal BOOT can read the
configuration or initialize persistent #SETUPS. Reuse the generic menu,
dialog and View primitives; do not introduce a separate installation UI
or store. The pre-BOOT trusted resource binding, result/commit semantics
and entry mechanism are open; first normal BOOT still uses import.code
for #SETUPS. No manual-copy installation procedure.

## F10.1 implementation

Generic CP local import.code and explicit atomic_tree STATE capability
implemented; #SETUPS uses its own selected SQLite binding. Text values
retain JSON filename and raw content. MenuPanel/dialog decoding remains
consumer work. Automatic first BOOT and pre-BOOT onboarding not wired yet.
See FOUNDATION_19.md for boundaries and tests.

## F08.1 — reused Panel library and generic MenuPanel projection

Eleven neutral/terminal modules copied from KE at a1b0b9b588235dc1eb3963c0cb2c66f57cf749bc,
LMTS upstream 659921bcbdedd56fc45cdc607dd1cf80c6def0ea, in commit e706ec866325c462dd9a1c1720331e5c66ac30e6.
Provenance per file in system/lib/panel/source.json. Retain original behavior
and add source headers; fix one discovered modal cleanup bug (opened event
subscriber failure could strand ownership). Explicit submodule imports;
no dynamic lazy __init__.py. Host-neutral code does not import curses.
Selected CP library, no external packages or KE/LMTS application imports.
Terminal host code copied but not wired or interactively tested.

MenuPanel projects #SETUPS:menupanel:<use-case>:menu via session-bound
ordinary ls/get CS calls and copied TabRegistry/ViewFrame. Strict four
fields, duplicate key/path/shortcut checks, JSON leaf cannot have children.
No second stored registry. Dispatch full command through same executor;
re-read exact leaf at selection to reject stale data and revoked reads.
No protected state write or implicit grants. Development choices: main
and recursive directory groups ordered by filename and numbered 1..9,0
(max ten folder siblings); leaves below a main group sorted by order then
full file identity, explicit single-token shortcut. Folder and action
shortcuts must not collide. 8192 nodes, depth 64, 64 KiB per definition.
Failed refresh clears transient projection. Non-JSON terminal entries
are not yet rejected as empty groups; full tree schema checks remain open.
MenuPanel not yet bound to terminal host or View Engine; no dialog command,
onboarding creation, automatic setup import or resource files in this slice.
Optional PANEL_CP_ROOTS validates additional library/menu sources, separate
from local CP checkout; base selections exclude them. Full per-renderer
physical pruning and resource provenance remain F11/F12 work.
6 native cases (5 PANEL + 1 BUILD), expected 243; last confirmed 237.
No assistant-side tests, no Model/Q modifications. Next bind seven dialog
formats to reused renderer, then View/onboarding pre-BOOT and first BOOT.

## F08.2 — seven declarative dialog types

Implement host-neutral DialogSession and explicit CursesDialogs adapter using
existing choose, choose_many, preview, integer, multiline, directory and
progress primitives. Selected concrete dialog.py CS command receives a
trusted active-session provider; no global window or implicit permissions.
Only synchronous host contexts without a running cooperative scheduler may
bind this implementation. Not registered in AIGMos.py or normal BOOT yet.
Read and dispatch functions must be bound to the current session by trusted
composition. Definition and dynamic fields read through normal CS; reject
unknown fields, duplicate JSON keys, invalid types, bounds, stale definition
or changed option order and revoked resource reads before accepting results.
Progress callbacks read live CS references and execute cancel via CS; no
injected callbacks from JSON. Nested dialog invocation refused.

Development result choices (UNLOCKED): select/preview return integer index,
multiselect sorted indices, integer/text/directory JSON-compatible scalar,
None for cancelled non-progress dialogs, progress bool for done vs hidden.
No automatic result write or persistence. Preview is a list of line lists
aligned to options. Initial values can be exact references. Options must be
unique nonempty labels. Integer range limited to nonnegative nine-digit
values because reused renderer accepts digits only. Poll 20..60000 ms.
Bounds: 64 KiB definition/text, 4096 options/lines. Runtime scheduler-safe
suspend/resume and durable selection identity remain open; no claim that
interactive curses or actual authorization composition has been tested.
No changes to HC, AC, Q or Model; selected Panel build closure extended.
5 new PANEL cases, expected TOTAL 248. Owner tests only. Next View host
and pre-BOOT onboarding binding, then persistent first-BOOT setup import.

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

## F10.4 acceptance and modal repaint correction

Owner screenshot of actual onboarding Test all shows PASS, exit 0,
TOTAL 258 | OK 258 | ERROR 0 | 2782.802 ms, and the startup dialog returned.
However the closed preview pixels remained underneath the new modal.
F10.4 native suite and actual test/report/return path accepted; visual
cleanup failed. Independent local SHA not attested; associated baseline
dcf4d46e5b35c1b92c3f55ad03e02c52fca6863d.

Fix at reusable Panel primitive layer, not only onboarding: restore the
parent window buffer with touchwin, clearok(True), refresh in finally
for select, multiselect, integer, text, progress and preview. Directory
picker already uses select/text. Normal return, cancellation and exception
all use the same restoration; do not erase parent View content. No changes
to CS/STATE or config behavior. Update copied source provenance. One new
simulated-window regression checks return, cancellation, failure and
preservation of the parent buffer; expected 259. Actual curses repaint
acceptance remains owner pending; no assistant-side test execution.
