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
