# AIGMos 1.9 — Foundation restoration worklist

Status: UNLOCKED development plan, not a canonical contract.
Date: 2026-12-05
Branch: dev/q-qc-runtime
Last owner-verified runtime: 8276991d6023f588fe737d2f68d33955ddbdbc04
Native tests: 206/206, 623.753 ms.
Next increment: 214 expected; owner execution pending.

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
| F01 | Bounded local source snapshot, ordinary source closure, native isolation regressions | OWNER_TEST_PENDING |
| F02 | Historical feature and command inventory against actual current tree and latest contracts | OPEN |
| F03 | Full CS parser/symbol grammar, typed args and exact command dispatch | OPEN |
| F04 | Recursive system/user command registration and complete command base | OPEN |
| F05 | Restore recursive command help and existing help resources | OPEN |
| F06 | Generic persistent state, TER execution journal, interrupted step and queue recovery | OPEN |
| F07 | REST parity, OSC, static webserver and other historical Expose inventory/implementation | OPEN |
| F08 | Reuse LMTS/KE standalone panel primitives as a generic selectable library | OPEN |
| F09 | View engine, panel registry, .tmpl composition and persistent view instances | OPEN |
| F10 | Onboarding System View using generic panel library and setup mechanisms | OPEN |
| F11 | Full source ownership/dependency audit, external adapter isolation, resource and CS reference validation | OPEN |
| F12 | Complete snapshot, selected target resource closure, physical CodeMarkup pruning | OPEN |
| F13 | Power-loss and adapter durability acceptance, live foundation interfaces and target MP device validation | OPEN |
| F14 | Feature/implementation/test correspondence and pinned official CW validation | OPEN |
| Q | Q/QC/QT enhancements and KE integration | DEFERRED / out of scope |

F01 is the next native owner test gate. F02-F14 are proposed execution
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

Proposed descriptor shape, UNLOCKED, illustrative only:
```json
{
  "id": "onboarding",
  "menus": [
    {"id": "setup", "label": "Setup", "order": 10,
     "panels": ["setup.form", "console"],
     "actions": ["setup.validate", "setup.apply"]}
  ],
  "panels": [
    {"id": "setup.form", "type": "form"},
    {"id": "console", "type": "monitor"}
  ],
  "actions": [
    {"id": "setup.validate", "label": "Validate", "shortcut": ["v"],
     "binding": "setup.validate"},
    {"id": "setup.apply", "label": "Apply", "shortcut": ["a"],
     "binding": "setup.apply"}
  ]
}
```
The binding strings above are illustrative registry IDs, not approved
command names or implicit authority. Menu hierarchy, actions, panel
composition and display metadata should compile into existing registries;
presentation actions and protected CS actions must remain distinct.
A trusted provisioning binding is needed before full BOOT/AC exists;
do not create a second runtime command/authorization path. No code eval,
arbitrary callback loading from definitions or direct protected writes from
UI. Menus, shortcut footer, help and actions derive from the same
descriptor; validate duplicate IDs, missing references and shortcut
collisions. UI state belongs to persistent View instance state after
initialization, not an independent persistent UI truth.
Keep .tmpl layout semantics and panel registry interoperable; do not
replace the old DSL with JSON or freeze exact schema prematurely.
Existing extracted package uses CPython 3.10+ and curses; isolate renderer
as optional CP selection, audit all imports/headers (including current
lazy dynamic import), no mandatory curses or dependency added to HC.
Onboarding should expose existing target/build/profile, storage,
IAM/AC (independent parent/server choices), Expose and validation
mechanisms as applicable, without hardcoding KE or forcing Q selection.
Exact onboarding steps and binding ABI must be sourced from existing
provisioning contracts; example above does not settle them.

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

Expected: TOTAL 214. Actual: pending.
