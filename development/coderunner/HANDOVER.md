# AIGMos 1.9 — CodeRunner development handover
Date: 2026-12-24. Status: UNLOCKED development, not canonical specification.
Repository: Th3Hypn0tist/AIGMos-1.9; branch: coderunner.
Baseline before this handover: fd255f3b26934f8265cd8b0404b0151226a98396.

## Owner decisions (latest)
- Continue development in the AIGMos project, not the standalone Code-Runner project. CodeRunner is a MetaModule composition, not a second runtime.
- Develop WebEngine through this vertical. Integrate existing WebEngine, WebGUI and WebLayoutMono implementations into AIGMos system library as primary sources. Their separate repositories become backup destinations. Inspect actual upstream sources, provenance, licenses and existing AIGMos contracts before choosing physical paths; do not recreate parallel engines.
- Create a native, narrowly scoped GitHub backup tool and a dedicated management panel. Operator can back up one configured library or all configured libraries at once.
- Provide a reusable web projection of that same panel functionality, consumable by MetaModules. Console panel and Web projector share CS, AC, routines and STATE; no duplicate backup logic or direct browser GitHub credentials.
- WebEngine is the machine front, configured for 0.0.0.0:80 on homebrain. Privileged authenticated operations must not submit credentials over cleartext HTTP. No root runtime merely to bind port 80.
- System library mounts are R, user library mounts RW. AC cannot manufacture a write capability for an R mount.
- No autonomous shell, tests, git or source execution by CodeRunner bots. Explicit operator-controlled backup capability is distinct from general git access.

## Proposed backup implementation notes (reconcile with canonical contracts)
Use an explicit owner-managed mapping from local library root to destination repository/branch. Store last successful content hash, commit ID, timestamp and per-library result in existing STATE/DWH. Backup All fans out the same single-library routine; unchanged libraries may be skipped and independent failures reported separately. Use GitHub API with least-privilege credentials held outside browser/model-visible state. Reject arbitrary paths/destinations, symlink escapes, secret leakage and unexpected remote changes; no force pushes or automatic reverse synchronization. Restore is a separate explicitly authorized operation, not part of backup. No GitHub dependency for normal boot or library consumption. Exact schema, command names, credential storage, deletion semantics and scheduling remain to be designed against existing contracts. No remote writes until mappings and operator authorization are explicit.

## Current implementation
Read WORKLIST.md, SYSTEM_ROUTINES.md and EXPOSE.md in this directory before editing.
- Protected BOOT/TER/CS/AC/Q/QC/STATE vertical and earlier deterministic HTTPS fixture passed before latest starter-library changes.
- Latest starter-library commit fd255f3: seven routines (architecture, review, plan, implementation, routine, role, tool) and pinned roles. Each fresh development instance selects one locked routine. Generated code/definitions are textual drafts only.
- Launch from repository root: sh development/coderunner/start.sh 192.168.0.18 gpt-oss:20b architecture
- Default HTTPS port 8885, NUM_CTX=24576; PORT and NUM_CTX environment overrides. Actual IP/model must match installation. Launcher creates fresh private installation and TLS certificate each run; restart/resume not implemented.
- Current panel uses temporary HTML/JS and authenticated REST, not WebEngine. Source evidence is manually supplied. Real FS-MCP model-callable tools are pending.
- Normal AIGMos CP console /expose supports configured multiple StaticHTML instances, start/stop/restart, boot order and concrete local addresses. Dynamic registration, browser Copy/Open and normal WebEngine transport pending.
- At fd255f3 the recursive repository tree contains no paths named WebEngine, WebGUI or WebLayoutMono. Upstream repositories/refs not yet inspected or imported.
- Latest starter routines and launcher have not been executed/tested. Do not claim they pass.

## Next implementation sequence
1. Inspect actual branch head, canonical CW/contracts, selected build manifests and existing Layout/View/Panel/WebModule mechanisms. Locate and inspect existing three web libraries and pin source revisions.
2. Integrate the libraries into AIGMos system library; reconcile dependency declarations, provenance and build selection. Do not add a parallel layout or runtime. Preserve local-first operation.
3. Integrate WebEngine as normal Expose type; use existing lifecycle and authenticated CS boundary. Complete Expose management panel.
4. Compose CodeRunner as MetaModule with selected routines, roles, tools, MCP, Q, mounts, layouts and web projections. Implement real scoped FS-MCP read tools and reusable editors; retire temporary launcher only after equivalent functionality works.
5. Implement the native GitHub backup capability, single/all routines, console panel and reusable web projector against the same CS/AC/STATE interfaces. Keep destination mappings explicit; no backup push during implementation without authorization.
6. Verify deterministic behavior and security boundaries with operator-controlled testing; report exact commands, results, blockers and commit IDs. Do not claim unrun tests pass.

## Development workflow
Use GitHub repository tools to inspect and implement on coderunner (or explicitly selected successor branch). Complete coherent changes through commit and verify branch HEAD. Avoid progress-only replies. Do not merge to main or overwrite unrelated work. Do not run cloud code or autonomous tests; provide local test commands when needed. Report actual blockers and unverified assumptions. This handover supplements WORKLIST.md; latest owner decisions above take precedence over older provisional implementation notes.
