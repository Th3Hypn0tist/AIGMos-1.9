# AIGMos 1.9 — session handover 2026-12-05

Read this and development/FOUNDATION_19.md first in a new session.
Active repository Th3Hypn0tist/AIGMos-1.9, branch dev/q-qc-runtime.
Runtime baseline (latest code commit):
0d7c40719af5cc83b469305eb40645ee921e0e18
tree edddfa4b98f5aae197b55108e5386378f6dbe5cf.
This handover commit changes documentation only. Verify branch HEAD
before work; do not assume HEAD equals runtime baseline.

## Owner test gate

Previous owner-confirmed runtime commit
8276991d6023f588fe737d2f68d33955ddbdbc04:
TOTAL 206 | OK 206 | ERROR 0 | 623.753 ms.
Current baseline 0d7c40719af5cc83b469305eb40645ee921e0e18:
TOTAL 214 | OK 214 | ERROR 0 | 896.743 ms.
Owner reported the expected 214-case result on 2026-12-05; F01 native gate passed.
Association is based on the requested test baseline, not a local SHA attestation.
Owner alone runs tests. Do not run tests on assistant side.
    git pull
    python3 development_host.py
    CS> test all
If errors, fix against exact owner output. No live provider, PSQL, IAM/TLS,
actual power-loss or MP device validation claimed. No CW lock.

## Scope

Foundation toward release, full 1.8 parity across valid builds.
No new Q/QC/QT work; existing base mechanisms remain. Q development
continues with KE separately; no KE integration or KE repo edits here.
Five HC mechanisms CS STATE INPUT TER EXPOSE, indivisible TER, MP
compatibility; no external dependencies in AIGMos; external adapters
isolated. CS protected command boundary, AC live authorization.
Build physical pruning, not just disabled config. Main and canonical Model
unchanged. Current pinned specification context in existing handover:
CW_CORE 1.6.0 / CCF 2.6.0 / NodeTypes 1.19.0 / Rules 4.4.0.
Recheck actual Model pins; old attached CCF 2.4.2 / NT 1.15.1 /
Rules 3.11.0 are historical, not validation authority.
Do not declare immutable or LOCKED without actual pinned CW validation.

## Session decisions

- System commands: /system/library/commands/foo/bar.py -> foo.bar.
- User commands: /library/commands/foo/bar.py -> u.foo.bar.
  No user/ prefix, no fallback, recursive, file is concrete command.
- Restore full parser, symbol syntax, command base and old help system.
  Command help short/long, family metadata; no Q-specific expansion.
- Persistence across power loss: restore state and execution progress,
  waiting jobs paused, interrupted job shows last active step.
  Trigger/Event normal boot, not paused. One CS operation resumes all
  recovery-held work; proposed system.resume. No unsafe blind replay.
- Restore REST/OSC/static webserver Expose, View Engine, panels and .tmpl.
- Reuse LMTS/KE MenuPanel, generic menu and dialog. Directory structure
  under /library/setups/menupanel/<use-case>/{menu,dialog}.
  First boot import.code into #SETUPS, explicit reimport via same command,
  CP SQLite persistence; no special importer or separate SSOT.
  Menu leaf label, shortcut, command, order. Main menu 1..9,0.
  Dialog seven JSON types from existing library. See development/MENUPANEL.md.
- Full build includes MenuPanel, setups and onboarding; custom builds
  physically prune. Setup resource and command-reference closure needed.

## F02 inventory started; findings

Current code tree read at runtime baseline above. Historical source:
Th3Hypn0tist/AIGMos pinned 20383e681dd49f3be33070dba41bbcdc4034ef63.
Read actual legacy command surface/help/parser registry and source import.
See development/FOUNDATION_FEATURE_INVENTORY.md. This is first comparison,
not exhaustive inventory or acceptance. Verify latest project discussions
and actual contracts for ambiguous semantics; no redesign by default.

Important newly confirmed implementation mismatch: old import.code
preserves .json suffix and imports text, destructively clears destination.
Required setup leaves are extensionless JSON-valued addresses. Resolve
with common importer, atomic replacement and collision checking, not
another setups importer. Current CP FILE adapter is tagged CP; existing
CP-hosted MP test not proof of actual MP persistence.
Current HC TER supports only once; contract requires CP all modes.
Current parser split only, current registry trusted sealed exact map.
Current basic.py groups commands, not per-command path convention.
Current REST implementation exists, no OSC or full View engine.
No Q changes necessary to start these tasks.

## Next execution

1. DONE: owner test current build increment (214/214).
2. Complete F02 parity evidence using inventory; map latest grammar,
   symbol/assignment/output targets, help, import/export, TER modes,
   view/input/adapter/expose semantics and test evidence.
3. Proceed F03/F04 in coherent increments: parser and command tree,
   selected registration/metadata, source-path exact mapping, safe
   command bindings and native regressions. Use F01 dependency validation
   constraints; avoid unrestricted dynamic imports. Restore old feature
   semantics, not old security weaknesses.
4. F05 help, F06 persistence/recovery, F07 Expose, F08-10 MenuPanel/View/
   onboarding, F11-14 build/dependency/resources/device/live/CW acceptance.
   Work order is planning, not canonical dependency graph.
5. Update development/FOUNDATION_19.md each increment, preserve history.
   Exact source read; commit with regressions; compare expected old HEAD
   when advancing branch; verify resulting HEAD. Report expected native
   count separately from owner-confirmed. Never claim background work.

Current runtime code remains at 0d7c407. F01 owner gate passed;
F02 is active. The parser evidence addendum in FOUNDATION_FEATURE_INVENTORY.md
records further source comparison. No further runtime code modified.

## Owner clarification — $ symbol grammar

Owner clarification 2026-12-05: `# AIGMos 1.9 — session handover 2026-12-05

Read this and development/FOUNDATION_19.md first in a new session.
Active repository Th3Hypn0tist/AIGMos-1.9, branch dev/q-qc-runtime.
Runtime baseline (latest code commit):
0d7c40719af5cc83b469305eb40645ee921e0e18
tree edddfa4b98f5aae197b55108e5386378f6dbe5cf.
This handover commit changes documentation only. Verify branch HEAD
before work; do not assume HEAD equals runtime baseline.

## Owner test gate

Previous owner-confirmed runtime commit
8276991d6023f588fe737d2f68d33955ddbdbc04:
TOTAL 206 | OK 206 | ERROR 0 | 623.753 ms.
Current baseline 0d7c40719af5cc83b469305eb40645ee921e0e18:
TOTAL 214 | OK 214 | ERROR 0 | 896.743 ms.
Owner reported the expected 214-case result on 2026-12-05; F01 native gate passed.
Association is based on the requested test baseline, not a local SHA attestation.
Owner alone runs tests. Do not run tests on assistant side.
    git pull
    python3 development_host.py
    CS> test all
If errors, fix against exact owner output. No live provider, PSQL, IAM/TLS,
actual power-loss or MP device validation claimed. No CW lock.

## Scope

Foundation toward release, full 1.8 parity across valid builds.
No new Q/QC/QT work; existing base mechanisms remain. Q development
continues with KE separately; no KE integration or KE repo edits here.
Five HC mechanisms CS STATE INPUT TER EXPOSE, indivisible TER, MP
compatibility; no external dependencies in AIGMos; external adapters
isolated. CS protected command boundary, AC live authorization.
Build physical pruning, not just disabled config. Main and canonical Model
unchanged. Current pinned specification context in existing handover:
CW_CORE 1.6.0 / CCF 2.6.0 / NodeTypes 1.19.0 / Rules 4.4.0.
Recheck actual Model pins; old attached CCF 2.4.2 / NT 1.15.1 /
Rules 3.11.0 are historical, not validation authority.
Do not declare immutable or LOCKED without actual pinned CW validation.

## Session decisions

- System commands: /system/library/commands/foo/bar.py -> foo.bar.
- User commands: /library/commands/foo/bar.py -> u.foo.bar.
  No user/ prefix, no fallback, recursive, file is concrete command.
- Restore full parser, symbol syntax, command base and old help system.
  Command help short/long, family metadata; no Q-specific expansion.
- Persistence across power loss: restore state and execution progress,
  waiting jobs paused, interrupted job shows last active step.
  Trigger/Event normal boot, not paused. One CS operation resumes all
  recovery-held work; proposed system.resume. No unsafe blind replay.
- Restore REST/OSC/static webserver Expose, View Engine, panels and .tmpl.
- Reuse LMTS/KE MenuPanel, generic menu and dialog. Directory structure
  under /library/setups/menupanel/<use-case>/{menu,dialog}.
  First boot import.code into #SETUPS, explicit reimport via same command,
  CP SQLite persistence; no special importer or separate SSOT.
  Menu leaf label, shortcut, command, order. Main menu 1..9,0.
  Dialog seven JSON types from existing library. See development/MENUPANEL.md.
- Full build includes MenuPanel, setups and onboarding; custom builds
  physically prune. Setup resource and command-reference closure needed.

## F02 inventory started; findings

Current code tree read at runtime baseline above. Historical source:
Th3Hypn0tist/AIGMos pinned 20383e681dd49f3be33070dba41bbcdc4034ef63.
Read actual legacy command surface/help/parser registry and source import.
See development/FOUNDATION_FEATURE_INVENTORY.md. This is first comparison,
not exhaustive inventory or acceptance. Verify latest project discussions
and actual contracts for ambiguous semantics; no redesign by default.

Important newly confirmed implementation mismatch: old import.code
preserves .json suffix and imports text, destructively clears destination.
Required setup leaves are extensionless JSON-valued addresses. Resolve
with common importer, atomic replacement and collision checking, not
another setups importer. Current CP FILE adapter is tagged CP; existing
CP-hosted MP test not proof of actual MP persistence.
Current HC TER supports only once; contract requires CP all modes.
Current parser split only, current registry trusted sealed exact map.
Current basic.py groups commands, not per-command path convention.
Current REST implementation exists, no OSC or full View engine.
No Q changes necessary to start these tasks.

## Next execution

1. DONE: owner test current build increment (214/214).
2. Complete F02 parity evidence using inventory; map latest grammar,
   symbol/assignment/output targets, help, import/export, TER modes,
   view/input/adapter/expose semantics and test evidence.
3. Proceed F03/F04 in coherent increments: parser and command tree,
   selected registration/metadata, source-path exact mapping, safe
   command bindings and native regressions. Use F01 dependency validation
   constraints; avoid unrestricted dynamic imports. Restore old feature
   semantics, not old security weaknesses.
4. F05 help, F06 persistence/recovery, F07 Expose, F08-10 MenuPanel/View/
   onboarding, F11-14 build/dependency/resources/device/live/CW acceptance.
   Work order is planning, not canonical dependency graph.
5. Update development/FOUNDATION_19.md each increment, preserve history.
   Exact source read; commit with regressions; compare expected old HEAD
   when advancing branch; verify resulting HEAD. Report expected native
   count separately from owner-confirmed. Never claim background work.

Current runtime code remains at 0d7c407. F01 owner gate passed;
F02 is active. The parser evidence addendum in FOUNDATION_FEATURE_INVENTORY.md
records further source comparison. No further runtime code modified.

## Owner clarification — $ symbol grammar

 denotes a named KV list. List names
use dot-separated name components; `:` separates the list name from its
key. Owner example: `$system:boot = value` (list `system`, key `boot`,
value `value`). `$system.boot` is a different list name, not a key access.
This is consistent with CLEAN-003's name/key distinction. The previous
blanket prohibition of colon was a misinterpretation and is superseded.
Nested keys, value coercion and other grammar are not decided here.
Runtime and Model unchanged.
