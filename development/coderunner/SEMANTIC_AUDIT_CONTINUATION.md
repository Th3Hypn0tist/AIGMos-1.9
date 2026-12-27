# Semantic audit continuation

Source-only inspection, 2026-12-27. No tests or runtime changes.

## Canonical constraints
- KV_SYMBOL_ROOT fd2df8a5bdf149f3e8d04642899aa4befdc8ed06: named KV roots use dot, colon selects keys; candidate owner names unlocked. Do not globally rewrite symbol syntax for BOT.
- STATE_ACCESS db58dd3881f285a1e31a455f836e0f1b37877621: CS gateway; restricted INPUT exception only. AC_CS_CHOKEPOINT a7b26576951fb38e0e68a2c9834b53d407ebd84f: structural restrictions even without AC; single CS source.
- MIGRATION_PARITY 6c7c7eb0da0edd9054e67fe843f06f9ae191227e and ONE_EIGHT_PARITY d8cc486baa8a19486a80dc52bf5857888e060da5: preserve demonstrated capabilities across selected builds; QT replacement must retain functionality, not command spelling.
- BACKEND 56c024f0abfc9029aa928d6a1d233750be134d53: registered CS owns grammar/dispatch, backend owns domain validation; preserve trusted identity, typed ports, existing outcome/error, lifecycle cleanup, declared external communication, selected dependency closure. No second parser, scheduler or implicit grant from MCP discovery. No new symbol family; BOT must use existing family. Historical manifests retain version-specific semantics.
- PRUNE_OPTIONAL_Q_AND_AC b3239cfbec5306367d2861d012961066fc288107: physically prune exclusive code, hooks, validators, config and dependencies; BOT must not become mandatory in Q-free builds.
- ATOMIC_FILE_SAVE 98d787661cab3fcd9c4e8ff9f04d43985d359100: validate temporary JSON before replace, preserve old file on failure; applies to offline config switch, not a substitute for SQLite transaction.
- RUNNER_QUEUE 74025a1a1944a0ab5032e43bf5e2fdb5986926d9 and EVENT_QUEUE ff0cceda3d4f9e110bfa52efc5ee194385ee7440: preserve independent FIFO TER runner queues and volatile FIFO event queue with enqueue-time definition snapshots. Q priority is separate; do not propagate to TER.
- SYSTEM_OWNERSHIP af056d0cebf3cc8ff851db58b97d0b96e7236109: #SYSTEM not arbitrary component storage; relocation names unlocked. No BOT state in SYSTEM.

## Regression source closure increment
All ten historical tests/fixtures/views/1.8 templates read: coder and help declare role-based q and CS qtarget; dblw and qq select alias; q default qtarget; cs console only; qcs and qmon monitor projected Q identities; xx mixes qmon/q and CS; qcue contains placeholder text. None declares QT or durable history. Preserve historical parser/layout fixtures, not a live persistence or admission fallback. test_live_harness.py 3c1eb59e0e109af97339690f591fcca5a87b8ec1 read completely: imports run from q_runtime_live and PROFILE/Provider from test_q_composition, scripted chat and stream_chat; all five modes require exactly one provider trace and nonnegative elapsed time. Migrate underlying Q fixture, preserve harness assertions and no-network behavior.

Remaining: full semantic review of other canonical shards and remaining test_build sections/component test closure. This checkpoint does not certify canonical conformance or authorize runtime changes before the agreed audit gate.

## Module lifecycle and protected ingress audit
- COMMON_MANIFEST 052337159c3a819f4642fa35d7b7c8c4251d34ed: exact registered entrypoints, typed operation bindings, source-header authority, selected dependency closure. Remove QT registrations and associated active metadata together; no implicit alias. Disable/removal closes admission and completes owned cleanup; preserve state unless explicit migration. V1/V2 remain version-specific.
- EXTERNAL_COMMUNICATION b5fdea416fe5cbebd1fce13743f174e20d55aea8: Ollama/MCP direct surfaces require explicit owner, protocol, destination binding and data categories; declarations do not grant rights or establish AC enforcement. Check actual selected manifests before enabling MCP invocation.
- MODULE_DEPENDENCY_CLASSES 96298648b97d7598b715ba1295f51a69478f37e7: no Core-to-Core or unauthorized System-to-System edge; BOT persistence through existing CS, not private adapter imports.
- MODULE_PRIMITIVES ee35fd22e27255574f5a5319fa1cf824f3fc674e: five primitives; View composition is not a module primitive. Chat Editor and SITE must not acquire independent runtime authority.
- OPTIONAL_STRUCTURE cfccdfe48a0dae988af50458649335514adae521: structured facility optional; do not make BOT mandatory Hardcore.
- AC_ACTIVATION_BOUNDARY ceeab3926320fb67b50fae43c0d7f2de838c1323 and AC_CONFIG_EXCEPTION 81f929e454e8da1a63484266dfacdee7dc18f417: only runtime config mutation is AC false->true. BOT migration/config switch must be offline owner operation; no runtime CS config mutation, no fallback on authorization failure.
- REST_SECURITY_AND_SELECTION 440589ba190262e0e6f1b28470652a3b6f2a1102 and EXPOSE_BOUNDARY da6f486d3c1c04347dab700de6ab117191575: fixed selected ingress, no arbitrary command selector; optional transport. /clear must use exact admitted action and existing owner boundary, not generic slash execution.
- RUNNER_CONTROL 52e1f21dae888e031d46dd4b79af40043b0d4182: stop retains queued work, flush clears it, cooperative safe boundary. Chat history clear is not TER runner flush; do not cancel unrelated workflows.

Ten additional shards read; no new contradiction with scoped OneShot, but explicit manifest/communication correspondence and offline migration are implementation gates. No tests run. Remaining shard and test_build review still open.

## CS, configuration and execution boundaries
- CS_EXECUTION 25046fe45c50390c819310f3e4780d75b70308ea: CS owns grammar, registry, dispatch and STATE; legacy command compatibility is not required merely for its own sake. Supports QT removal after capability transfer.
- INPUT_STATE_GATE 8ac6fd1f1ac70a0489940103e7754b389967dda0: INPUT write-only $I/#I, no CS invocation or STATE reads. Human-origin Run must not turn INPUT into a command proxy.
- TER_CS_BOUNDARY e3d68aa0d5e5c580e1b5882451d36f85c43d4bf9 and TER_EXECUTION ead79e2c43641a6fc093ddeaf68fa59dfdc8d285: TER uses CSi, no direct STATE mutation; preserve unified Trigger/Event/Runner and ordered & routines.
- INTERNAL_RESULT 0102112f901c55f0db9bfb09d19a8bf980412bb2, CSO_TRANSPORT 6ecb8673009b726b037aeab038b82378f3475974, UNWRAPPED_CSO 0f9f7d1d7d16cb949208361f3e0b1409b78ed81e: status authoritative, transport preserves status, payload presence independent of value. Clear and tool-loop results must not infer failure from literal ERROR, null, false or empty content.
- PROTECTED_CONFIG_ACCESS 54fb635c3224d4c580d46b21f7d9d5037dea4439 and ROOT_CONFIG 5b9446b1dd4790d70b66f6b7eebf268332e20750: offline owner config migration, existing config.json, no raw config via CS or wholesale STATE mirror; exact schema unlocked.
- MEM_FILE_DEFINITIONS eea5130ab4f99c21040d9859320e8c06970d5378: MEM volatile, FILE explicit persistence; no implicit mirror. BOT SQLite cannot be implemented as MEM with implicit FILE backup.

## Build regression inventory refinement
Reopened full test_build.py blob 3ab4ddcff94faa67932025bc7feafef94df1c123 and extracted test function boundaries. Preserve build dialect/declaration/closure/target checks (36–212), emit/isolation and local restart/config/import protections (213–491), panel/view/onboarding closure and publication (492–739), expose/session/port/native test/static HTML and protected config (740–1218), manifest schema/class/communication/selection/pin/binding/adapter/alias and real selected modules (1219–1856), local expose/system library/install/SITE/layout/definition editor/view composition (1857–2734). Direct chat migration targets remain test_metamodule_chat_composition (2735–3390) and test_bot_command_scope (3391 onward). This is function-level inventory, not full assertion-level semantic verification: most cases use helper checks rather than Python assert, so extraction of assert statements is insufficient. Preserve helper-based assertions and inspect affected sections before editing. Ten additional shards read; no tests executed. Audit remains open.

## BOOT, build and error semantics
- BOOT_CS_SCRIPT eac79f7da7e08a12eece3459af6b43d66d173f72: explicit runner startup only; boot script failure aborts without rollback/retry. BOT migration must not be hidden in boot.cs.
- BOOT_HARD_FAIL 2667b76cfeda94406ede02b6d4a337d3a227ca87 and EARLY_BOOT_ERROR 900dbaa8c2914388059daa087133bd17bc4639e2: selected invalid configuration fails boot, canonical error without fabricated CS invocation or actor.
- BUILDER_ROLE db7321704bfdd137b12b2077e8d54767c2d5af02: existing Builder view and CS, no new engine.
- BUILD_TARGET_PROVISIONING f59e0fd76b93f51a659e8bc0b3380b3913d79b44: preserve C6 target provisioning and host shims, physically strip optional Expose and recheck closure.
- CODEMARKUP_SOURCE_CONTRACT 38cddc6f9f0bc7de6567d25e8a1cdeaca896436c: preserve ordered deps/libs/target metadata, prune variants and CP-first source; no CW specification changes.
- TARGET_PRUNING ca453f5ca63ef53fdbd8b4a4d7b213a23b3e095e: CP does not imply all optional modules; preserve MP closure and optional BOT/Q selection.
- CS_HARD_FAIL ad44e8b585fea0c9feec157933a1738bd744ad9d: actual failed CS invocation emits shared Error and one invocation trace; do not treat failed clear as success.
- ERROR_AC_ACTOR a7d32b178b75660b346f5d9274701059cf08cd6b: retain available actor on errors independent of logging mode.
- ERROR_BUFFER_OWNERSHIP 3b06a35c574056f8c8b49cd8a5700311fe1aca4e: shared Error owner, literal ERROR data is not an error event.
Ten further shards inspected; no new conflict with OneShot. Audit remains open; no tests or runtime edits.
