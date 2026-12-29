# Latest owner clarification — foundation before node editor (2026-12-29)

Read [ROUTINE_EDITOR_FOUNDATION_AUDIT_2026-12-29.md](ROUTINE_EDITOR_FOUNDATION_AUDIT_2026-12-29.md) before resuming. Verified source baseline bb3519c4f0b567212aaf92464be98f7148256402. Routine Editor is independent; Chat consumes it. Use ordinary & array editing and actual native owner. Defer node editor, dispatch fan-out and debugger until shared symbol mutations, dynamic REST target admission and initial module compositions work. Existing dispatch selects one line, not fan-out; TER scheduler step is not manual step. No tests run. Follow updated WORKLIST and preserve locked contracts.

---

# Current continuation — implementation sequence (2026-12-29)

SSOT AIGMos-1.9/coderunner. Verify HEAD. Read [P0_IMPLEMENTATION_SEQUENCE_2026-12-29.md](P0_IMPLEMENTATION_SEQUENCE_2026-12-29.md) and current [WORKLIST.md](WORKLIST.md) first; they supersede stale resolver-gap descriptions below. Source baseline 5d120a76d981a5847661d0d70471e5c52f3d40a0.

Current source already implements reversible dotted #BOT/#MM key encoding, inverse projection, SQLite physical alias rejection and shared child reference helpers. Do not redo these. Phase 1 owner fixes can start; actual defects and remaining authority gates in P0 sequence. Then REST/TER resource lifetime, typed INSTALL/Expose dependency closure, initial four MetaModules symbol_editor/routine_editor/chat/studio. No autonomous testing/new dependencies/fallback/legacy/parallel backends. Preserve locked contracts and actual user-run acceptance. Prior handover retained for history, not as evidence of current unresolved mechanisms.

Read additional source audits [METAMODULE_COMMAND_AUDIT_2026-12-29.md](METAMODULE_COMMAND_AUDIT_2026-12-29.md), [BOT_OWNER_EXP_AUDIT_2026-12-29.md](BOT_OWNER_EXP_AUDIT_2026-12-29.md), [INSTALL_DEPENDENCY_LOCKED_AUDIT_2026-12-29.md](INSTALL_DEPENDENCY_LOCKED_AUDIT_2026-12-29.md). Do not repeat their command inventories. 
---
# Active handover — 2026-12-29

SSOT: Th3Hypn0tist/AIGMos-1.9 / coderunner. Evidence baseline: cb1d3ca7bc6c1312c5940717013be90644b90876. Verify actual HEAD before work. This is a documentation consolidation, not implementation completion.

## Owner decisions
- Compose first: always use existing system mechanisms where available; expose their inventory clearly in README and Studio. SystemModule and UserModule provide mechanisms; MetaModule composes them. BOT is native #BOT; Jeeves Chat is a MetaModule. UserModules remain separate executable extensions under existing dependency classes.
- Every functional MetaModule requires routine-defined behavior (MCB-009), including Studio and editors. Entity-scoped owned routines use &MM.<module>. and shared System Library references. Native LIB .cs files under #R / #R:system, one command per line; #R library and & active STATE array are separate. Load using existing cp; no & LIB mount or implicit synchronization. Studio edits actual routine closure and nested references, not a second executable graph.
- One shared mount mechanism for all symbol families. #BOT.<instanceid>, #BOT.<iamid>.<instanceid>, #MM.<instanceid>:operations and #MM.<iamid>.<instanceid>:operations. IAM separates processes only; AC authorizes. No per-instance mounts/adapters. Preserve sealed BOOT selection, full resource identity and fail-closed routing.
- One trusted operations JSON is both REST registration and dispatch map. Keys select operations, values single admitted CS lines, normally routine references. No separate override registry, runtime fallback or payload-selected commands. GET restricted EXP, POST existing TER. INSTALL prepares definitions only; explicitly start REST then WebEngine. Existing 20 native REST operation names are selectable, not new CS commands.
- POST reserves canonical target before writing; second concurrent POST to same resource returns 409 without write or event admission. Shared input slot also needs protection. Reservation spans queued event, runner, active and deferred work; release only on terminal/discarded work. Distinct resources independent. Hierarchical overlap not yet approved.
- WebEngine = #SITE + STATE. Generic WebGUI panels and REST, no application-specific backend. LTP: multiple devices project same committed STATE; latest committed value wins. Reuse shared read projection/refresh, no device synchronization or per-module conflict resolver. Existing polling is partial; not push. Dirty-edit and stale response handling remain to settle.
- Remove redundant mechanisms completely; they mask actual defects. No legacy, fallback, parallel mechanisms, new dependencies or autonomous tests. Owner permits fresh development-instance cutover (PRESERVE_USER_DATA=FALSE); no automatic destructive boot. Preserve locked contracts, source and authority boundaries. Complete changed MetaModule packages backed up one-way with exact commit/blob provenance.

## Remaining implementation gates in order
1. Finish central resolver and inverse construction: MountRegistry, STATE, DWH, AC navigation, adapter physical keys, BOT validators, LIB paths. Choose injective representation preserving dotted/colon distinction and nested boundaries; leading colon key proposal fails MEM/SQLite navigation. Verify physical aliases and locked contracts. Do not invent a second parser.
2. Finish trusted resource declaration, input isolation and shared TER reservation wiring across all terminal paths. Preserve existing queue snapshots, stop/flush/reload and PendingOutcome semantics. Do not infer arbitrary dynamic effects from CS strings.
3. Replace INSTALL native/override compiler with shared operations map and existing dispatch; reconcile GET with EXP restrictions. Audit all 14 packages' template actions against native CS/EXP owners; distinguish missing mechanism from missing composition. Ten view-only packages need routine composition; Studio closure must be verified. No package currently declares rest_operations in audited inventory.
4. Remove superseded site_projection application dispatch, consolidate common symbol/editor and LTP read projection; preserve actual TER trace and routine editing. Reuse existing mechanisms before adding anything.
5. Update all tracked definitions, manifests and regression fixtures together; complete dependency inventory and owner-run acceptance on fresh instance. No tests run by assistant. Backup changed packages after source commit.

## Read first
- README.md; development/DEPENDENCY_RULES.md; pinned CW contracts and developer/contracts/AIGMos_1.9_Module_Composition_Boundaries_v0.1.0.json, AIGMos_1.9_REST_Operation_Primitives_v0.1.0.json, AIGMos_1.9_Routine_LIB_MetaModule_v0.1.0.json.
- development/coderunner/REST_RESOURCE_ADMISSION_AUDIT.md (detailed source evidence), METAMODULE_DECISIONS.md, ORIGINAL_WEBENGINE_ARCHITECTURE.md, ENTITY_COMPOSITION_PERSISTENCE_AUDIT.md, SYMBOL_PROJECTION_CONSOLIDATION.md, WORKLIST.md, HANDOVER.md.
- Historical notes are subordinate to latest owner decisions, never to locked contracts. AGENTS.md at root returned 404 in previous audit; inspect tree for current guidance rather than assume it exists.

## Status
Audit is not closed. Exact reversible keys, complete consumer/template dependencies, trusted custom resource declaration, physical alias policy, hierarchical BUSY overlap and refresh behavior remain open. No runtime changes or tests in this handover. Prior audit evidence and decisions retained below/by reference. Do not claim implementation readiness until gates are resolved.

---

# Detailed audit snapshot

## P0 — Mandatory routine composition (owner decision 2026-12-29)

MCB-009 makes routines mandatory for every functional MetaModule, including editor packages and Studio. A template or panel alone is not a functional package. Use existing dispatch for admitted operation selection; keep read operations within restricted EXP and execution within TER. Shared System Library behavior is referenced, not copied; module-specific compositions use `&MM.<module>.` and are editable in Studio within the entity's scope.

Implementation gates (pending):

- Map each of the 14 packages' UI actions and REST primitives to actual existing CS/EXP and routine ownership; identify missing native mechanisms separately from missing compositions.
- Complete the ten view-only packages and verify Studio's composed routine closure; wire all package operations to shared registration/dispatch instead of panel-specific application handlers.
- Expose actual owned routines and referenced subroutines through the existing Routine Editor and FlowChart projection. A one-command operation may use a one-line .cs routine; do not manufacture redundant wrappers for every native mechanism.
- Retain authoritative validation, permitted effects, EXP restrictions, TER lifecycle and AccessCore boundaries. Remove replaced code rather than keeping fallback or parallel execution.
- Update tracked package definitions and fixtures; back up changed complete MetaModule packages with source commit/blob identifiers after implementation. No autonomous testing.

## P0 — TER lifecycle, package inventory and live projection (2026-12-29)

Evidence: 4653369ab2d6768d121b82841db026ad8fae2269. Source audit only.

TER engine lines 178–198, 320–409: event queue snapshots routine and actor; event_step pops before authorization/admission, so failed transfer must release reservation. Carry reservation through event, runner queue, active job and PendingOutcome. Release on terminal success/failure, successful cancellation and flushed queued jobs. Retain on TER_INFLIGHT, retained queue and reload. REST rest.py 134–186 uses per-binding HTTP _busy (503), releases in finally, writes #REST before emit. Resource BUSY must be shared across bindings, checked before write, and protect shared input slot as well as target. Distinguish HTTP reentrancy from resource reservation. INSTALL 89–163 _operation_lines and native/override compiler are removal targets; preserve ownership and effect checks. Trusted custom routine target declaration remains unresolved; do not infer arbitrary dynamic effects from a CS string.

Package inventory (all 14 install.json files read): coder v1 owns two routines (&MM.coder.routine.save, &MM.coder.prompt.save), two prompt references and matching event/runner pairs. expose v2 owns start/stop routines, matching events/runners, status EXP and two REST routes. jeeves_chat v2 owns chat routine and event/runner, nine views, no component dependencies. studio v2 owns four views and composes layout_editor, routine_editor, prompt_editor, tool_editor, mcp_editor, symbolic_memory, alias_editor, role_editor, chat_editor. Remaining ten packages (alias_editor, chat_editor, chat_settings, layout_editor, mcp_editor, prompt_editor, role_editor, routine_editor, symbolic_memory, tool_editor) are view-only, no owned routines/events/runners. None of the 14 declares rest_operations. Actual behavior is therefore not yet fully declared by packages. Audit template bindings against site_projection.py read/write and migrate to shared native operations; remove replaced application-specific dispatch. Manifest inventory is complete, transitive runtime dependency inventory is not.

Live projection / LTP owner direction: multiple authorized devices project the same runtime STATE. Latest successfully committed value takes precedence, not latest arriving request. No device-to-device synchronization or per-MetaModule conflict resolver. Existing webengine.py already polls chat inventory (conditional 1s), context (1s), history/live chat (350ms/1s), trace/status (1s) and other panel refresh (1s). Symbol viewer refreshMs=1000, editor=0; REST list panel manual refresh. Thus live read projection is partially implemented, not universal. Consolidate common refresh mechanism using existing read-only REST projections; preserve unsaved local edits, avoid stale response overwrite, do not claim push or instantaneous update. Exact refresh scheduling and dirty-edit behavior need audit/decision. site_projection.py read/write still contains panel-specific routing and polling receipts; remove redundant handlers after equivalent admitted composition exists. No new transport required merely for LTP.

Remaining gates: reversible adapter key semantics, complete validator consumers and template/runtime dependencies, trusted resource declaration for custom operations, shared admission wiring and owner-run regressions. Hierarchical BUSY overlap remains proposed. No source changes or tests.
 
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
