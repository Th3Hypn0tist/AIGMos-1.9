# BOT OneShot — local CP acceptance checkpoint (2026-12-26)

Source commit: `fca0d8b030ced49402710d1a59890039083c3711` (coderunner). This is an operator-testable local CP candidate, not full AC-active or provider-tool parity. Python/embedded JS syntax and prompt data bounds checked. No autonomous runtime tests, canonical validation or visual acceptance executed.

## Local operator sequence
1. Pull coderunner. Preserve existing legacy #CHAT SQLite and history. Select #BOT SQLite through existing owner setup if not already selected.
2. In separate installation roots, explicitly provision the new System Library files from the SSOT without overwriting local edits. In-place checkout already contains them. Existing BOT definitions are not silently replaced: use Chat Editor to add the ordered refs `#P:system:system_definition`, `#P:system:roles:jeeves` if desired.
3. Stop the selected Jeeves Expose before explicit `install jeeves_chat site` for existing SITE snapshots, then start it again. New installation uses ordinary `install jeeves_chat`. Existing local edits must not be overwritten. Optional `install chat_settings` only for compatible explicitly selected compositions.
4. Run `test all` locally. Verify plain Send vs human Run CS, compact prompt choice, model settings and context, actual history restore, independent Coder from `library/metamodules/coder/bot.example.json`, Studio shared memory and narrow/wide browser geometry. Record failures before further release claims.

## Backup receipt
- Complete tracked coder, jeeves_chat, chat_settings directories: 39 source files checked against Git blob identities; 11 changed/new entries. Backup commit `725bd2d8306878221422972a1b3d3bedb6b90c1e`, exact provenance in `backups/fca0d8b030ced49402710d1a59890039083c3711.json` in Th3Hypn0tist/AIGMos-metamodules. AIGMos-1.9 remains SSOT; no runtime dependency.
- Separate System Library aggregate snapshot: owner explicitly approved export; commit `536cdc36e4e3808db5da290a0b43acdac9fbb4a7` mirrors all 346 tracked source blobs from `ec9902ffa1f1ae1ef2345a49f9df1bc7720f306f` (72 changed entries). Native adapter follow-up: backup commit `1dfc18375007e1e1afab4180a8a1813bf643e88a` mirrors all 346 selected blobs from `cb895810878e26bf3fbe2a47a64ae86fa8b2710f`. Subsequent local admission/docs changes do not modify any selected backup paths.

## Unclosed implementation gates
Local private BOT-origin get/set/cp/state.copy/delete guard and shared alias exist. Native Ollama tool turns now use the existing bounded ToolTask loop. Local BOT accepts explicitly role-granted, instance-owned #T leaves with an active read-only fixed get descriptor targeting own non-chat payload or shared #BOT:SM; live descriptor and resolved SQLite resource identity are checked. Plain response remains inert. General project ls/cat, arbitrary descriptor grammars, BOT writes through model tools, and MCP invocation are not yet selected. Tool-enabled model turns do not currently publish context-meter telemetry; thinking history is not replayed. No autonomous runtime tests executed. AC-active BOT context and nested/deferred safe execution remain unselected; no fabricated controls or authority. Image/file provider translation is unimplemented. Structural editor pages remain until Studio replacement acceptance. Full per-module canonical conformance, operator runtime tests and visual acceptance remain open. No locked contract changes or dependencies.

See WORKLIST.md and PROMPT_SOURCE_COVERAGE.json for source-level details.

## Tool operator acceptance
Select an Ollama model supporting native tool calls, non-streaming profile, a #BOT instance with its own #T scope, and a user #ROLE bearing an exact #T:<instance>:<tool> grant. Manually save the active read-only get descriptor via existing tool.save, using a fixed literal target and identical resource scope under the instance payload or #BOT:SM. Then select the role in Chat Editor and send a prompt requesting the value. Confirm omitted/foreign/changed/inactive descriptors, cross-root and chat-history scope, extra model calls and invalid tool response are denied. Run test all locally. The standard role and ordinary plain Send remain unchanged.

Local tool authority also rejects any BOT definition change or lost selected leaf during a turn. Runtime proof remains an operator acceptance item.


### Local BOT tool navigation and context telemetry
- Selected fixed literal `get`, `cat`, `ls` #T tools use the existing ToolDispatch, restricted CS and exact resolved #BOT payload/shared scope. No wildcard, model-chosen address, other BOT, history, writes or MCP grant.
- ToolTask accepts optional correlated provider usage; final native Ollama turn reports actual prompt and evaluation counts and optional positive duration to existing Context Meter. No extra inference; earlier provider responses are not summed as context occupancy. Legacy adapters remain valid without usage.
- Source regression cases updated; syntax checked, no runtime tests executed. General project-relative paths and MCP execution remain open.

- Follow-up System Library snapshot: `46c400426ab0d0a460331f1722fdcf426e93ebc9` matches 346 selected blobs from `af058612603c4e1f75dc9debf0b902228c3e28c4`. Integration fixture explicitly admits a selected `ls` tool through a user role, checks actual CS result, context telemetry and sibling history isolation; owner-run only.
