# BOT OneShot — local CP acceptance checkpoint (2026-12-26)

Source commit: `fca0d8b030ced49402710d1a59890039083c3711` (coderunner). This is an operator-testable local CP candidate, not full AC-active or provider-tool parity. Python/embedded JS syntax and prompt data bounds checked. No autonomous runtime tests, canonical validation or visual acceptance executed.

## Local operator sequence
1. Pull coderunner. Preserve existing legacy #CHAT SQLite and history. Select #BOT SQLite through existing owner setup if not already selected.
2. In separate installation roots, explicitly provision the new System Library files from the SSOT without overwriting local edits. In-place checkout already contains them. Existing BOT definitions are not silently replaced: use Chat Editor to add the ordered refs `#P:system:system_definition`, `#P:system:roles:jeeves` if desired.
3. Stop the selected Jeeves Expose before explicit `install jeeves_chat site` for existing SITE snapshots, then start it again. New installation uses ordinary `install jeeves_chat`. Existing local edits must not be overwritten. Optional `install chat_settings` only for compatible explicitly selected compositions.
4. Run `test all` locally. Verify plain Send vs human Run CS, compact prompt choice, model settings and context, actual history restore, independent Coder from `library/metamodules/coder/bot.example.json`, Studio shared memory and narrow/wide browser geometry. Record failures before further release claims.

## Backup receipt
- Complete tracked coder, jeeves_chat, chat_settings directories: 39 source files checked against Git blob identities; 11 changed/new entries. Backup commit `725bd2d8306878221422972a1b3d3bedb6b90c1e`, exact provenance in `backups/fca0d8b030ced49402710d1a59890039083c3711.json` in Th3Hypn0tist/AIGMos-metamodules. AIGMos-1.9 remains SSOT; no runtime dependency.
- Separate System Library aggregate snapshot: not updated. GitHub auto-review rejected the broader cross-repository export (72 changed/new source files). Explicit owner confirmation requested. Previous snapshot remains intact; no partial manifest or ref published.

## Unclosed implementation gates
Local private BOT-origin get/set/cp/state.copy/delete guard and shared alias exist, but actual model-facing tool/MCP dispatch is not admitted for this local Ollama composition. AC-active BOT context and nested/deferred safe execution remain unselected; no fabricated controls or authority. Image/file provider translation is unimplemented. Structural editor pages remain until Studio replacement acceptance. Full per-module canonical conformance, operator runtime tests and visual acceptance remain open. No locked contract changes or dependencies.

See WORKLIST.md and PROMPT_SOURCE_COVERAGE.json for source-level details.
