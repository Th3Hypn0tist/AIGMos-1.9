## P0 — validator and physical key audit (2026-12-29)

Evidence: d31d7f06a4d04251fbd9ac822feade7a27c32f49.

- symbol_syntax.py: split_reference preserves colon segments; is_reference_segment accepts dots, is_hierarchical_name intentionally rejects dots and permits hyphens. These are different lexical contracts, not interchangeable validators. Keep owned-name restrictions; centralize instance address parsing separately. Do not globally relax owner validation.
- system/cm/q/chat.py lines 23–51,124: hardcoded #BOT: checks and legacy $Q branch affect root validation, history target and history behavior. Remove superseded $Q path and replace BOT root checks with shared instance semantics; audit all callers before deletion. local.py lines 26–28 validates scope-relative names, not arbitrary instance roots.
- install.py lines 37–93: separate owned-name, routine prefix, EXP, REST path and resource validators. Preserve ownership/effect restrictions; replace duplicated resource address grammar with common parser, not blanket regex relaxation.
- mount_registry.py lines 132–179: exact/colon matching and bare & exception, longest declared mount wins even if unbound. Preserve fail-closed behavior and exact suffix.
- IMPORTANT: previous proposal to pass leading colon as physical key is NOT suitable as-is. MEM list_entries lines 75–93 rejects empty colon segments and filters such stored keys; replace_tree lines 95–111 assumes colon boundaries. SQLite has equivalent navigation and tree assumptions (137–167). Need reversible logical split distinct from physical key contract, with shared navigation semantics. Do not silently hide keys or create adapter-specific fallback. LIB _parts lines 34–39 and list_entries 237–277 have distinct path/member semantics and .cs filenames; do not globally normalize dots. PSQL _item lines 28–33 actually permits colon in this revision (correct earlier audit statement); flat navigation interface remains distinct. Typed CW interface remains separate.
- STATE list_references lines 155–175 independently filters and reconstructs addresses; replace_tree lines 190–213 constructs child addresses. Include these in consolidation, not just list_entries.
- Regression anchors: test_adapters.py test_mount_resolution/no_fallback/address_preservation/empty_suffix_rejection/navigation_mem/navigation_mount; test_hardcore.py test_state_routes/state_symbol_structure/atomic_tree/ter_reload/ter_stop_failure/ter_routine_snapshot; test_accesscore.py test_resources/assignment_boundary/ter_actor/ter_revocation; test_dwh.py test_exact_admission/ac_intersection; test_build.py test_metamodule_rest_bindings; test_rest.py test_post/post_event/invalid; test_chat.py test_bot_history_binding/local_bot_tool_selection; test_q_composition.py test_boot/denied_definition. These are identified source cases, not executed tests or exhaustive dependency inventory.

Implementation gate: choose injective physical key representation that preserves adapter navigation/tree semantics and distinguishes dotted from colon addresses; alternatively explicitly retire obsolete address forms under owner approval, never alias silently. Centralize logical split/join and boundary tests, preserve typed mount contracts. Remaining audit: all validator consumers and full REST/TER admission terminal paths, actual module package inventory. No source changes or tests. Hierarchical BUSY overlap remains unapproved.
 
## P0 — eliminate redundant mechanisms (owner decision 2026-12-29)

Redundancy masks defects. Remove superseded implementations, not merely their callers. Fix defects at the mechanism owner rather than introducing consumer-specific workarounds.

Acceptance criteria: one shared address resolver and inverse address construction, one mount resolution mechanism, one resource identity derivation, one operations JSON for REST registration and dispatch, one TER resource reservation lifecycle. STATE, DWH and AC consume common mechanisms while retaining their respective authority and dependency boundaries. No legacy, fallback or parallel implementations.

Audit findings since module composition clarification: A19-058 fixed mount selection remains compatible with logical instances in shared storage. MountRegistry match_address/resolve_address/has_descendant_mount and STATE list_entries/list_references need consistent reversible address semantics. DWH navigation and AC boundary list_entries/list_entries_complete independently construct addresses; consolidate these paths. DWH already delegates resource_identity to STATE. AC exact resource checks remain separate from storage routing. Preserve distinct dotted and colon addresses without aliasing; exact reversible key encoding remains open. LIB uses colon paths and dotted JSON members, with native .cs routine support; do not globally replace separators. MEM/SQLite require no identified storage rewrite; FILE explicit bindings, PSQL flat key constraints and typed PSQL CW interfaces remain intact. Verify adapter key constraints and owner-specific validators before implementation.

Next: finish validator and regression inventory; choose reversible key semantics consistent with contracts; implement common resolver and remove duplicate navigation paths, then shared operations and TER BUSY wiring. Owner-run regressions must cover roundtrip, instance isolation, nested mounts, authorization, LIB semantics, conflicting POST and terminal release. No autonomous tests. Findings are source-audit notes, not runtime verification. Hierarchical BUSY overlap semantics remain proposed.

## Owner decision — shared mount resolution (2026-12-29)

One common mount mechanism for all symbol families. Mounts select storage, not users, processes or instances. `#BOT.<instanceid>` / `#BOT.<iamid>.<instanceid>` and `#MM.<instanceid>:operations` / `#MM.<iamid>.<instanceid>:operations` distinguish logical instances within shared storage. IAM ID separates processes only; AccessCore remains authorization. No per-instance or per-IAM mounts/adapters, no dynamic mount provisioning by INSTALL, no restart solely to create an instance. Preserve explicit BOOT mount selection and sealed configuration. Refactor existing central resolver to support dotted instance namespaces consistently; no parallel routing or fallback. Verify full instance-qualified storage keys, exact segment boundaries, nested mount precedence, canonical resource identity and BUSY isolation, including aliases. Exact resolver grammar and compatibility with locked contracts require source audit before implementation. This supersedes the earlier dynamic mount provisioning question.

# REST resource admission audit

Evidence baseline: e9d1cb6bcb512fcf3cbb8b9e9d02c66574bd890d. Owner-approved operations addresses: #MM.<instanceid>:operations and #MM.<iamid>.<instanceid>:operations. IAM separates processes only.

## Verified source findings

- system/lib/contracts/symbol_syntax.py and system/hc/cs/parser.py: dots are valid within reference segments; colon separates hierarchy. No general parser change needed. Owner-specific is_hierarchical_name is stricter and must be checked at callers.
- system/hc/state/engine.py: _route requires declared typed mounts for # addresses; resource_identity returns (mount identity, key), including without AC. Storage requires nonempty key; navigation may identify mount root.
- system/lib/mount_registry.py: exact/colon-boundary longest matching, no dotted prefix inheritance. #MM does not cover #MM.jeeves:operations. Approved address needs a matching declared mount under current routing. Registry lifecycle and runtime INSTALL provisioning remain open; do not introduce implicit fallback.
- system/cm/dwh/state.py: canonical_resource uses trusted declaration; optional DWH/AC composition cannot be a prerequisite for local BUSY.
- system/library/adapters/sqlite.py: absolute path, kv table keyed by symbol; distinct mounts may alias same physical database/key. MEM instances own separate stores. Logical mount identity alone does not prove physical isolation. Verify composition rejects or identifies aliases; no adapter rewrite identified.
- system/library/expose/rest.py: HTTP _busy ends before queued TER work completes. Shared POST input slot must also be protected when distinct targets share it.
- system/hc/ter/engine.py: event snapshot includes actor and routine, not input. Existing event/runner queues, active jobs and PendingOutcome provide lifecycle points. A19-061–065 require volatile FIFO, reload snapshot preservation, per-runner serialization, cooperative stop, retained queue on stop and cleared queue on flush. Retain reservations for retained work; release discarded or truly terminal work, including failed admission. No new queue.
- AIGMos.py expose_setup and system/boot.py: existing composition points for wiring; foundation_cp.py explicitly selects DWH with security. Exact callback wiring remains open.
- GET uses restricted EXP, POST existing TER/dispatch. INSTALL currently has native/override operation shape; replace, not preserve. Existing dispatch map accepts single CS lines. HTTPServer is cooperative; this alone does not establish atomic admission across all bindings.

## Proposed, not owner-approved

Within one mount, equal resource keys or ancestor/descendant keys conflict at colon segment boundaries; siblings do not. Verify owner semantics, including tree operations, before implementing. Physical aliases and shared input slots must not bypass reservations.

## Remaining implementation gates

1. Audit Mount Registry → BOOT → INSTALL instance lifecycle and provisioning; preserve approved naming without inventing parallel routing.
2. Verify trusted target identity derivation, physical alias policy, shared input slot protection, atomic reservation across bindings and all TER terminal paths.
3. Complete regression dependency inventory. Known: tests/system/test_rest.py, test_build.py (METAMODULE.rest_bindings uses native/override), test_dwh.py; locate actual TER and EXP cases. Add owner-run conflict-before-write, retained stop/reload, flush, cancellation, deferred completion, failed admission, authorization and distinct resource cases.
4. Implement shared operations map and BUSY lifecycle; remove superseded paths. No autonomous tests, legacy, fallback or new dependencies.

Earlier 115–240 changed source line estimate is provisional and excludes mount lifecycle work. No source changes or tests in this audit.
