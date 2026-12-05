# AIGMos 1.9 — Foundation restoration worklist

## Active restoration queue (2026-12-05, v0.2.0)

[FOUNDATION_WORKLIST_v0.2.0.md](FOUNDATION_WORKLIST_v0.2.0.md) is the active 74-task execution and status queue. [BASIC_CAPABILITY_AUDIT_v0.1.0.md](BASIC_CAPABILITY_AUDIT_v0.1.0.md) is evidence, not completion status. New-session handover: [AIGMos-1.9-handover-2026-12-05-v0.2.0.json](AIGMos-1.9-handover-2026-12-05-v0.2.0.json). Begin W00.00 (owner baseline), then W00.01 (protected import gap). Earlier task order/status notes below are historical. No canonical Model changes.


Status: UNLOCKED development plan, not a canonical contract.
Date: 2026-12-05
Branch: dev/q-qc-runtime
Last owner-verified runtime: dcf4d46e5b35c1b92c3f55ad03e02c52fca6863d
Native tests: 258/258, 2782.802 ms (owner screenshot 2026-12-05).
Previous owner runtime: 07e7d72f0b79cf5131b674c28eed29372aab41e3; 257/257, 2657.368 ms.
Previous owner runtime: 93d4ec196fae51702b906a70e9b7707a3cf686da; 256/256, 2647.377 ms.
Previous owner runtime: 5d892a5a0e247ad330a2a1b530cb9e6b3b7dbcf9; 252/252, 2100.724 ms.
Previous owner runtime: 5e0a2d7b1c900e5b44e979a95d73735be6577ced; 248/248, 1985.384 ms.
Previous owner runtime: 4af98f9698e2e0c106717333cbc8f7ae23d8f567; 243/243, 1949.105 ms.
Previous owner runtime: c23c4dbb299ea9290dcbb5865119ae60980f65cf; 237/237, 1868.528 ms.
Previous owner runtime: 7cf450f25b549e33cf035bd0b801c8a34050a23a; 228/228, 936.330 ms.
Previous owner runtime: 8125354936a45a75c7d040e52ab3fc944dfcaafb; 224/224, 911.547 ms.
Previous owner runtime: 74803e3cfc0c38065c7ebe20ec3fe66cdc4aa008; 220/220, 909.633 ms.
Previous owner runtime: 0d7c40719af5cc83b469305eb40645ee921e0e18; 214/214, 896.743 ms.
Previous baseline: 8276991d6023f588fe737d2f68d33955ddbdbc04; 206/206, 623.753 ms.

## Scope and owner decisions

Restore prior functionality across the union of selected 1.9 builds.
Feature pruning occurs at build time, not by deleting supported features
from the full source system. Preserve existing Q/QC/QT and associated
mechanisms; Q-system enhancement follows KE needs separately. No Q-specific
view expansion, KE integration or KE repository changes in this work.
Five HC mechanisms only: CS, STATE, INPUT, TER, EXPOSE. HC stays MP-compatible.
No external package dependencies in AIGMos; adapter dependencies explicitly
isolated. Source headers are direct-dependency SSOT. CS is the protected
execution boundary; AC owns live authorization. Model remains UNLOCKED.

## Active work order

| ID | Workstream | State |
| --- | --- | --- |
| F00 | AIGMos.py selected local CP runtime and real console | OWNER_TEST_PASS / interactive onboarding acceptance pending |
| F01 | Bounded local source snapshot, ordinary source closure, native isolation regressions | OWNER_TEST_PASS |
| F02 | Historical feature and command inventory against actual current tree and latest contracts | IN_PROGRESS |
| F03 | Full CS parser/symbol grammar, typed args and exact command dispatch | IN_PROGRESS / F03.1–2 OWNER_TEST_PASS |
| F04 | Recursive system/user command registration and complete command base | IN_PROGRESS / F04.1–2 OWNER_TEST_PASS |
| F05 | Restore recursive command help and existing help resources | IN_PROGRESS / local help subset |
| F06 | Generic persistent state, TER execution journal, interrupted step and queue recovery | OPEN |
| F07 | REST parity, OSC, static webserver and other historical Expose inventory/implementation | IN_PROGRESS / F07.1 ordered lifecycle and port inventory |
| F08 | Reuse LMTS/KE standalone panel primitives; MenuPanel menu/dialog structure | IN_PROGRESS / F08.1–2 OWNER_TEST_PASS |
| F09 | View engine, panel registry, .tmpl composition and persistent view instances | IN_PROGRESS / F09.5 OWNER_TEST_PENDING |
| F10 | Onboarding System View, config.json creation, first BOOT #SETUPS import and selected setup resources | IN_PROGRESS / F10.6 Expose View; OWNER_TEST_PENDING |
| F11 | Full source ownership/dependency audit, external adapter isolation, resource and CS reference validation | OPEN |
| F12 | Complete snapshot, selected target resource closure, physical CodeMarkup pruning | OPEN |
| F13 | Power-loss and adapter durability acceptance, live foundation interfaces and target MP device validation | OPEN |
| F14 | Feature/implementation/test correspondence and pinned official CW validation | OPEN |
| Q | Q/QC/QT enhancements and KE integration | DEFERRED / out of scope |

F01 native owner test gate passed; F02 is the active workstream. F02-F14 are proposed execution
order, not a canonical dependency graph. Complete one coherent increment
at a time. Full feature inventory is a prerequisite for release, and must
record gaps rather than assume that historical code is the latest contract.
Do not reset or discard the prior Q/AC foundation work.

## CS command paths — owner-confirmed

System root: /system/library/commands/
User root: /library/commands/ (installation-relative root, no user/ prefix).

    foo       -> /system/library/commands/foo.py
    foo.bar   -> /system/library/commands/foo/bar.py
    u.foo     -> /library/commands/foo.py
    u.foo.bar -> /library/commands/foo/bar.py

Dot separates path segments recursively. u. is a reserved user namespace,
not a principal or permission. Same parser and registration contract.
Directories are command families; a sibling executable .py may coexist.
A namespace is not itself executable unless a concrete command is defined.
No parent-name fallback, path traversal, cross-namespace shadowing or
execution authority from file existence. Build-selected discovery/indexing
must reconcile with the static dependency validator; do not introduce
unrestricted dynamic imports. Exact command names and help metadata must
be derived from the same selected command tree. Restore prior short/long
help and family help; check the latest historical decisions before choosing
the metadata serialization. Do not copy old parser fallback behavior.

Historical pinned source: Th3Hypn0tist/AIGMos at
20383e681dd49f3be33070dba41bbcdc4034ef63.
References: system/cs/parser.py, system/cs/command_registry.py,
system/cs/commands/, docs/contracts/HELP_AUDIT_v40.md,
system/library/help/, system/library/layout/, system/layout/.
Current parser is only a head/argument splitter; existing basic.py groups
a small subset of commands. Current tree already has REST implementations;
OSC implementation and complete View engine are absent.
Historical code is restoration evidence, not permission to override current
HC/AC/MP or pinned Model constraints.

## Persistence and crash recovery — owner-confirmed behavior

System-wide persistence, not shutdown-only saving. Restore the last
durably committed definitions, configuration, state, bindings, views,
panel configuration, completed outcomes and execution progress. Volatile
execution contexts, open connections and in-flight calls do not survive.
After restart, waiting executions remain recorded but paused; interrupted
execution retains the exact last recorded active step and completed steps.
Trigger and Event definitions are restored and operate normally; no
automatic pause of Trigger or Event, no global RECOVERY-only runtime mode.
Normal INPUT, CS, STATE and EXPOSE boot proceeds.

Provide one CS operation to resume all recovery-held executions together.
Candidate name system.resume (not yet confirmed as final). Preserve
intentional pre-existing pauses. Resume must use normal live authority and
resource checks, not replay arbitrary persisted authority. Distinguish an
interrupted step from a completed one: never silently assume a partially
executed external effect did not happen. Exact retry/skip/reconciliation
policy, status names, journal atomicity, handling of new work alongside
recovered paused queues, and time/trigger restoration details must be
resolved against existing contracts before implementation. Q modifications
remain deferred; journal/recovery work is general runtime work.
Explicitly volatile MEM adapter is not power-loss durable; its role and
persistent backing requirements must be reconciled, not claimed durable.
Test actual power-loss boundaries separately from clean shutdown.

## Generic Panel library and onboarding — owner-confirmed direction

Reuse the existing standalone extraction rather than reinvent the UX.
Read-only source: Th3Hypn0tist/KnownledgeEngine at
a1b0b9b588235dc1eb3963c0cb2c66f57cf749bc, lib/aigmos_panel/.
README.md and source.json trace LMTS origin at
659921bcbdedd56fc45cdc607dd1cf80c6def0ea.
Existing primitives: TabDefinition/TabRegistry (recursive menus),
ShortcutDefinition/ShortcutRegistry (scope-aware actions/key sequences),
LayoutPane, ViewFrame/ViewItem, UIEventBus, ModalManager, selectable
RegistrySplitCursesViewHost, directory/preview dialogs.
Reuse their behavior; no LMTS/KE application code or runtime dependency.
Panel is reusable UI building block; View composes Panels. A generic
declarative menu/action/panel definition is required so onboarding,
build tool and later mechanisms are consumers of one library.
No Q-specific view work at this point.

### Owner-approved MenuPanel setup format (2026-12-05)

The previous monolithic descriptor proposal is superseded. The directory
tree is the menu hierarchy, not a separate menu registry/SSOT.

    /library/setups/menupanel/onboarding/menu/setup/storage/validate.json
    /library/setups/menupanel/onboarding/dialog/modules.json

First BOOT imports /library/setups/ into #SETUPS with the general
import.code mechanism. Later explicit reimport also uses import.code.
Normal boot restores existing persisted data; no specialized setups importer.
CP full build stores #SETUPS through STATE in SQLite. MenuPanel never
knows the storage backend. FILE on MP is a candidate only if selected and
supported by the actual target implementation. Full builds include these
features/resources; custom builds can physically omit them.

    #SETUPS:menupanel:onboarding
    #SETUPS:menupanel:onboarding:menu
    #SETUPS:menupanel:onboarding:dialog
    #SETUPS:menupanel:onboarding:menu:setup:storage:validate.json

One use-case root contains menu and dialog (singular). The root is
sufficient to instantiate MenuPanel. Each menu leaf is a JSON file
addressed by its full filename, including .json, not a monolithic JSON tree.

validate.json:
```json
{"label":"Validate","shortcut":"v","command":"setup.storage.validate","order":10}
```

Four fields: label, shortcut, command (entire CS line, including e.g.
run &routine), order (integer). Main menu uses number prefixes 1..9,0,
also acting as shortcuts; subactions use declared shortcut. Menu projects
the STATE hierarchy recursively and dispatches CS without interpreting
the command semantics. Generated indices are projections only. Candidate
leaf ordering: ascending order, stable filename tie break. Exact top-level
folder ordering/labels and collision behavior still need verification.

Dialog JSON format approved in principle directly from KE's existing
function signatures; see development/MENUPANEL.md for all seven examples,
bindings, proven source references and open adapter details. Menu and
dialog are independently reusable mechanisms. Dialog accepts static
values or references resolved by normal AIGMos mechanisms, no eval or
callback loading. Candidate single CS entry: dialog <#dialog-definition>.
Menu invokes it exactly like any other CS command. A routine can invoke it
without a menu. Active host/session binding is required; no global terminal
ownership or blocking the cooperative scheduler.

Maintain .tmpl View compositions and Panel identity. The optional CP
curses renderer and neutral data model must not introduce HC dependencies.
No new Q features. Pre-BOOT onboarding/provisioning uses an explicit
trusted narrow binding, never an alternate protected runtime path.
Build validation must include selected setup resource closure, menu
command/runner/dialog references and removal of exclusive resources/hooks.

## F01 increment evidence and limits

Prepared snapshot scans system/ files with bounded byte reads, SHA256
inventory, pinned header parsing, explicit ownership and whole-owner
closure, validates static imports and emits selected source bytes plus
report. Retains unmapped sources and malformed headers as findings.
Native cases exercise actual minimum BOOT/HC/basic commands/MEM closure
on CP host with explicit MP selection also tested on CP host; CP FILE
selection is rejected for MP. No external dependencies added.
Test-only mapping BOOT includes config/scheduler; BASIC and adapter
categories are provisional and not Model authority. No validator policy
weakened. Source-root scope is incomplete (user/library/config/resources
outside system/ are not captured), report trusted, no CodeMarkup transform,
no complete production installation, no proof of actual MP support or
physical removal of conditional BOOT hooks. Full mapping, psycopg
classification, external imports and resource/command references remain
open. Native test execution is owner-only.

Run:
    git pull
    python3 development_host.py
    CS> test all

Expected: TOTAL 214. Owner-reported actual:
    TOTAL 214 | OK 214 | ERROR 0 | 896.743 ms
Associated with the requested runtime baseline; no independent local checkout attestation.

## Session continuation

See development/AIGMos-1.9-handover-2026-12-05.md for exact current
baseline, sources, inventory findings and next implementation steps.
F01 native owner test passed. F02 source comparison continues; inventory
is not complete. See FOUNDATION_FEATURE_INVENTORY.md for parser evidence.
This update changes documentation only.

## Owner clarification — $ symbol grammar

Owner clarification 2026-12-05: `$` denotes a named KV list. List names
use dot-separated name components; `:` separates the list name from its
key. Owner example: `$system:boot = value` (list `system`, key `boot`,
value `value`). `$system.boot` is a different list name, not a key access.
This is consistent with CLEAN-003's name/key distinction. The previous
blanket prohibition of colon was a misinterpretation and is superseded.
Nested keys, value coercion and other grammar are not decided here.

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

## F03.1 — opt-in argument tokenizer

F02 remains IN_PROGRESS; begin the unambiguous parser slice without
waiting for unresolved feature details. Read legacy parser/command_args
and current HC.CS, BOOT, basic commands, AC boundary and native fixtures.
Add a pure MP-compatible argument tokenizer in existing parser.py, no
new dependencies or imports in HC. Legacy POSIX shlex quoting/escape
semantics for supported single-line input, optional argument counts;
no shell execution, comments, symbol expansion or evaluation. Preserve
parse_line and the raw handler ABI. Selected basic single-argument
commands opt in (get, delete, ls, run.start/stop/flush, event.emit).
Set/state.eq, CW JSON tails, Q and other raw handlers are unchanged.
No change to the dispatcher, sealed registry, effect classification,
resource authorization, TER admission or Model. Native regressions:
5 CS cases plus 1 BOOT case (quotes, escapes, literal symbols/filenames,
arity, malformed input, raw payload compatibility, actual basic command
read/list/delete and rejection before mutation). Expected TOTAL 220;
actual pending owner execution. No assistant-side tests executed.
Compatibility decision: unquoted backslash in opted-in argv is an
escape, consistent with the legacy shlex behavior. Literal backslashes
require quoting/escaping; not a new symbol grammar restriction. Full
symbol/assignment grammar, raw-tail argument bindings, path convention,
help and registry composition remain open.

### F03.1 owner test correction

Owner reported BOOT.basic_quoted_arguments failing with BOOT_BACKEND
(Basic binding does not match selected backend). CP defaults to SQLite
unless state.backend is explicitly selected. The new MEM test fixture
omitted explicit=True; correct the fixture, not BOOT or runtime policy.
No test cases added or removed. Expected TOTAL 220, owner retest pending.
Last confirmed full pass remains 214. No assistant-side test execution.

## F03.1 owner acceptance

Owner report 2026-12-05: TOTAL 220 | OK 220 | ERROR 0 | 909.633 ms.
Associated with requested corrected baseline 74803e3cfc0c38065c7ebe20ec3fe66cdc4aa008.
F03.1 native owner gate passed; no independent local SHA attestation.

## F03.2 — direct STATE assignment, bounded slice

Restore `$system:boot = value` and `#...:entry.json = value` via the
existing selected `set` command, not a second dispatcher or separate
permission. parse_line canonicalizes direct $/# assignment before exact
registry resolution; BOOT admission uses the same parser. The `set`
handler accepts the normalized address + `=` + RHS form as well as its
existing JSON form. This explicit equivalence is a development decision
for the bounded slice. No effect or AC rule changes; guarded STATE checks
both source read and destination write, restricted execution denies set.
Legacy RHS behavior: unquoted literal text remains text, paired outer
quotes removed, exact $/# reference copies the existing typed non-null
entry. Empty literal accepted. The explicit `set address JSON` retains
its typed JSON behavior. Unsupported recognized symbol references fail;
no implicit execution, branch materialization or other symbol roots
implemented here. Legacy spelling uses ASCII alphanumeric/dot/underscore
segments separated by colon; this is for assignment recognition only,
not a global STATE grammar change. Existing multi-colon keys unchanged.
F03.2 does not settle null reference semantics beyond legacy non-null
behavior, interpolation, full symbol grammar, other owners' assignments
or direct execution. No new dependencies, no Q or Model changes.
Four new cases (2 CS, 1 BOOT, 1 AC); expected TOTAL 224, actual pending.
No assistant-side test execution.

## F03.2 owner acceptance

Owner report 2026-12-05: TOTAL 224 | OK 224 | ERROR 0 | 911.547 ms.
Associated with requested baseline 8125354936a45a75c7d040e52ab3fc944dfcaafb.
F03.2 native gate passed. No independent local SHA attestation.

## F04.1 — concrete basic command files and selected path binding

Begin F04 in parallel with remaining F02/F03. Restore the owner-confirmed
recursive source-path convention. Pure HC mapping derives exact command
identity from /system/library/commands/...py or /library/commands/...py;
user commands receive u. prefix. No file discovery or imports in registry.
Trusted register_source binds a supplied handler, stores source metadata,
keeps exact duplicate detection, seal and existing effect/redaction ABI.
System u namespace reserved, traversal/empty/dotted path components and
__init__.py rejected. Development choice: ASCII Python identifier path
components for static imports; no global restriction on prior registry
names. Explicit selected source paths are trusted inputs, not verified by
filesystem at this boundary. Existing register remains for legacy owners.

Move all nine BASIC handlers to their concrete recursive files. Existing
basic.py is a transitional non-executable composition only, using static
imports and the shared argument helpers. Current public command names,
effects, predicate declarations, guarded STATE and TER callbacks preserved.
No Q/AC/Model changes. No new dependencies. Build test ownership includes
all new concrete files under the existing provisional BASIC owner, preserving
static closure and existing test probes; per-command physical pruning and
full installation manifest remain F11/F12 work. User-path binding tested
with trusted fixture handlers, not actual file discovery/import; selected
user source loading and full command migration remain open. No help format
invented. F03 remaining symbol semantics and F02 remain active.
Four additional native cases (3 CS, 1 BOOT), expected TOTAL 228. Owner
must execute tests; no assistant-side runs.

## F04.1 owner acceptance

Owner report 2026-12-05: TOTAL 228 | OK 228 | ERROR 0 | 936.330 ms.
Associated with requested baseline 7cf450f25b549e33cf035bd0b801c8a34050a23a.
F04.1 native owner gate passed; no independent local SHA attestation.

## F04.2 — selected CW, management and developer command paths

Migrate cw.revision/entity/property/list/apply and ac.grant/revoke,
iam.memberships.set to concrete command files and register_source.
The existing developer test.py also uses register_source. Preserve all
existing handler effects, capability checks, command names, field schemas,
mutation authority and IAM/AC enforcement. CW shared JSON/selected-mount
handler remains in the family composition cw/__init__.py (not executable);
remove cw.py to avoid Python package/file ambiguity, preserving the existing
import of register. CW concrete files declare operation/field selection.
AC grant/revoke share existing management parser/authorization helper;
IAM membership handler moved without changing behavior. security.py stays
a transitional non-executable composition. No changes to HC, AC Core, Q,
Model or existing command semantics. No new external dependencies.
No automatic discovery, physical per-command pruning, full user loading
or help work claimed. Special ac.activate still owned by AccessBoundary,
not migrated; Q command paths intentionally deferred. Existing provisional
BASIC build closure unchanged; full CP CW/security ownership mapping still
open for F11. Two additional native regressions (CW and AC source paths,
exact family non-execution and effects); expected TOTAL 230. Existing native
CW/security and development host tests exercise the migrated handlers.
Actual pending owner execution; no assistant-side tests run.

## F00 — actual selected local runtime entrypoint (prioritized)

Owner requested the real AIGMos.py before the remaining restoration work.
Add root AIGMos.py, a POSIX CP checkout host using actual Boot, SQLite,
mandatory MEM adapter, shared BASIC registry and cooperative Scheduler.
No test fixtures imported. Provide development/config.local.json.example
and development/LOCAL_RUNTIME.md; do not generate or overwrite config.json.
Installation root selectable; SQLite relative paths resolve against it.
Explicit local operator selection only, no AC provider, DWH, network or Q.
Active AC remains fail-closed in BOOT. Reject unselected root features;
no silent downgrade. Persist ordinary STATE via SQLite; $MEM stays volatile.
TER definitions explicitly empty in this profile, not a persistence/recovery
implementation. Optional boot.cs uses existing BOOT; all HC mechanisms
instantiated and scheduler stepped while waiting for input. POSIX CP
host uses select/os.read, UTF-8, 65,536-byte line bound, 10 ms idle poll.

Promote existing provisional F01 ownership mapping into shared
system/lib/build/local_profile.py; include selected SQLite source for CP.
Existing source header validator used before opening adapters; no weaker
validator policy or unconditional true gate. Launcher and build helper
outside validated runtime closure, no full artifact or resource validation.
No external dependencies. No changes to Model, Q, existing HC or AC.
Three new process-level native cases (restart with SQLite and volatile MEM,
fail-closed configuration, command failure and continued independent CS).
F04.2's two new tests remain owner-pending; 228 confirmed, expected 233.
No assistant-side test execution. See LOCAL_RUNTIME.md for exact commands.
F00 is a worklist label, not a canonical dependency or new runtime layer.

## Owner clarification — configuration provisioning (2026-12-05)

The onboarding tool owns creation of config.json. The owner encountered
CONFIG_READ when starting the newly added AIGMos.py before provisioning.
The example configuration is development/test evidence, not an operator
installation step. Supersede previous manual-copy startup instructions.
Do not add silent default creation or fallback to ConfigLoader or normal
BOOT. Preserve fail-closed handling of absent, unreadable and malformed
configuration and do not overwrite existing configuration on startup.

Prioritize the already-defined F08/F09/F10 onboarding path immediately
for first-install usability: reusable Panel/MenuPanel and View host,
selected pre-BOOT onboarding System View, explicit trusted configuration
provisioning with validation against selected target/modules, then normal
BOOT reads config.json. The existing JSON menu/dialog resource format
and CS dispatch model remain in force. Pre-BOOT must not depend on an
already initialized persistent #SETUPS or become a second runtime or
unrestricted privileged command surface. First normal BOOT imports
/library/setups/ via the common import.code, retaining filenames including
.json. No separate persistent setup store or special importer.

Pre-BOOT resource access and result binding, precise creation/commit and
cancellation semantics, UI entry mechanism, missing-versus-invalid config
handling and physical inclusion of onboarding need implementation design
and tests. Do not interpret the missing file as consent to replace a
malformed or existing file. These are open implementation details, not
new locked contracts. F00 launcher code unchanged; new-instance acceptance
blocked by missing onboarding. F04.2/F00 native tests remain pending;
last confirmed 228, expected current suite 233. No tests run here.

## F10.1 — generic import.code and atomic selected tree storage

Restore source-first/destination-last `import.code <source> <#target>`
from the pinned 1.8 file_import.py and import_code.py. Full filenames,
including .json, are preserved; colon projects directories. Raw UTF-8
text (including JSON text), not automatically decoded or executed.
Literal path or exact $/# source reference. CP local selection only;
source must be beneath the explicit installation root. Legacy default
ignore patterns retained; custom ignore rules, other source roots and
protected deployments remain open. No empty-tree destructive import,
symlinks, nonregular files, ambiguous path components or traversal.
Bounded collection before mutation: 16 MiB per file, 64 MiB total,
8192 entries and depth 64. ASCII legacy symbol-compatible segments.
Trusted local source tree must not be concurrently modified; no claim of
hostile filesystem race resistance.

STATE routes through the explicitly selected atomic_tree adapter profile,
rejects nested declared mounts and relative key collisions. MEM stages
before publishing; SQLite uses a single transaction with exact colon
boundary. No fallback to per-entry mutation; no new AC/DWH facade access.
Local example/test configuration explicitly binds #SETUPS to dedicated
setups.sqlite, with structured STATE selected. Basic and setup SQLite
physical paths may not alias. Existing simple local config remains valid
without #SETUPS and has no import.code registration. No automatic config
generation or first-BOOT import yet. First-boot provisioning remains F10.
The concrete command file follows /system/library/commands/import/code.py.
Python's import keyword necessitates an explicit literal module load in
the trusted CP checkout launcher, outside current validated host scope;
no user-derived import, no validator exception added. Build source closure
includes the concrete CP file. Generated/static binding for keyword paths,
full host validation and protected import authorization remain open.

4 new cases: HC.STATE.atomic_tree, SQLITE.atomic_tree_rollback,
BUILD.local_import_code and BUILD.local_import_rejects. Previous expected
233, new expected 237; last owner-confirmed 228. Owner tests only.
No Model or Q changes. Next F08/F09 generic Panel/MenuPanel/Dialog/View,
then onboarding pre-BOOT and first normal BOOT setup import.

## F00/F04.2/F10.1 owner acceptance

Owner report 2026-12-05: TOTAL 237 | OK 237 | ERROR 0 | 1868.528 ms.
Associated with requested baseline c23c4dbb299ea9290dcbb5865119ae60980f65cf.
Native suite gate passed, including F00 subprocess runtime and F10.1
import tests plus F04.2 migration. No independent local SHA attestation.
First unprovisioned interactive startup remains blocked by onboarding.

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

## F08.1 owner acceptance

Owner report 2026-12-05: TOTAL 243 | OK 243 | ERROR 0 | 1949.105 ms.
Associated with requested baseline 4af98f9698e2e0c106717333cbc8f7ae23d8f567.
Native Panel/MenuPanel and optional build closure gate passed; no independent local SHA attestation.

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

## F08.2 owner acceptance

Owner report 2026-12-05: TOTAL 248 | OK 248 | ERROR 0 | 1985.384 ms.
Associated with requested baseline 5e0a2d7b1c900e5b44e979a95d73735be6577ced.
Native dialog gate passed; no independent local SHA attestation.

## F09.1 — selected View composition and synchronous menu host

Read pinned legacy system/layout/parser.py, definitions.py, loader.py and
help.tmpl/cs.tmpl at 20383e681. Preserve .tmpl layout/row/cell and legacy
open-only panel tags, quoted/unquoted attributes. New bounded vertical-row
subset only: one panel per row, optional single cell, max nine panels,
64 KiB template. Unsupported multi-cell/nested/mixed content fails closed.
No new .view format. Legacy Help template syntax tested, not its Q behavior.
Selected sealed PanelRegistry accepts only trusted factories. ViewEngine
resolves all types before constructing instances, supports repeated panel
types with distinct instance IDs, focus, ViewFrame/LayoutPane projection,
cleanup on failure and close. No automatic discovery or persistence yet.
Synchronous menu host reuses existing CursesViewHost.choose and CursesDialogs,
selected through a trusted host binding; no second renderer engine or
runtime scheduler. Only pre-BOOT synchronous use intended. No automatic
registration or launch yet, and no interactive curses validation.
Menu host currently uses one focused MenuPanel; complete multi-panel
renderer/layout/focus binding, general .tmpl resolver and legacy panel
migration remain F09. Provisional factory ABI, not canonical manifest.
Separate VIEW_CP_ROOTS extends selected Panel closure; base runtime unchanged.
4 new native cases (3 VIEW under panel + 1 BUILD), expected 252.
No assistant-side test execution or Model/Q changes. Next F10.2 actual
onboarding resources, pre-BOOT configuration creation and first setup import.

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

## F09.2 greeting alignment correction

Owner screenshot confirms interactive splash reached; ASCII glyphs distorted
because each line was independently centered. Center original 1.8 art as a
single block using its maximum cell width and identical x coordinate on
all seven rows. Preserve leading whitespace; center tagline and continue
prompt separately. Extend existing splash regression to check exact art and
common origin. Test count unchanged (expected 262). Interactive repaint and
native suite acceptance still pending. No runtime or Model changes.

## F09.3 — restore recursive layout geometry rather than fixed CS rows

Owner noted the new View was far from 1.8. Inspected pinned legacy
parser.py, definitions.py, render.py, module_api.py, border/payload and
instance/binding/persistence surfaces. Replace the initial flattened
vertical parser with a bounded recursive layout/row/cell tree (including
implicit cells, direct text, nested rows, percentages h/w). Adapt the
1.8 minimum/scalable measurement and percentage allocation algorithms.
View.layout(width,height) returns renderer-independent placements.
Trusted panel factories still resolve all types before instantiation;
no dynamic imports or authority from templates. Preserve existing
parse_template flat projection for callers. Bounds 128 panels, 512
nodes, depth 32, viewport up to 8192 cells per axis. Explicit malformed
percentages and mixed direct/explicit cell content rejected.

CS host no longer assumes three fixed rectangles: consume View.layout
placements, respect per-panel border/align/flow, and compute input
cursor within the editor rectangle. Template may reorder or nest the
selected panel types; one editor per session remains required. Panel
measurement provides (minimum_height, scalable_y), with border added
by layout engine. CS label centering specified in .tmpl, not screen
geometry. Actual renderer still selected CP terminal; text wrapping,
width-sensitive text measurement, persistent view handles/bindings,
general per-panel input focus and legacy Q/list panels remain open.
This is geometry parity work, not a claim of full 1.8 engine parity.
One new regression covering nested percentage allocation, resize and
fixed-height rows, plus updated parser acceptance. Expected TOTAL 263
(258 confirmed; previous four new cases and this one pending).
No assistant-side execution, no Model/HC/Q changes.

## F09.4 — owner-provided 1.8 View corpus

Ten actual owner templates (xx, coder, cs, dblw, help, q, qcs, qcue,
qmon, qq) retained as test fixtures under tests/fixtures/views/1.8/.
Insignificant whitespace/line endings may be normalized; tags, content
and attributes preserved. Do not install these as active runtime Views.
Use them as the backward-compatibility regression corpus. qmon is the
strongest geometry case: three columns, nested rows, mixed fixed and
scalable panels, and h=5 in an inner row. xx requires two separate CS
instances. qcue.tmpl contains a literal text row, not a qcue panel.

Tests compose with geometry-only stand-ins for every referenced panel,
verify panel identity and attribute preservation, nonoverlapping coverage
at two sizes, nested row percentage, separate editor instances, and
literal text. They do not execute Q or resolve external View references.
Actual selected registry must reject an unselected panel type.

Correct nested h allocation relative to containing cell; previously the
recursive planner ignored nested h even though it parsed the attribute.
This interprets the owner's nested h=5 as an actual requested percentage
(legacy 1.8 render.py also used min/scalable allocation inside cells,
so do not claim identical legacy behavior). Top-level behavior unchanged.

Remaining gaps evidenced by corpus: directional border W/WS/WE is present
in templates but not interpreted by current renderer; legacy pinned
border_enabled also only recognizes boolean full borders. Need confirm
directional semantics before locking. Multiple independent real CS panels,
literal label input, local and cross-View handles (|, |:q, |Q:q,
|CODER:code, |HELP:q), target/qtarget routing, Q role/alias admission,
queue/monitor panels, persisted View instances and switching are not
complete. Separate generic renderer and panel contracts from CS host
before enabling these templates in normal runtime. No Model/HC/Q changes.

One new native geometry corpus case: expected 264, last owner-confirmed
258. No assistant-side test execution or interactive acceptance claim.

## Primary View acceptance target — owner clarification

qmon.tmpl is the primary integration View, projecting three independent
chat Views: Q, CODER and HELP. All three expose their chat Panel as q.
Current target bindings: |Q:q, |CODER:q, |HELP:q.
CODER is a chat at this stage, not a separate code-editor Panel.
For the 1.9 target, coder.tmpl uses q id="q" and cs qtarget="|:q";
qmon.tmpl uses target="|CODER:q". Preserve the original uploaded 1.8
templates as historical regression fixtures, including |CODER:code.
No special-case renderer or new Panel type for CODER. QMON projects
existing instances without creating new bots. Runtime implementation
and acceptance remain open. Documentation clarification only.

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

## F02 — Basic capability audit v0.1.0 (2026-12-05)

See [BASIC_CAPABILITY_AUDIT_v0.1.0.md](BASIC_CAPABILITY_AUDIT_v0.1.0.md), pinned to b1cc617. 58 capability rows and 35 legacy command entries compared, nine concrete findings. 4 PRESENT (source evidence only), 29 PARTIAL, 21 MISSING, 3 NOT_SELECTED, 1 UNVERIFIED. Existing 1.8 implementation is migration input, not a reason to invent replacements. P0 includes protected import gap, & and runtime symbol ownership, real TER definition/admission, generic View session, actual Expose providers and full selected artifact closure. Audit-only commit; no code or Model edits. Current expected 267 native tests remain unverified; last owner-confirmed 258. F02 remains IN_PROGRESS pending full command/contract/test correspondence. Proposed sequence in audit, not a new locked contract.

Owner /help screenshot supplement recorded in BASIC_CAPABILITY_AUDIT_v0.1.0.md. Combined evidence 48 distinct command/family labels; exact screenshot revision and full subcommand inventory still open. Includes eval/math/import.table/trig.reset/DMX/OSC/USER/package/web and explicit get output target. Audit only.
