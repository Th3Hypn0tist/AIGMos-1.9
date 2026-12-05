# AIGMos 1.9 — Foundation restoration worklist

Status: UNLOCKED development plan, not a canonical contract.
Date: 2026-12-05
Branch: dev/q-qc-runtime
Last owner-verified runtime: 0d7c40719af5cc83b469305eb40645ee921e0e18
Native tests: 214/214, 896.743 ms (owner report 2026-12-05).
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
| F01 | Bounded local source snapshot, ordinary source closure, native isolation regressions | OWNER_TEST_PASS |
| F02 | Historical feature and command inventory against actual current tree and latest contracts | IN_PROGRESS |
| F03 | Full CS parser/symbol grammar, typed args and exact command dispatch | OPEN |
| F04 | Recursive system/user command registration and complete command base | OPEN |
| F05 | Restore recursive command help and existing help resources | OPEN |
| F06 | Generic persistent state, TER execution journal, interrupted step and queue recovery | OPEN |
| F07 | REST parity, OSC, static webserver and other historical Expose inventory/implementation | OPEN |
| F08 | Reuse LMTS/KE standalone panel primitives; MenuPanel menu/dialog structure | DEFINED / implementation OPEN |
| F09 | View engine, panel registry, .tmpl composition and persistent view instances | OPEN |
| F10 | Onboarding System View, first BOOT #SETUPS import and selected setup resources | DEFINED / implementation OPEN |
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
    #SETUPS:menupanel:onboarding:menu:setup:storage:validate

One use-case root contains menu and dialog (singular). The root is
sufficient to instantiate MenuPanel. Each menu leaf is a JSON file
addressed by its stem, not a monolithic JSON tree.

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

Owner clarification 2026-12-05: `# AIGMos 1.9 — Foundation restoration worklist

Status: UNLOCKED development plan, not a canonical contract.
Date: 2026-12-05
Branch: dev/q-qc-runtime
Last owner-verified runtime: 0d7c40719af5cc83b469305eb40645ee921e0e18
Native tests: 214/214, 896.743 ms (owner report 2026-12-05).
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
| F01 | Bounded local source snapshot, ordinary source closure, native isolation regressions | OWNER_TEST_PASS |
| F02 | Historical feature and command inventory against actual current tree and latest contracts | IN_PROGRESS |
| F03 | Full CS parser/symbol grammar, typed args and exact command dispatch | OPEN |
| F04 | Recursive system/user command registration and complete command base | OPEN |
| F05 | Restore recursive command help and existing help resources | OPEN |
| F06 | Generic persistent state, TER execution journal, interrupted step and queue recovery | OPEN |
| F07 | REST parity, OSC, static webserver and other historical Expose inventory/implementation | OPEN |
| F08 | Reuse LMTS/KE standalone panel primitives; MenuPanel menu/dialog structure | DEFINED / implementation OPEN |
| F09 | View engine, panel registry, .tmpl composition and persistent view instances | OPEN |
| F10 | Onboarding System View, first BOOT #SETUPS import and selected setup resources | DEFINED / implementation OPEN |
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
    #SETUPS:menupanel:onboarding:menu:setup:storage:validate

One use-case root contains menu and dialog (singular). The root is
sufficient to instantiate MenuPanel. Each menu leaf is a JSON file
addressed by its stem, not a monolithic JSON tree.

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

 denotes a named KV list. List names
use dot-separated name components; `:` separates the list name from its
key. Owner example: `$system:boot = value` (list `system`, key `boot`,
value `value`). `$system.boot` is a different list name, not a key access.
This is consistent with CLEAN-003's name/key distinction. The previous
blanket prohibition of colon was a misinterpretation and is superseded.
Nested keys, value coercion and other grammar are not decided here.
Runtime and Model unchanged.
