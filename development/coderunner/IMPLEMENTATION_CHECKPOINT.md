# Legacy removal — implementation checkpoint (2026-12-27)

Scoped audit CLOSED: f4796c406273e1d9287e6035e2aa3f3ca38ca21f. Integrated worklist B1–B8 remains authoritative.

## Implemented preparatory slices
- 3f84c7592ef9438eb9e5d63b4e9e5ed5d021c994: local BOT `q.send` exact /clear; queue metadata captures history owner at admission and validates it again at start. Enumerate existing active/waiting Q jobs by target across aliases, reuse cancellation/fence, clear with existing selected human CS set. Existing concurrent drain semantics retained; clear returns synchronous outcome rather than a pending job. SITE send recognizes that result and invalidates matching job/context projections. Native regression source includes shared history, cancelled waiting job, active provider reply fence, empty clear and sibling isolation. No protected/AC-active chat clear claimed: current selected BOT composition is AC-free.
- Move common TOOL/reply/bind fixtures to test_shared_tool.py. Native Q cases now cover former QT deferred symbol input, tool dispatch audit, budget reduction, empty vs missing grant, invalid/unknown/revoked/duplicate calls, round-limit final request and exhaustion with unchanged history on failure. Existing shared typed QC assertions remain unchanged. QT positive suite is still temporarily retained until coordinated removal; cancel and concurrent no longer import it.
- Python AST parse only for changed sources; **no runtime tests executed**. No package edits, no backup delta. No locked contract modification.

## Remaining implementation, not accepted
B1/B2/B4: BOT-only SQLite provisioning, explicit offline migration and removal of BOOT/#CHAT/unmounted/static legacy routes; canonical install/development exposure and legacy fixtures. B3: remove QT registration/configuration/queue/worker route as part of coordinated activation, reference delta, preserve common loop and structured QC. B5: complete BOT-only projections, actual protected admission where selected, verify browser send/clear while pending and alternate routes. B6: move fixture stores to canonical BOT and retire QT test suite and registry metadata, actual QT rejection, rebind/clear failure and cross-alias cases. B7/B8 source review, owner acceptance and applicable backups. No partial activation of the QT applicability delta; the above preparation is not the final legacy-removal OneShot.

## 2026-12-27 — B1 offline migration slice

Runtime/source commit 6c5b49f51b4dc6b3e2aedcd7d611bb639c8f1a2f. New explicit stopped-runtime owner operation:

```sh
python3 AIGMos.py --migrate-chat-storage --root /path/to/installation
```

- Validate original and destination owner config, including distinct physical SQLite paths. Snapshot the original config, basic STATE, old #CHAT (if selected) and preexisting BOT DB (if any) into a private .chat-migration-* recovery directory. Run existing conversion/admission against staged STATE mounts, then atomically replace destination BOT file and publish config last. Refuse collisions; close adapters before publication. Source databases/keys remain unchanged. No general CS migration command, new dependency or runtime database path.
- Ordinary BOT BOOT no longer imports seeds or history from legacy. Existing simultaneous BOT+CHAT selection is rejected, with explicit migration required; setup refuses to silently convert an existing legacy selection. Already selected BOT-only existing database is treated as an idempotent no-op, not overwritten with stale old history.
- Native fixture now calls explicit migration while stopped, checks archive and unmounted #CHAT, checks collision leaves destination and owner config intact, checks idempotent retry and exact preserved history. AST parse only, no tests executed.
- Limitations: operator must stop all runtime/SQLite users; no cross-process lock or cross-file atomic transaction. Recovery archive intentionally retained, including on failure. Legacy prompt selections are preserved in original/archived basic DB, not automatically translated to new BOT system-prompt selector; owner reselects an admitted prompt where needed. Existing legacy-only/unmounted runtime, basic-store history and model-selection keys, package normalizer and other legacy consumers remain until coordinated B1/B2/B4/B5/B6 cleanup. No QT applicability activation or locked-contract edit. B1 PARTIAL, implementation not runtime-accepted.

Owner acceptance: stop runtime; pull; run migration on a backup installation first; inspect archive/config/turns; start runtime; run native tests manually. Do not remove old files before acceptance.
