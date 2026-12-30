# Latest owner decisions — 2026-12-30

Read [INSTANCE_SELF_REST_COMPOSITION_2026-12-30.md](INSTANCE_SELF_REST_COMPOSITION_2026-12-30.md) first for the instance-owned #SELF STATE, #REST instance registration, empty bindings, generic .tmpl sender/action/data protocol, editor composition and cross-instance write lock requirements. Supersedes conflicting development plans; locked contract reconciliation and implementation audit pending. No tests executed.

# 2026-12-29 — Implementation sequence, corrected P0 status

Read [P0_IMPLEMENTATION_SEQUENCE_2026-12-29.md](P0_IMPLEMENTATION_SEQUENCE_2026-12-29.md) first for exact source evidence and staged owner changes. Baseline 5d120a76d981a5847661d0d70471e5c52f3d40a0. This supersedes older claims that reversible dotted key encoding and SQLite physical alias checks are missing; already implemented with source regression cases. Do NOT rewrite them. Static audit, no tests.

- [x] Source-confirm existing MountRegistry inverse and entity key encoding, SQLite binding_keys collision checks, shared DWH/AC child construction, typed STATE tree; retain these mechanisms.
- [ ] Phase 1: reconcile remaining BOT qualified library ownership and scoped navigation; preserve actual selected adapter/grant contracts.
  - [x] INSTALL metadata owner protects $system.install:modules and its subtree, plus reserved #MM.<identity>:operations (including IAM-qualified identities and descendants), from generic BASIC set/cp/add/delete. Existing installer raw owner publication remains authoritative. METAMODULE.rest_bindings source regression checks exact owner failure. Actual shared operation-map publication still pending Phase 2.
  - [x] Shared SYMBOL_SYNTAX entity identity grammar reused by MountRegistry, Q Chat, local BOT owners and DefinitionProjection. Native qualified BOT declaration, input/model selection, own history, inventory, deletion and captured CS capability use the exact full identity; no per-instance mount. Added qualified BOT integration/scope regressions (not executed).
  - [x] Local Q model pin admission shared by alias publication, selected BOT BASIC set/cp, and WebEngine selection (UI resolves model name only). Exact installed digest and selected provider/budget checks run at the owner; ordinary preseeded model selectors validated on BOT creation. Selected model deletion rejected; explicit null reset preserved. Native regression source covers direct mutation, no tests executed. Existing persisted implicit-provider interpretation remains a separate clean-cutover decision.
  - [ ] Qualified #P/#T/#MCP scopes still require an explicit non-aliasing LIB ownership mapping; dotted implicit scopes fail closed rather than treating a document member as a library owner. Qualified plain BOT and explicit system prompt selection are separate. Verify AC navigation and grants in later owner-run acceptance.
  - [x] Basic mount alternate spelling closed in HC.STATE: full unmounted $/& keys reserved, explicit mount relative access rejected, root navigation and inverse inventory expose only their canonical address. Ordinary mount-relative keys remain valid. Added HC.STATE.basic_symbol_aliases for MEM and SQLite (not executed).
  - [ ] Owner-run regression acceptance for basic mount fix (no autonomous testing).
  - [x] TER routine snapshot accepts ordered arrays and trusted internal tuples only; removed legacy numeric object ordering at the owner (validation, reload and direct admission share this boundary). Updated HC.TER.routine_snapshot and BOOT.routine_validate regression sources, not executed. Existing symbolic single-command run path remains distinct pending explicit contract reconciliation.
- [ ] Phase 2: one authoritative operation map, GET restricted EXP, POST existing event/runner/dispatch with trusted resource + input reservation and admitted operation snapshot; BOOT private local/auth guard wiring. Drop old native/override compiler/dispatch only in coherent cutover. TER event transfer, stop/flush/reload, nested once and cancellation drain all accounted for; cancel=True is not terminal Q completion.
  - [x] TER cancellation drain prerequisite: existing runner and once rows retain their pending receipts after a cancellation fence; stopped/restarted runners drain before further work. Failed execution with refused cancellation retains its receipt and never resumes its tail. Nested once cancellation returns a terminal error only after the child drains. Q clear retains the parent routine receipt until terminal. Added HC.TER.stop_drain, revoked_drain and nested_once_drain cases; not executed.
  - [x] TER exact-resource reservation owner: private trusted emit_reserved captures existing event/routine/actor snapshot, authorizes event and runner, checks conflict before input publication, and carries one lease through existing event and runner queues. Release on failed write/handoff, terminal completion or flushed queued work; keep during cancellation drain and reload. HC.TER.resource_reservation and reserved_failure_release fixtures added, not executed.
  - [x] REST transport explicit reserved POST admission capability: existing Rest and AuthenticatedRest share the same 409 mapping; reserved event routes cannot retry with the ordinary emit path. Local BOOT fixture selects both canonical resource identities and shares TER across two REST mappings; authenticated transport fixture checks credential propagation and denied-before-BUSY behavior. No tests run.
  - [x] BOOT now supplies one private reserved POST admission callback to both selected local and authenticated Expose composition. It resolves the trusted declared targets and route input through selected STATE, delegates lease and captured event to TER, and publishes only a fixed JSON-encoded CS set. AccessCore reuses its ordinary synchronous frame and storage-write grant, checks set/event.emit permissions and every target/input before conflict disclosure, and retains the actual actor via TER. Local fixture no longer captures raw STATE/TER; authenticated BOOT fixture covers denied-before-BUSY, lease release and actor revocation; no tests executed.
  - [x] Local production package operation-map cutover: `rest_operations` contains selected single CS lines; `rest_resources` declares exact POST storage targets separately from implementation selection. INSTALL publishes `#MM.<module>:operations`, validates the installed integrity snapshot, derives EXP/TER definitions, prohibits rewriting existing map entries, and checks changed read projections at EXP lookup. The native/override compiler is removed. AIGMos package listener snapshots selected resources and calls BOOT reserved admission; conflicting operations share canonical targets and input leases. Native METAMODULE.rest_bindings source fixture converted; no tests run.
  - [ ] Complete actual package operation definitions (symbol_editor/routine_editor/chat/studio), custom routine resource-scope enforcement and nested execution snapshot semantics. Current map accepts trusted owned routine declarations; arbitrary dynamic targets are not inferred or enforced. Exact leaf storage only. Existing separately declared Expose direct-event contract has non-storage dynamic service identities; mixed direct/map POST listeners fail closed, no retry. Port/Expose-specific conversion, authenticated production map selection, input slot protection against other writers, IAM-qualified map installation and BOOT shutdown remain open.
- [ ] Phase 3: typed INSTALL selected dependency closure through existing DAG/build validation and BOOT, common stopped-port CS path, scoped SITE root, separate Studio/public exposure.
  - [x] HC.EXPOSE generic dependency graph selected from exposes.json `dependencies` (exact registered identity -> ordered prerequisites). Common closure handles boot/manual/shared start and polling, rejects unknown/cyclic references, preserves active bindings, rolls back newly opened bindings on failure. BOOT seals graph before activation, host checks endpoint collisions in each selected closure and preserves graph during catalog changes. AC direct local operator checks complete start closure before opening. Added native dependency, guard and catalog fixture assertions, not executed.
  - [x] Typed named MetaModule component closure implemented at INSTALL (see detailed section below); no dynamic executable module activation. System/User provider admission and REST binding cutover remain open.
  - [ ] Conservative shared lifecycle policy currently implemented: reject stopping an active prerequisite; stopping a dependent leaves its prerequisites running until explicitly stopped. Confirm owner if automatic shared shutdown/restart should differ. Studio/public concrete REST binding declarations and their operation map still pending.
- [ ] Phase 4: compose four initial packages symbol_editor, routine_editor, chat, studio, replace superseded handlers/seeds, Q owner profile and receipt projection, existing routine closure, no additional backend.
  - [x] Shared BASIC ordered-array primitives completed in the existing commands: `get`/`cat &array --index N`, `set &array --index N <JSON>`, `delete &array --index N` (compacts, leaves empty array intact), `add &array --json <JSON>` (existing literal append unchanged). Index is explicit, never a new symbol alias. All writes reuse existing BASIC publication/registered & routine validator, preserve read/write authorization and active AC whole-symbol delete prohibition. Native BOOT, AC and installed-routine regression sources updated; no tests executed. Next select these through shared Symbol Editor/Viewer package, with dynamic REST target admission still open.
- [ ] Phase 5: tracked manifest/regression fixture alignment and owner-run clean instance; back up actual changed complete package definitions. No autonomous testing.
- [ ] Open authority decisions (not blockers to narrow phase 1): exact subtree BUSY overlap, trusted operation resource schema/map update and selected scope, explicit user module namespace/activation and shared service stop/restart; do not broaden active AC deletion. Do not report implementation or test readiness as complete.

# 2026-12-29 — INSTALL and locked-source continuation

Evidence: [INSTALL_DEPENDENCY_LOCKED_AUDIT_2026-12-29.md](INSTALL_DEPENDENCY_LOCKED_AUDIT_2026-12-29.md); audited baseline b113e23c2682d0f320985855b5bc319ea3010800. Static audit only.

- [x] Reuse existing MetaModule component DAG and ordinary package publication for typed named MetaModule dependency closure. `install metamodule <identity>` and `install all` share one bounded graph; installed view projection consumes the same ordering. Named closure checks missing/cyclic dependencies before publication, preserves per-package publication/partial-commit semantics and returns the ordered selection. Untyped named command removed; explicit site/composition migration stays on the typed command. UserModule requests fail closed until the executable owner exists. Help, manifest, current package READMEs and native regression source updated; no tests executed.
- [ ] Reuse Snapshot.select / DependencyRegistry / ManifestSpec build validation for code providers; current manifest preflight is explicitly partial and cannot emit a manifest-selected package. No complete UserModule load/enable admission identified. Resolve prerequisites via existing owners and BOOT, no new runtime registry or dynamic mounts. Declare typed required providers, not MetaModule code class.
- [ ] Preserve pinned locked upstream lifecycle, manifest, UserCommand, Routine, WEB_REST and Port Editor contracts; document versioned 1.9 divergences. Specifically settle um.* vs u.* namespace and activation boundary; reconcile Expose dependency autostart with historical REST boot ownership, generic service identity and canonical port operations.
- [ ] Shared operations JSON: GET direct admitted read/compute/result CS via EXP (run is control, cannot serve GET); POST trusted selected routine/CS via existing TER. Snapshot map/selection and resources through admission; reject conflicts prior to write. Replace every native/override compiler consumer, not parallel registry. Preserve actual authenticated REST and deterministic #REST/?REST mapping.
- [ ] HC.EXPOSE dependency lifecycle, common port owner binding, STOPPED edit and subsequent BOOT semantics. Settle shared prerequisite stop/restart/failure ownership; proposal in audit not yet approved.
- [ ] Keep P0 shared address/resource/TER gates open. Recompose four initial packages only after owner gates, update manifests/fixtures, owner-run acceptance.

# 2026-12-29 — BOT owner and EXP continuation

Evidence: [BOT_OWNER_EXP_AUDIT_2026-12-29.md](BOT_OWNER_EXP_AUDIT_2026-12-29.md); audited baseline 1bbfcb1dc1be59f535fae3e9896852ab0f20baf2. No runtime changes/tests.

- [ ] Reuse existing BOT set/cp publication and exact delete owner guard. Consolidate IAM-qualified address construction/inverse and auxiliary input/model/prompt/tool scopes; preserve role pin, shared history owner, parent routine and SITE dependency guards.
- [ ] Move instance model profile validation from WebEngine callback to existing Q owner admission; validate exact model/digest and stream capability across writes. Explicit reset distinct from fallback. Preserve Q clear/cancel/history authority; define parent cancellation and any individual turn mutation.
- [ ] Read Q receipt directly; remove duplicate per-SiteProjection metric/job assignment, preserve real usage and stale profile checks.
- [ ] Preserve EXP exact definition lookup and read/compute/result effect ceiling; TER predicate whitelist is separate. state.eq already exists (not CAS). Shared operation map must preserve both authorities.
- [ ] Reuse actual routine_inventory/routine_document/routine_entities from DefinitionProjection (literal run closure, bounded, no execution); wire entity scope and common read admission, do not claim dynamic dispatch closure.
- [ ] Reuse existing stopped-port configuration owner with CS admission; saved port applies on subsequent BOOT. Generic dependency graph at HC.EXPOSE, validated BOOT composition; replace both old application-specific authoring/interactive projections.
- [ ] Next: locked-contract comparison and complete INSTALL dependency and operation compiler owner inventory. Keep prior P0 gates open.

# 2026-12-29 — Native MetaModule command audit continuation

Evidence: [METAMODULE_COMMAND_AUDIT_2026-12-29.md](METAMODULE_COMMAND_AUDIT_2026-12-29.md), source baseline f41369528c85d963dd9039afbf27e169e8b60fb9. Routine Editor, Chat and Studio native owners audited; no runtime changes/tests.

- [ ] Shared STATE/TER admission and restricted EXP selection; preserve expected snapshot/presence validation, selected resource limits and actual trace receipts while replacing panel-specific routes.
- [ ] Routine Editor: reuse get/set/add/cp/delete/run/run.validate/dispatch and runner/event controls. Finish generic receipt, cancellation scope, dependency/FlowChart projection; no editor-specific storage. Verify atomic move/rename and indexed-edit owner semantics where required.
- [ ] Chat: reuse literal q.send, selected parent q/QC routine, qc.status/cancel and q.live, selected Q alias commands; Q owns tools, history and usage. Complete BOT owner creation/deletion/profile/binding validation and parent cancellation/context projections; no duplicate chat pipeline.
- [ ] Studio: reuse site.edit insert/attribute/remove/reorder/move and site.open/preview/publish/tree. Remove old seed fallback, make root and draft scoping consistent with common #SITE/STATE; audit selected panel bindings and public closure.
- [ ] HC.EXPOSE: generic declared service dependencies (REST before dependent transport, shared once), configuration/port CS path, settle stop/restart/failure ownership. Keep Studio and public REST/Expose separately admitted.
- [ ] INSTALL: complete transitive dependency resolver and locked contract reconciliation; clean initial package set symbol_editor, routine_editor, chat, studio. No standalone expose required merely to compose Chat. Update tracked definitions/fixtures; owner-run acceptance; complete changed package backup after source changes.

# 2026-12-29 — MetaModule clean rebuild (owner decisions)

This section supersedes earlier MetaModule composition plans where they conflict; locked contracts remain authoritative. Reset the current MetaModule layer and rebuild from existing mechanisms, not parallel backends. Audit dependencies before removing old packages, routes, bindings and setup paths. Fresh development instance is acceptable; no legacy compatibility or autonomous testing.

## INSTALL
- Canonical syntax: `install module foo` selects UserModule; `install metamodule chat`, `install metamodule studio` select MetaModule. Remove untyped legacy syntax.
- MetaModule installation resolves declared transitive SystemModule, UserModule and MetaModule dependencies, validates canonical dependency rules, installs missing dependencies in dependency order, reuses installed dependencies. One resolver; BOOT retains activation ownership. Audit exact SystemModule provisioning/activation boundary.
- Installing definitions, consuming a composition and starting Expose services are separate actions.

## Initial packages
- Rebuild chat, routine_editor and studio first. Rename jeeves_chat to chat without compatibility alias; Jeeves is one selectable role, not an application. Chat owns reusable chat projection and routine composition, role/model selection and context/status projections.
- Studio composes Chat and Routine Editor; ultimately composes the available development editors. Layout Editor allows placement and binding of ChatViewer, CS and other projections through .tmpl. No duplicate chat backend.
- Routine Editor is a reusable MetaModule for any module with routine-defined functionality, including REST-bound operations. Its resource binding selects the actual & array; use shared symbol navigation, editing, validation, execution and trace mechanisms. No mandatory Studio dependency.
- A separate editor/test copy is ordinary symbol copy and rebinding, e.g. cp &MM.chat.send &MM.chat.send_test. No editor-specific version store or synchronization. Copying a routine does not isolate its side effects; resource bindings and authorization still apply.
- Initial acceptance target: install metamodule studio installs its full dependency closure; chat can also be installed independently.

## Expose and WebEngine
- A MetaModule may declare zero, one or multiple Expose instances and service dependencies. Studio and public projection use separate Expose instances; Studio REST and public REST select their own operations. No need to start standalone Chat WebEngine merely to consume Chat in Studio.
- Each WebEngine selects a #SITE root/subtree. Breadcrumbs and expandable #SITE hierarchy are fixed WebEngine navigation, derived from the actual symbol tree, relative to selected root. Content layout is .tmpl composition.
- Public projection may be interactive; interactivity is distinct from definition editing. Do not select Studio editing mechanisms or unrestricted CS ingress in public Expose. Enforce server-side root and mechanism boundaries including transitive routine effects; hiding UI is insufficient. Shared data and LTP, no publication copy or second engine.
- HC.EXPOSE resolves declared service dependencies on start (e.g. selected REST before WebEngine), using one generic mechanism. Audit cycles, failures, shared dependencies and stop/restart ownership before locking exact lifecycle semantics. Proposed: retain shared services while another active consumer needs them.
- No new dependencies, redundant mechanisms, fallback or autonomous tests.

## Work gates (open)
1. Audit current package/installer/registry/BOOT/Expose/REST/WebEngine dependencies and locked contracts; identify reusable mechanisms and obsolete composition code before deletion.
2. Implement typed INSTALL and validated transitive dependency resolution; remove obsolete setup paths only after equivalent provisioning exists.
3. Implement generic Expose dependency lifecycle and per-instance mechanism selection; verify public ingress cannot reach development operations indirectly.
4. Consolidate fixed SITE navigation and root-scoped projection; reuse existing .tmpl and STATE mechanisms.
5. Rebuild Chat, Routine Editor and Studio in that order; bind existing mechanisms and routines, no application-specific backend.
6. Update manifests, documentation and regression fixtures; owner runs acceptance on fresh instance. Back up complete changed MetaModule definitions with exact source provenance to the MetaModule backup repository.

Names/granularity of individual UI projections and exact service declaration schema remain design/audit items, not locked interfaces. No implementation or tests performed by this documentation update.

## P0 — Historical primitive semantics traced (2026-12-29)

[CS_CRITICAL_PRIMITIVES_AUDIT.md — follow-up](CS_CRITICAL_PRIMITIVES_AUDIT.md#follow-up--historical-runtime-typed-computation-and-map-semantics), evidence HEAD 784c30509d4b2e6c5adac570c30172db143a97c0, audit commit 721e59d6a5100a20b2a8c3e3ea6b998770c94fab. Archive new(4).zip inspected. This supersedes historical assumptions immediately below: loop initially RUN and repeats; cycle initially WAIT and waits again after each full round; autostart=0 is not initial stopped status. Historical # cycle calls undefined _call_first (no definition/import in archive system source), so do not port. Extend selected BOOT/TER mode and existing validated snapshots/scheduler/PendingOutcome; settle $/# expansion and lifecycle/BUSY scope, no new worker or persistence mirror, no INSTALL start. EXP typed slots substitute private symbol addresses; old authored resource handler can persist arbitrary side effects, unsafe for restricted GET. Retain CS/EXP owner boundary, define invocation-local typed args/scratch/result and explicit owner-authorized atomic publication (exact value vs subtree, null/empty, mount/DWH ownership), no second parser/table engine. Math computation returned typed result to old parser for state write, use existing typed Outcome/selected publisher. Maps are one read projection over canonical segment-scoped typed branch/leaf inventory; do not copy old null-as-absent, dict-as-directory, name trimming or nondeterministic sort. Historical comparison tasks now closed for these six commands, implementation decisions/gaps remain open. Next: source-level import/export/code/json/list/table/file, move/rename, binding/trigger comparison and selected registration coverage. No runtime edits/tests, locked contracts unchanged. ONESHOT_READY = FALSE.

## P0 — Critical CS composition primitive audit (2026-12-29)

Read [CS_CRITICAL_PRIMITIVES_AUDIT.md](CS_CRITICAL_PRIMITIVES_AUDIT.md). Source comparison at 5255f31019bd493ff4cf5ccd838d1b39177d3a09; owner confirmed eval, math, loop, cycle, map.structure and map.files are critical. Current EXP only supports one parameterless CS line; BASIC compute has state.eq but no math family; BOOT accepts only runner.modes=once and TER ends jobs after last step. A19-067 already specifies CP repeat modes and MP once. STATE/DWH navigation is reuse foundation, not complete map semantics. Keep restricted EXP, use explicit guarded write materialization outside GET, extend existing TER (not another scheduler), common reversible navigation for maps. Historical actual loop/cycle tick distinction, EXP scratch/typed slots, math output publication and map helpers are now traced in the follow-up above; do not mechanically restore legacy. Ordered implementation gates and source fixture anchors recorded in the audit. No tests or runtime changes.

# Current priority — 2026-12-29 session consolidation

Read [SESSION_HANDOVER_2026-12-29.md](SESSION_HANDOVER_2026-12-29.md) first. It supersedes conflicting historical development instructions, not locked contracts. MCB-009 mandatory routine composition and all remaining gates are included there. Detailed evidence: REST_RESOURCE_ADMISSION_AUDIT.md.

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

## Module and composition boundaries (owner clarification 2026-12-29)

Contract: `developer/contracts/AIGMos_1.9_Module_Composition_Boundaries_v0.1.0.json`.

- MCB-001: SystemModule and UserModule provide mechanisms; MetaModule composes admitted mechanisms. MetaModule is not a fifth code dependency class. Preserve Core, System, AIGM User and User dependency classes and command/input/adapter/backend/panel primitive types.
- MCB-002: BOT is a native system mechanism. Jeeves Chat is a MetaModule composing BOT, Q, CS controller, ChatViewer and existing STATE, TER, REST and presentation facilities; each retains its existing owner.
- MCB-003: UserModules are separate executable extensions admitted through existing manifests, build selection and dependency rules. AIGM User and User remain distinct. MetaModules may select admitted native or extension capabilities through public interfaces; no implicit grants or private imports.
- MCB-004: Compose first. Reuse existing mechanisms whenever possible. MetaModule owns declarative definitions, CS routines, operation selections, symbolic bindings, optional schema/relations, templates and style, not a private application runtime. Missing capabilities belong to the appropriate mechanism owner.
- MCB-005: Native #BOT remains native. MetaModule-specific data uses shared #MM namespace. If BOT were a MetaModule it would be #MM.BOT. This example does not settle general module/instance grammar. Preserve approved #MM.<instanceid>:operations and IAM-qualified form.
- MCB-006: One shared mount mechanism selects storage. No per-instance or IAM mounts/adapters. IAM separates processes only; AccessCore authorizes. Preserve &MM.<module>. routine prefix and shared library references. No parallel resolver or fallback.
- MCB-007: Studio composes editor MetaModules. Export reinstallable mechanism definitions separately from user data. UserModule source development and admission are distinct workflows, not implicitly authorized by MetaModule INSTALL.
- MCB-008: INSTALL prepares definitions only. Shared operations JSON serves REST registration and dispatch. GET uses restricted EXP; POST uses TER and resource BUSY lifecycle. No new runtime or dependency solely for composition.

Audit actual owners and dependencies before removing redundant implementation paths. Continue central resolver and BUSY audit. Documentation only.

## Owner decision — shared mount resolution (2026-12-29)

One common mount mechanism for all symbol families. Mounts select storage, not users, processes or instances. `#BOT.<instanceid>` / `#BOT.<iamid>.<instanceid>` and `#MM.<instanceid>:operations` / `#MM.<iamid>.<instanceid>:operations` distinguish logical instances within shared storage. IAM ID separates processes only; AccessCore remains authorization. No per-instance or per-IAM mounts/adapters, no dynamic mount provisioning by INSTALL, no restart solely to create an instance. Preserve explicit BOOT mount selection and sealed configuration. Refactor existing central resolver to support dotted instance namespaces consistently; no parallel routing or fallback. Verify full instance-qualified storage keys, exact segment boundaries, nested mount precedence, canonical resource identity and BUSY isolation, including aliases. Exact resolver grammar and compatibility with locked contracts require source audit before implementation. This supersedes the earlier dynamic mount provisioning question.

## P0 — REST resource admission audit findings (2026-12-29)

See `development/coderunner/REST_RESOURCE_ADMISSION_AUDIT.md`. Parser accepts approved dotted names; STATE # routing requires declared colon-boundary mounts. AC-free resource_identity exists; physical aliases and shared input slots require protection. TER contracts support lifecycle reservations; retain queued reservations on stop/reload. Next audit mount provisioning, target identity, composition wiring and complete regression inventory. Hierarchical conflict rule is proposed, not approved. Documentation only; no tests.

## P0 — resource BUSY lifecycle and operations address (owner approved 2026-12-29)

Canonical operations map: `#MM.<instanceid>:operations` or `#MM.<iamid>.<instanceid>:operations`. IAM is process separation only. Same JSON for INSTALL registration and dispatch.

Reserve the canonical target resource before POST STATE write. BUSY => HTTP 409, no write or event. Hold across existing TER event queue, runner queue, active job and PendingOutcome; release on terminal success/failure, failed admission, confirmed cancellation or discarded queue entries. Do not release live work. Save/delete of same resource conflict; different resources may proceed independently. No extra queue, scheduler, retries or fallback. Preserve REST-DIRECT-003 completed-write semantics.

Audit evidence at ce78dab: rest.py _busy ends at HTTP return; TER engine.py queues routine and actor but not request input; runner_step, event_step and stop expose lifecycle points; rest_http_cp.py uses cooperative HTTPServer. Refactor estimate 115–240 changed source lines including shared operation JSON, excluding tests/docs; not measured. Audit composition wiring, canonical target derivation (including overlapping targets and shared route input slots), atomic reservation and all terminal paths before coding. Verify parser/STATE address compatibility. Existing dispatch unchanged unless audit proves otherwise. Add owner-run regressions for conflict before write, distinct resources, deferred completion, admission failure, stop/flush, authorization failure and multiple REST bindings. No autonomous tests.

## P0 — shared REST registration / dispatch definition (owner decision 2026-12-29)

SSOT: `developer/contracts/AIGMos_1.9_REST_Operation_Primitives_v0.1.0.json`. One JSON operation -> single CS line map serves both INSTALL REST registration (keys) and existing dispatch (values). Resolve native/custom at install; no separate override registry, duplicated binding format, runtime resolver or fallback. Existing implementation is transitional, not target.

Implementation order:
1. Audit INSTALL, REST/EXP, dispatch, TER and regression dependencies; verify read-only GET and actor/effect boundaries. Choose exact file and symbol address using existing mechanisms.
2. Finish native primitives (search, move, rename, reorder, pause only where genuinely supported); keep validation independent.
3. Replace rest_operations native/override shape with shared map; validate routine references, operation keys, effects and ownership. Register only selected keys; retain existing event admission and completion distinction. Resolve request-local selection/input isolation before concurrent use; no payload-selected CS or mutable public action maps.
4. Remove superseded registration/override paths and tests; preserve locked contracts. INSTALL prepares definitions only, REST starts before WebEngine.
5. Consolidate BOT scope references and CS/ChatViewer; audit instance naming readiness (#BOT.<instanceid> and #BOT.<iamid>.<instanceid>, IAM only process separation, not ownership or authorization). Verify parser separators before changing grammar.
6. Only after primitives and shared binding mechanism are complete, compose MetaModules and Studio. Export mechanism as reinstallable package, user data separately. Original library packages remain reinstallable.
7. Update regression coverage and handover; owner runs tests. No autonomous testing, no legacy/fallback, no new dependencies.

Earlier conflicting implementation plans below are historical, superseded by this decision. Documentation only.

## Owner clarification — BOT scope references (2026-12-29)

`#BOT:jeeves:T = #T:jeeves` and `#BOT:jeeves:MCP = #MCP:jeeves`. BOT stores symbolic scope references only; Q resolves current collections on every invocation under existing authorization. Shared scopes and explicit rebinding are supported; no copied collections or fallback. This resolves the binding value question in BOT-005. Implementation audit remains pending; no tests run.

## Owner decision — BOT and chat composition (2026-12-29)

See `developer/contracts/AIGMos_1.9_BOT_Chat_Composition_v0.1.0.json`. Q receives #BOT:<id>; tool and MCP bindings are #BOT:<id>:T and #BOT:<id>:MCP. CS controller owns its associated chat histories and can select multiple admitted chats via Settings/Select; ChatViewer is a reusable projection. Use existing routine registration and dispatch, no parallel binding registry or chat router. Audit existing Q/BOT contracts and implementation before consolidation; exact binding value schema remains open. Documentation only, no tests run.

## REST primitive implementation — 2026-12-29

- [x] Explicit v2 `rest_operations` registration, native fixed operands or an owned EXP/event override, compiled by INSTALL into the existing EXP/TER resources.
- [x] Exact package-selected GET and POST route admission in canonical REST, same selection used for REST SITE panels.
- [x] Native defaults for 15 operations (see the unlocked REST primitive contract); explicit overrides may use existing `dispatch`. No new CS commands.
- [ ] Native search, move, rename, reorder and pause require actual owner capabilities; override-only until then.
- [ ] Owner local acceptance of native save, EXP read, dispatch override, rejected unsupported pause and unregistered routes. Test source updated; no tests executed.
- [ ] Native event runner activation remains explicit (`run.start <module>:rest_<operation>`). INSTALL does not start anything; do not mistake event admission for completion.
- [ ] Concurrent same-route submissions need explicit snapshot/serialization design under the existing REST direct-event contract.
- [ ] MetaModule compositions and WebGUI operation migration deferred.

## Owner decision — native REST operation primitives (2026-12-29)

See `developer/contracts/AIGMos_1.9_REST_Operation_Primitives_v0.1.0.json` (UNLOCKED). The 20 primitives are REST operations, not CS commands: list, browse, open, new, edit, save, delete, search, replace, copy, move, rename, reorder, validate, refresh, import, export, play, pause, stop. Each MetaModule registers only the operations it uses; shared native implementation or explicit override through admitted composition, never fallback. Independent validation and existing authorization/owner boundaries apply. Transport only where supported. Reconcile manifest grammar and native bindings with existing REST contracts; no parallel dispatcher. This is a documentation decision, not a claim that all primitives are implemented. No tests run.

## Native editor operation composition — 2026-12-29

See `developer/contracts/AIGMos_1.9_Native_Editor_Operations_v0.1.0.json` (UNLOCKED). Declarative overrides of built-in action slots through installed REST event declarations remain open; the shared operation composition and existing declared custom REST actions are available.

Owner direction: native save, edit, delete, replace, search (and list) are available for ordinary modules; explicit MetaModule actions may define different semantics. No duplicate command or fallback on failure. Shared Definition Editor takes one `operations` composition: `list`, `edit`, `save`, `delete`, optional `searchItems`, `search`, `replace`. Native WebGUI search filters the admitted inventory; literal find/replace operates on projected draft text or each array item, keeps item positions, and has no STATE access or auto-save. Read-only projections can search but cannot replace. Module-specific overrides are explicit selected callbacks, never dynamically loaded from browser payload; declared custom REST event actions continue through the existing admitted MetaModule routine path.

SITE definition collections now use the same `list` and `item-<hex canonical name>` read selection for symbol, prompt, routine, Tool and MCP editors; same save/delete mutation envelope as before. Caller panel identifies validation and data projection. No new CS command: list uses ls, edit uses cat/get, save and persisted replacement use set, delete uses delete. Search is bounded to already selected list/current draft; no new cross-STATE search authority. Specific chat prompt selection, tool discovery, routine binding and custom actions remain distinct operations. Prior per-editor read routes removed. Source fixtures updated; no tests executed.

## Shared basic operations and caller delegation — 2026-12-29

Implemented: all owned SITE definition panels use `save` and `delete` with the same mutation envelope (`{name,value}` / `{name}`; symbol editor retains required revision preconditions). The admitted route identifies the calling panel and selects its validator/resolver. Neither a browser-supplied module nor an arbitrary CS target grants authority. The common mutation path issues one existing `set` or `delete`; validators return the authorized target and native value, never write. This is the general-purpose implementation for built-in MetaModules; module-specific action semantics remain in their declared REST events/routines, not in WebGUI.

BASIC publication selects an optional validation/normalization function by target symbol namespace before ordinary STATE publication or a necessary owner operation. Tool, MCP, role and layout draft validation are separate from writes. Removed the redundant CS Tool/MCP/SITE save entrypoints and `state.copy` compatibility command; use `set` and `cp`. Updated command/module manifests, build roots, existing routine sources and owner-run fixtures. `site.publish` remains distinct: publishing a draft is not saving a draft. Routine publication and BOT owner operations retain their required authority/TER boundaries. No new dependency, fallback route, or runtime alternative. No tests run.

## Studio entity routine flow — 2026-12-29

Implemented in the shared definition editor: explicit entity selection from installed module records and native `&MM.<entity>.` namespaces, plus System RO. Studio displays only selected namespace and seeds the new routine name with its prefix. Direct native CS remains the authority for routine symbols. The existing Studio and Jeeves routine read operations now return exact ordered `lines` and literal `run &...` call documents, recursively resolved through restricted CS `cat`; cycles/unavailable references/projection bounds are explicit. Jeeves expands only its selected routine inventory and RO System Library references; unrelated entity references remain opaque. The common WebGUI array widget displays editable command boxes with expandable read-only nested calls, uses its existing array save/delete controls, and refreshes the projection after publishing. Unsaved new run lines have no expansion until saved. No graph persistence, interpreter, additional REST route, dependency, or writer. Entity selection is a Studio presentation boundary, not a new authorization mechanism. System library is read-only. Source fixtures updated within existing owner-run suites; no tests executed. Next: finish panel REST routine conversion and entity-specific composition/schema editing, then owner local acceptance.

## Owner decision — native routine LIB and MetaModule namespace (2026-12-28)

**Current Q/QC-only source closure:** the separate retired inference family is absent from runtime. Earlier dated pending-removal notes are historical. See the latest source-closure section below.

See `developer/contracts/AIGMos_1.9_Routine_LIB_MetaModule_v0.1.0.json` (UNLOCKED). `&` routines use existing LIB, hierarchical directories and terminal `.cs` files, one CS command per line; omit `.cs` from symbolic addresses. Routine body is a zero-based ordered array. MetaModule-owned routines use `&MM.<module>.` prefix, e.g. `&MM.chat.main`; Studio generates it and scopes the inventory. No parallel persistent routine store. `install all` prepares definitions only; explicitly start REST, then WebEngine. Exact path grammar and migration remain audit gates; no runtime changes or tests. This supersedes conflicting older development naming/storage examples, not locked contracts.

## Latest entity composition and persistence direction — 2026-12-28

Read [ENTITY_COMPOSITION_PERSISTENCE_AUDIT.md](ENTITY_COMPOSITION_PERSISTENCE_AUDIT.md) before further Studio/KE work. Owner direction: entity-scoped routine composition, simple nested semantic node projection, Chat reference vertical, reusable System Library routines, declared REST feedback, optional schema-owned data store with relations. Existing PSQL/CW adapters and DWH CWAccess verified in source; upstream KE SQL, production wiring, schema lifecycle and canonical compatibility remain audit gates. No tests run.

## INSTALL-owned EXP and REST event selection — 2026-12-28

Source implemented; owner-run acceptance pending. Existing version-2 install plans optionally declare `expressions` and `rest_events`. No new installer, CS command, endpoint registry, or runtime dependency.

Example for an explicitly selected package named `example` (merge these fields into its actual install.json):

```json
{
  "expressions": {
    "?REST:example:result": "expressions/result.cs"
  },
  "rest_events": {
    "/rest/example/apply": "example:apply"
  }
}
```

- The package's existing `events` must declare `example:apply`, with its existing runner/routine target. Native expression source is exactly one nonempty CS line in the package's expressions directory, e.g. `get $example:result`. Targets must be owned `?example:...` or `?REST:example:...`; route must be `/rest/example/...`. Package addresses use unambiguous ASCII segment names (no dotted document-member aliases). Explicit installed definition ownership and read/compute/result effect are checked against the selected sealed CS registry without executing the expression. Runtime still enforces the existing EXP restricted effect ceiling.
- Configure the existing EXP LIB source as documented previously; INSTALL writes missing definitions via that same selected adapter, not an independent store. Differing existing content is rejected, not overwritten. The existing `$system.install:modules` record stores the plan, and boot validates admitted definitions from the selected library rather than re-reading package source. No implicit package discovery.
- Existing view-only v2 packages can opt in using `install <module> composition` (or existing `site` migration for a published SITE): additive expression/event binding and previously absent routine activation only, no removal or silent replacement. Version-1 and other unchanged plans use their same install contract. Ordinary install remains exact/idempotent.
- For ordinary loopback # REST, explicitly configure the instance field `"rest_modules": ["example"]` instead of `post_events`. The two ownership selections are mutually exclusive. The existing REST binding reads the selected installed package maps once at listener start; no request-time route registration or package auto-discovery. Uninstalled or undeclared packages fail closed. Restart the listener explicitly to select newly installed additive bindings. Existing config-specified post_events uses the same canonical Rest mapping.
- Use `install example`, `run.start example:apply`, `expose.start >rest` through local CS/boot.cs as appropriate. POST writes #REST:example:apply and emits only the declared event; GET evaluates ?REST:example:result. HTTP success indicates admission, not asynchronous routine completion. No arbitrary request-body CS execution.
- New owner-run fixture METAMODULE.rest_bindings covers additive migration, invalid expression effects, foreign path rejection, preserved existing definitions, event -> actual TER routine, and restart without package source. No autonomous test execution.
- Still open: migrate actual existing panel actions to these bindings in complete package closures; Expose manager package, FlowChart and Jeeves graph, and Q/QC/MCP/#T work. Existing SITE/Definition callback actions have not yet been removed. No actual MetaModule package modified by this infrastructure commit, so no backup-package update required.

# OneShot execution worklist — original architecture (2026-12-28)

Authority: [ORIGINAL_WEBENGINE_ARCHITECTURE.md](ORIGINAL_WEBENGINE_ARCHITECTURE.md). Baseline a9ac80475c2b3e72573e0cdd894f8a2ddd5467c9. Checked items denote source implementation only; runtime acceptance exclusively by owner.

- [x] Correct HTTP transport ownership and source-closure metadata: independent detached public HTTP library, independent existing cooperative REST transport; do not make static/WebEngine depend on REST or authoring.
- [x] Select existing EXP and REST in ordinary local CP configuration; explicit definition source, loopback-only REST, explicit $/# selection, #REST storage required for POST, exact trusted event bindings. No new command or raw CS HTTP ingress.
- [x] Correct BOOT/Expose lifecycle so boot.cs can explicitly start services, configured boot_order still starts after script provisioning, no duplicate start; preserve hard-fail, cleanup, and AC script restrictions. Project successful CS outcomes into existing local console buffer without recording secrets.
- [ ] Migrate SITE/Panel application actions to canonical REST symbolic bindings, expressions and package-owned event/routine definitions; remove superseded request handlers and arbitrary CS ingress in same change. Preserve guards and all user data.
- [x] Implement INSTALL expression handling and package-owned REST event binding admission through existing LIB / EXP / CS / TER, explicit listener selection and additive migration. Owner acceptance pending.
- [ ] Compose Expose management as actual MetaModule, with routines, expressions, events/runner ownership; remove replaced management projections only after complete composition.
- [ ] Implement shared FlowChart Routine Editor based on existing WebGUI nodes/links; Jeeves active routine closure, TER trace, RO/RW and exact CS round-trip.
- [ ] Finish Q/QC/MCP/#T and prompt resolution vertical against actual traces; delete replaced legacy mechanisms, do not infer cause from model response.
- [ ] Update owner-run regression fixtures, verify changed package source provenance and one-way backups. No autonomous test execution.

> **Owner reaffirmation — 2026-12-28:** Read [ORIGINAL_WEBENGINE_ARCHITECTURE.md](ORIGINAL_WEBENGINE_ARCHITECTURE.md) first. Original architecture restored as audit baseline: WebEngine = #SITE + STATE; panels use WebGUI and one canonical REST Expose; MetaModules own application routines, EXP and bindings. No application-specific WebEngine backend. Expose management is a MetaModule. Jeeves Routine Editor exposes the actual active routine closure and TER trace using the shared FlowChart mechanism. The correction worklist in that document takes precedence over conflicting older development notes, not canonical contracts. Implementation and owner acceptance pending.

# HTTP ingress consolidation — 2026-12-28

REST remains a single Rest/AuthenticatedRest mechanism. Interactive SITE uses cooperative REST bindings; detached public WebEngine and static HTML now share PublicHTTPServer/PublicHTTPBinding in rest_http_cp.py. Removed duplicate public server and lifecycle implementations; retained separate content handlers and cooperative REST scheduling/authentication boundaries. Further audit: common request/response primitives and locked contracts before merging any handlers. No autonomous tests; local REST, static and WebEngine regression acceptance pending.

## 2026-12-28 — Systemprompt editor identity / save repair

Local Errors report: browser `Invalid definition name` during Load; five `REST_EXECUTION` responses at `prompt_save`. The report does not include the submitted name or selected collection, so the exact cause of those five rejections cannot be confirmed from it. Source-confirmed defects repaired: bare/aliased names changed identity between save and inventory; new short names ignored the selected collection on the server; editor and owner name checks differed; adding/binding a prompt in a popup did not refresh the composer selector.

- Full symbolic identity throughout SITE Prompt Editor, read, save, delete, bind, inventory and composer selection. Remove the alternate `prompt-` read and synthetic `system:` / `user:` aliases. The UI expands a short draft name once to the explicitly selected writable collection, **before** sending it; backend accepts exact refs only. Default writable root is `#P:bot:systemp`; `$` collections have one leaf and `#` collections can have nested leaves.
- Preserve system read-only libraries and generic symbolic editor ownership boundaries, including model/input and protected namespaces. Built-in prompt libraries require the exact configured mount for CS get/set/delete and Q/QC reads; never write into the broad #P mount instead. If missing, stop runtime and use existing `python3 AIGMos.py --setup-editors`.
- Prompt save checks exact symbol inventory before reading existing text, so a new leaf is not reported as a missing-state failure. Known validation failures now record PROMPT_NAME, PROMPT_READ_ONLY, PROMPT_TEXT, PROMPT_COLLECTION, PROMPT_BOUND or PROMPT_MOUNT in the existing Errors buffer. HTTP still uses its existing generic REST envelope.
- Native regression sources updated for full identity, flat/nested collections, denied scopes, protected owner and exact mount. No runtime tests executed. Local operator test group is `test metamodule` (lowercase); TEST_GROUP from the report means an unselected group, not a failing test case. REST_PATH remains separately unconfirmed.

Manual acceptance: pull/restart, reload browser, System prompts → New → name `jeeves_local` (default #P:bot:systemp) → Load → enter text → Save → Bind to chat. Confirm full identical symbol in editor and composer dropdown. Select custom `$custom_prompts` or `#P:custom_prompts`; repeat. Do not overwrite existing prompts or broaden MCP grants. No MetaModule package changes.

# P0 — Remove remaining MCP/BOT legacy composition

Status: PARTIAL IMPLEMENTATION; owner local acceptance and persisted legacy reconciliation open. Baseline: 3feb49a452f4b8e9e2b1a12b47f2cc9bf01d963d.

## Evidence (local diagnostic report, 2026-12-28)
STATE_MISSING: State entry does not exist: $jeeves_chat_mcp:input; CS.BASIC, get, invocation 42. REST_PATH also recorded, causal relationship unproven. MCP list_files previously completed successfully. Source audit found automatic composition removed from SITE/WebEngine, but existing BOT definitions and parent routines survive installation; local_parent_routine validates final Q, parent_run executes stored routine. Default Jeeves chat.cs is simply q #BOT:jeeves_chat $jeeves_chat:input. Exact local persisted caller remains to be verified.

## Explicit deletion UI requirement (owner decision)
- [x] Provide a visible Delete action for selected BOT/chat definitions in the shared editor, including obsolete generated MCP BOTs. Reuse the canonical owner deletion path and existing authority checks; no special legacy-only runtime mechanism.
- [x] Require explicit confirmation identifying the selected object and affected bindings. Preserve chat history and unrelated MCP definitions by default; reject or explicitly resolve active dependent bindings before removal. Refresh inventory after successful deletion; report failures through shared Errors UI.
- [ ] Never automatically delete user objects based on naming. Verify deletion from UI on existing and clean installations; no autonomous test execution.

## Implemented — selectable BOT removal (2026-12-28)

- Jeeves chat navigation exposes Delete for non-default admitted BOTs; Studio chat editor uses the same shared WebGUI confirmation popup and existing `delete #BOT:<identity>` CS operation. No new CS command, generator, cascade or runtime migration.
- BOT owner deletion checks exact mounted declaration, idle Q/QC/parent execution, other BOT history bindings, configured interactive SITE defaults and published explicit instance bindings. Only the exact SQLite declaration is deleted; history, system selector, model override, scopes, routines and prompts remain. An invalid or non-admitted declaration can be inspected through Studio, independent of chat admission.
- New human BOT writes reject explicit legacy `tools`/`mcp` lists. Existing persisted declarations are still visible for explicit repair; old nonempty lists remain fail-closed at inference. The optional scope fields still select editor ownership and native role authorization; their removal is not claimed complete.
- Regressions added for selected route deletion, default and shared owner protection, active Q rejection, preserved history/routine and denied new turns. No tests executed.

### Local operator reconciliation for STATE_MISSING

1. Inspect `get #BOT:jeeves_chat` and its selected routine with `get <routine>` (the value of the `routine` field, if present). Inspect any nested routines shown in the trace. Identify the actual caller of `$jeeves_chat_mcp:input`; do not recreate the missing input.
2. In Studio Chat Editor, remove obsolete explicit tools/mcp fields from the selected declaration only after inspecting the original selected grants. Preserve any intentional narrower authorization. In Routine Editor, explicitly repair the selected parent and nested stages, not unrelated custom routines. A direct canonical stage for an intentionally selected whole MCP scope is `qc.e4b #BOT:jeeves_chat:mcp_result #MCP:jeeves_chat $jeeves_chat:input`; the final command is `q #BOT:jeeves_chat $jeeves_chat:input`. Use a configured QC alias; bind the result symbol in the selected trusted prompt if final Q needs the QC output. If direct Q is intended instead, the chosen trusted systemprompt explicitly includes its approved #MCP scope and the parent remains the original Q command. Neither path auto-creates a chat.
3. After the selected routine and prompt are correct, use Delete on verified redundant BOT entries. The old history is retained; inspect copied MCP definitions, routines and prompts separately before removing any. Never decide from a suffix alone.
4. Send a local read-only MCP request; verify actual request-tools inventory, tool call success and final response, plus preserved history. No local persisted state was available here, so no automatic correction or deletion of those objects has been performed.

## Ordered implementation checklist
- [ ] Inventory all readers/writers/validators/tests of BOT tools/mcp/tool_scope/mcp_scope and generated MCP stage bindings, including AIGMos.py local_chat_store, inventory, prepare_install, local_parent_routine, parent_run, SITE/definition projections, Q/QC and package definitions. Compare locked contracts before editing.
- [ ] Identify actual persisted legacy artifacts by structure and provenance, not suffix alone: generated BOTs, input references, copied scopes, parent/stage routines, wrapper prompts, active selectors. Preserve legitimate user-created objects even if names resemble generated ones.
- [ ] Implement explicit one-time cleanup using existing storage authority and validation; inventory and preserve user histories, original MCP definitions, prompts and custom routines; do not broaden permissions. Repair only verified generated bindings to canonical equivalents; ambiguous cases require operator resolution. No permanent migration fallback or legacy runtime path.
- [ ] Remove redundant BOT tool grants/scope fields and their consumers where superseded by JIT, including installation defaults and editor controls; preserve role/AC authorization and locked contracts. Q resolves trusted dynamic systemprompt each invocation; QC accepts explicit scopes and arbitrary output, without chat admission or auxiliary BOT. Shared typed tool payload composition only.
- [ ] Remove obsolete generators, handlers, selectors, validators, imports and fixtures; verify absence of live references. Never recreate $jeeves_chat_mcp:input as a workaround. Keep normal user-defined QC routines supported.
- [ ] Verify default Jeeves routine remains q #BOT:jeeves_chat $jeeves_chat:input; optional explicit QC uses main input, e.g. qc #BOT:jeeves_chat:mcp_result #MCP:jeeves_chat $jeeves_chat:input, followed by Q only if deliberately composed. No automatic stage generation.
- [ ] Update regression fixtures for clean install and upgraded persistent state, repeated cleanup safety, preserved histories, exact scope boundaries, denied grants, live prompt changes and actual provider tools payload. Do not execute tests autonomously.
- [ ] Local manual acceptance: existing installation and fresh install; save MCP, send Jeeves message, verify actual tool call and result, no generated BOT or missing input, Errors report. Investigate REST_PATH separately if reproduced.
- [ ] Update handover/contracts documentation; commit to coderunner; one-way backup complete changed MetaModule packages with source commit/blob IDs.

Constraints: NO_LEGACY, NO_FALLBACK, NO_PARALLEL_MECHANISMS, NO_NEW_DEPENDENCIES, NO_AUTONOMOUS_TESTING, PRESERVE_LOCKED_CONTRACTS, PRESERVE_USER_DATA. AIGMos-1.9 is SSOT. No blanket suffix-based deletion, no silent grant expansion.

---

> **2026-12-28 JIT implementation:** [JIT_LOCAL_ACCEPTANCE.md](JIT_LOCAL_ACCEPTANCE.md) records source changes, explicit local migration and manual acceptance. No runtime tests executed. Native standalone role authority and AC ordered scope remain fail-closed; formal CW review pending.

## ACTIVE IMPLEMENTATION — 2026-12-28

Execute JIT_IMPLEMENTATION_WORKLIST.md in order. It consolidates D-01–14 and supersedes conflicting older tasks. Local implementation approved to begin; no runtime changes yet.

## 2026-12-28 — remaining dependency audit

Read JIT_REMAINING_DEPENDENCY_AUDIT.md D-10–14. Local Ollama implementation path mapped. Provider stream mismatch confirmed; preserve selected profile and fail closed for unsupported combinations. AC ordered scope integration, actual migration inventory and canonical correspondence remain explicit gates. Implement dispatch and coherent local JIT path; preserve mapped regression coverage before QT removal.

## 2026-12-28 — dependency audit findings

Read JIT_DEPENDENCY_AUDIT.md (D-01–09). Dispatch path confirmed: basic registration + existing TER.run_once, preserve PendingOutcome. Q/QC core blockers and legacy stage consumers identified. Remaining exhaustive consumer/AC/provider/test mapping and migration gates are listed in audit; do not claim full OneShot readiness yet.

## 2026-12-28 — CS dispatch (owner decision)

- [ ] Add one universal CS command, working name `dispatch $selection #actions`; see CS_DISPATCH.md. Resolve both symbols JIT, select JSON value, delegate one CS command to existing Runner. Routine values use `run &routine`; direct commands remain direct. No Runner changes or new architecture. Check name/registration and existing error conventions; preserve authority. Local manual acceptance: direct command, routine, changed mapping, unmatched value and denied command. No autonomous tests.

## 2026-12-28 — P0: JIT Symbolic Memory / Q-QC consolidation (latest owner decision)

Read JIT_SYMBOLIC_MEMORY.md first. This supersedes the older BOT scope/list implementation plan below and conflicting TOOL_ROUTINE_COMPOSITION.md sections.

- [ ] Audit current CS grammar, QC output target and alias selection, Q dynamic prompt selection, typed symbol resolver, nested prompt provenance, ToolTask, ToolDispatch, provider schemas and authority end-to-end against locked contracts.
- [ ] Implement shared typed JIT resolution: QC explicit #MCP/#T arguments and prompt; Q dynamic systemprompt references. Resolve each invocation; exact segment scope, valid leaves only, exclude derived .tools, preserve selected remote tool names, schema/dispatch mapping and bounded execution.
- [ ] Ensure stateless QC writes arbitrary admitted output symbol without BOT/chat creation. Separate explicit chat admission from BOT/inference definitions; preserve history and settings.
- [ ] Remove automatic MCP stage composition UI/action/route/handler and definition copying; retain generic symbol editing, existing TER and manually composed routines. Remove redundant BOT scope/list fields and all consumers after contract audit. No fallback or parallel mechanism.
- [ ] Plan explicit migration of existing generated BOTs, copied scopes, routines and prompts; do not delete user data or silently broaden old grants. Flag conflicts for owner.
- [ ] Verify prompt data cannot grant tools, exact scope boundary, malformed/missing definitions fail closed, role/authority checks and model-output isolation; distinguish empty workspace from absent tools.
- [ ] Complete symbol audit (? |, mounts, consumers, array deletion, role mapping); consolidate projections without changing storage semantics indiscriminately.
- [ ] Update affected docs and regression fixtures; local manual acceptance only: QC arbitrary output, Q live prompt edit, scope add/remove next call, both tool types, no extra chat, unchanged history, no copied definitions, actual request/dispatch trace. Back up changed MetaModules after implementation.

## 2026-12-28 — P0: BOT capability scope resolution (owner decision)

**Supersedes earlier explicit per-instance MCP binding-list plans.** The owner confirmed that `#MCP:jeeves_chat` alone is the capability scope: all valid MCP instances beneath it are available. No duplicate BOT `mcp[]` selection is required. Apply the same scope-based principle to native `#T` tools subject to locked role/authorization contracts; verify that extension before changing those contracts.

### Evidence
- Local discovery succeeds. `ls #MCP:jeeves_chat` returns AIGMos, AIGMos.tools, fsmcp, fsmcp.tools.
- `#MCP:jeeves_chat:AIGMos` stores loopback port 9997 /mcp and selected list_files, read_file, search_files; its .tools projection returns the same names.
- Active routine is `q #BOT:jeeves_chat $jeeves_chat:input`. Actual first model request has no tools.
- BOT root is an object; direct reads of both :tool_scope and :mcp_scope return STATE_MISSING, so these reads do not prove absent object fields. Root output was truncated.
- At audited HEAD 8867b4eb6660a0eaaa854dd782ef6b486772308f, AIGMos.py validates scopes as editor ownership and separately validates explicit tools/mcp lists. ToolTask already owns bounded tool execution. Exact runtime selection path still requires audit.

### Implementation worklist
- [ ] Audit BOT owner admission, persisted definition, Q/QC selection, ToolDispatch, MCP adapter and Ollama request construction end-to-end; check locked contracts and dependency rules before editing.
- [ ] Resolve valid MCP instance definitions from the selected BOT mcp_scope through existing guarded symbol enumeration/read. Exclude .tools projections and non-instance entries; respect each instance's selected tool names, schema, live authorization and loopback endpoint restrictions. Never broaden outside scope.
- [ ] Resolve at next admitted turn, not boot; preserve existing pinning, bounded selection, authority rechecks and fail-closed behavior. Empty scope is valid; malformed or inaccessible selected definitions must not silently become empty.
- [ ] Remove redundant BOT mcp list validation, authoring, runtime selection and stale documentation; plan explicit owner-safe migration preserving history/settings and flag any old narrower grants before broadening. Audit native tool_scope similarly; retain locked role grants unless explicitly authorized to change them.
- [ ] Reuse existing Q/QC ToolTask and dispatch, no new CS commands, fallback, parallel runtime or dependencies. Keep existing chat routine and independent stage composition.
- [ ] Update existing regression coverage for two MCP instances, selected names, metadata exclusion, scope isolation, add/remove between turns, malformed definitions, authorization changes, empty scope and actual provider tools/call trace. Do not execute tests autonomously.
- [ ] Operator acceptance: pull/restart as required, run existing regression suite manually and confirm Jeeves actual request contains tools and successful read-only MCP call. No model text as proof.
- [ ] Update handover/contracts documentation as applicable; back up complete changed MetaModule packages with source identifiers after implementation. AIGMos-1.9 remains SSOT.

Status: documentation only; implementation and local acceptance pending.

## 2026-12-28 — explicit parent routine ingress

- [x] Selected BOT routine on q.send, existing TER nested stages, private literal delivery to ordered QC and final Q, queue exclusivity during parent, clear/cancel and live/trace projection. Runtime acceptance pending.
- [x] Verify complete Jeeves Chat package source backup: 14/14 blob match, destination f3eb090af8c5b665f7fa55974c201c65fe62fea0.
- [ ] Dedicated Chat Editor routine picker (owner can already edit BOT JSON), remaining legacy removal/event-runner trace and owner runtime acceptance.

## 2026-12-28 — declarative SITE popup implementation

- [x] Declarative named popup destination on SITE button, actual projected target only, generic WebGUI popup binding, full-page or individual panel composition; replaced chat_actions and independent export access. Jeeves requires explicit `install jeeves_chat site`. Complete package backup to be verified separately.
- [ ] Automatic parent routine composition, event-runner trace, remaining legacy removal and operator acceptance.

## 2026-12-28 — selected general Symbol Editor / Viewer

- [x] Correct undeclared optional Q import in Web Authoring using shared SYMBOL_SYNTAX.
- [x] General selected RW projection and common RO/RW collection UI, using existing CS operations with scope and stale snapshot checks; specialized owner domains retained.
- [ ] Generic declarative popup wiring, parent chat routine composition and remaining legacy removal. Operator acceptance pending; no tests executed.

## 2026-12-28 — shared ordered-array projection

- [x] Shared indexed array draft editor for Studio/Jeeves routines and read-only array view. Native push/splice; existing CS publication and TER validation remain unchanged.
- [ ] Generic arbitrary RW symbol projection, automatic parent routine binding, universal declarative SITE popup wiring and remaining legacy removal.

## 2026-12-28 — prompt collection and resolver implementation

- [x] Explicit selected #/$ text collection in System prompts and shared Studio BOT inventory. Existing owner validation and CS writes; no new dependencies. Bounded shared role-prompt resolution used for local BOT selected system source in Q/QC; missing references fail closed. Explicit empty selection remains valid.
- [ ] Native indexed array projection, fully declarative SITE popup wiring, automatic parent routine ingress and complete remaining legacy removal. Operator acceptance pending; no tests executed.

## 2026-12-28 — implementation status (partial; owner acceptance pending)

- [x] Direct CS-composer actions, shared WebGUI dialog, no Context action: `a77e3f19203f62cbff4917b40d0f96cfdbc6e48d`.
- [x] Explicit BOT native/MCP capability bindings via existing owner writer, selected model streaming controls and actual q.live Thinking projection: `d353044ead1e94c6a3367064fd7a1c2b2bf08b2e`.
- [x] Shared WebGUI collection tree/list and breadcrumbs for definition editors and selected non-chat RO symbolviewer; restricted existing ls/cat: `cb5c67a7deca70035290cf536e975fd109193f49`.
- [x] Actual TER once-mode raw dispatch trace, selected human CS panel dialog. This commit.
- [ ] General declarative #SITE popup bindings and custom selectable #/$ prompt roots, keeping owner authorization. Shared native indexed & mutation and complete editor consolidation.
- [ ] Automatic parent q.send routine composition, independent MCP/#T stages, full tool vertical local acceptance, event-runner trace, and remaining legacy removal. Do not equate model response with runtime error root cause.
- [ ] Finish systemprompt resolution using existing authority-bound mechanism before Q/QC execution. Current local BOT Q/QC share selected prompt path and only expand admitted BOT memory references. Preserve the existing owner checks; do not broaden symbol reads implicitly.
- [ ] Operator tests locally; no autonomous execution. Review capability binding, true-stream UI, selected RO inventory, routine trace, and popup navigation. No new dependencies/locked contract edits or MetaModule package edits in these increments. Existing package backup remains as verified previously.

## 2026-12-28 — fundamental symbol projection (OPEN)

Owner requires common Symbol Editor/Viewer as the base projection for #/$/& and all specialized editors, Systemprompt and Routine first, with no legacy runtime solutions left behind. Active new work package: [SYMBOL_PROJECTION_CONSOLIDATION.md](SYMBOL_PROJECTION_CONSOLIDATION.md), including ordered audit, migration, deletion, chat Thinking/TER trace, systemprompt resolution and outstanding MCP/#T vertical. Existing legacy-removal and operator acceptance gates remain applicable. Implementation started; latest status above supersedes this initial checkpoint.

## 2026-12-27 — canonical local chat admission slice

Source commit 1fc92cdf3e1219b834a50d20497658b47ce12f1d. Local runtime rejects #CHAT bindings and interactive SITE selection without BOT SQLite before mounting. Stateless Q/QC and Q-free profiles remain selected independently. Local chat inventory admits only persisted #BOT declarations; no unmounted package seeds, automatic BOOT migrations or #CHAT owner writer. Explicit stopped-runtime migration is the only reader of legacy declarations/history. New owner declarations require canonical BOT root and ROLE reference. Local Q/QC system selector path is BOT-only. Existing $Q selector alias remains selection-only; no legacy history lookup.

Jeeves package now declares #BOT:jeeves_chat and #ROLE:system:jeeves; native routine selects #BOT root. Chat Editor package target #BOT; Q-free Studio omits chat editor, retaining its existing independent memory/editor behavior. Existing separate installation roots need updated package sources before ordinary explicit install/upgrade. Native regression source now starts with BOT SQLite, uses canonical Q history and current system-prompt names; historical migration fixture constructed offline from exact data instead of starting removed runtime. AST syntax checked, no runtime tests executed.

B1/B2/B4/B5/B6 remain partially complete: old basic-store model overrides and earlier history keys still exist (not used as chat-history fallback), protected/static Chat/service routes and development/coderunner/expose.py remain, the retired family was still active at that historical checkpoint. Source review and operator acceptance pending. Historical contracts unchanged.

Package backup: complete changed package source identities at 1fc92cdf3e1219b834a50d20497658b47ce12f1d; target Th3Hypn0tist/AIGMos-metamodules main. Attempt to synchronize complete Jeeves Chat and Chat Editor package directories plus provenance was rejected by approval enforcement for cross-repository disclosure; no backup write performed. Requires explicit operator approval. SSOT remains this repo, backup is not runtime dependency.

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

## 2026-12-27 — implementation checkpoint

Scoped source audit CLOSED (f4796c406273e1d9287e6035e2aa3f3ca38ca21f); implementation started. [Implementation checkpoint](IMPLEMENTATION_CHECKPOINT.md) records 3f84c7592ef9438eb9e5d63b4e9e5ed5d021c994 (canonical local /clear and queue owner fence) and 0572e29929ea86d2526e74bc6480759c7174f3e1 (shared Q tool regression transfer). B5/B6 PARTIAL; B1–B4 and coordinated historical applicability activation remained open at that checkpoint, B7/B8 pending. Historical open-audit wording below is superseded by the scoped closure. AST syntax only; operator runtime tests not executed. No new dependencies or locked-contract edits.

## 2026-12-27 — legacy-removal implementation gate CLOSED

Owner approved change-impact audit scope. [Audit closure](AUDIT_CLOSURE.md) at f4796c406273e1d9287e6035e2aa3f3ca38ca21f supersedes earlier open A1–A3 status for this OneShot. B1–B8 in [integrated worklist](LEGACY_REMOVAL_ONESHOT.md) remain the implementation and acceptance gates. Implement B1–B6 together before activation; B7 review and B8 operator-only acceptance. No full CW certification, no runtime acceptance yet. Preserve locked history, no new dependencies or legacy fallback.

## BOT OneShot — implementation increment 4 (2026-12-26)

## 2026-12-26 — Operator GUI findings / next implementation gate (OPEN)

Operator test failure: METAMODULE.chat_composition: AssertionError: Expected exactly one selected chat_settings (tests/system/test_build.py:19). Browser screenshot shows old editor navigation, no Settings or Shared Memory navigation, redundant chat sidebar, clipped conversation, raw Markdown tables and incomplete input controls. Do not mark OneShot complete.

Ordered worklist:
- [ ] Trace install manifest -> installed #SITE snapshot -> template parser -> selected projector enumeration -> test assertion. Record actual count and paths. Check settings.tmpl and memory.tmpl layout IDs (missing IDs are a hypothesis, not verified cause). Distinguish stale installed snapshot from parser defect or duplicate selection. Fix root cause, retain exact-one assertion.
- [ ] Verify explicit SITE upgrade preserves local edits and existing BOT history; no silent overwrite.
- [ ] Jeeves composition: Chat, optional reusable Chat Settings, Shared Memory SymbolViewer. Move structural editor navigation to Studio (Layout, Chat, Alias, Prompt, Routine, Tool, MCP, Symbolic Memory editors). No Jeeves-specific feature implementations. Preserve editor access until Studio replacement is accepted.
- [ ] Remove redundant chat selector for single-chat composition; retain selector where multiple chats are actually selected. SITE owns navigation, projectors own their content.
- [ ] Fix bounded conversation scroll, header/context meter, anchored compact input, narrow/wide layout. Minimal clean default style, MetaModule style override allowed. Render Markdown tables safely without new dependencies.
- [ ] Compact input: prompt, tool/MCP and attachment selection only where supported; keep Send separate from trusted human Run CS. No fake enabled controls. MCP invocation, model writes, image/file translation and AC-active BOT admission remain open.
- [ ] Verify actual selected system prompt refs and model tool grants. Screenshot response mentions #TOOL and unverified paths; model-generated prose is not runtime evidence. Correct source-grounded prompts where necessary; #T is tool namespace.
- [ ] Add source regression coverage for exact projector count, composition and upgrade. Operator runs test all and browser acceptance; no autonomous runtime tests. Update System Library and complete changed MetaModule package backups with exact source provenance after implementation.

Notes: screenshot confirms visible symptoms, not their code-level causes. Layout ID hypothesis remains unproven. No locked contract changes, new dependencies or relaxed authorization. Prior OneShot acceptance checkpoint remains applicable; this gate supersedes any GUI-ready claim.


**Local CP integration candidate: operator acceptance pending. Not full AC/tool parity.**
- P3/P4: bundled JSON string System Definition, reusable role prompt supplements, a distinct plain Coder ROLE, and task-specific Coder runtime/modules/platform/WebLayoutMONO source shards. 113 source records read (75 Model contract shards plus selected WebLayoutMONO contracts and tracked MetaModule install manifests); exact source commit/blob/requirement IDs in PROMPT_SOURCE_COVERAGE.json. Requirements remain unlocked/incomplete implementation evidence; Web contracts without rule arrays are indexed but not substituted with invented rule text. The system list is explicitly selected and bounded, not implicit inheritance. System Library selection manifest includes new files.
- Native Coder example uses ordinary Chat Editor/owner admission at #BOT:coder without changing existing Q-free install coder semantics or structured roles. New Jeeves seeds explicitly select System Definition and Jeeves supplement; existing admitted definitions are not overwritten. Use Chat Editor to add these refs to existing instance, and ensure the new library files are present.
- P5/P6/P7: existing selected CS panel now offers compact admitted prompt choice, explicit literal Send and separate human Run CS, using existing REST/CS/Q and prompt owner paths. No structural editor writes, tool invocation, MCP invocation or attachment picker admitted via it. Status uses real Q outcome. Chat settings has an independent optional MetaModule and separate Jeeves settings page using the shared projector; no mandatory new component in existing Jeeves installs. Main layout puts actions near composer and uses shared Style for compact wrapping and message widths. Native BOT-only shared-memory SymbolViewer page reads the exact #BOT:SM root; Studio memory editor handles root and descendants. Existing structural editor pages intentionally remain available until replacement acceptance; not silently removed.
- P8: regression source adds prompt/Run/send separation, independent native Coder with actual selected prompts and separate history. AST/embedded JS syntax and prompt JSON string bounds checked; no runtime tests or visual acceptance executed. No new dependency or locked contract changes.
- Remaining hard boundaries: actual Ollama model tool protocol/ToolDispatch/MCP invocation and AC-active BOT context are not implemented or granted in this checkout; model text remains inert. Nested/deferred BOT execution unselected; no invented image/file provider support. Full canonical/module-code conformance and visual acceptance remain open. Local CP candidate is appropriate for owner test all and browser smoke checks after pull, but full OneShot across those unsupported capabilities is not complete.

### Operator acceptance (local, no autonomous tests)
1. Pull coderunner; stop runtime before any existing explicit config or SITE migration. Existing #CHAT installation keeps its database and selects #BOT SQLite as described in increment 1. Do not remove legacy history.
2. If using a separate installation root, explicitly update the new System Library files/selection from SSOT without overwriting local changes; the in-place checkout already has them. New Jeeves setup uses the existing setup flow. Existing #BOT:jeeves_chat may add the two new system_prompts in Chat Editor after checking they exist. No automatic owner-definition rewrite.
3. Stop >jeeves_chat and run install jeeves_chat site for existing installed SITE (local-edit protection); start the selected Expose afterwards. New install uses ordinary install jeeves_chat. install chat_settings is optional for other SITE compositions.
4. Run test all locally. Browser: ensure Send treats text as literal, Run CS executes via human ingress, prompt binding uses existing selected names, settings page model switch preserves history, context is real/stale as appropriate, mobile widths/keyboard, and shared memory page/editor refer to the same root. Create coder from library/metamodules/coder/bot.example.json in Chat Editor; verify independent history and same shared memory root. Do not expect actual model-origin tool calls or AC-active local SITE support.
5. Confirm operator test results before claiming release. One-way backup complete changed MetaModule directories with exact source commit/blob identity; incremental System Library backup, not full aggregate resnapshot.

---

## BOT OneShot — implementation increment 3 (2026-12-26)

**P3/P4 PARTIAL — ordered system prompt admission.**
- Existing selected Chat/BOT declaration accepts optional `system_prompts` (ordered list of at most 16 distinct exact `#P:system:<name>` references). No automatic discovery, implicit inheritance, arbitrary user-prefix reads or recursive prompt interpretation. Existing role pin and optional instance prompt are preserved.
- Owner writer checks referenced values are existing non-empty strings in the selected LIB mount. At Q execution start, exact references are included in the local job read capability and resolved in order before provider IO. Reuses existing compose_prompts mechanism, bounded to 32768 bytes for the system list. Optional existing prompt is appended afterwards unless already included in the list. Existing legacy declarations without the field are unchanged. Studio Chat Editor uses its existing generic declaration JSON.
- Regression source covers immutable ordered selection, invalid/duplicate references and ordered provider request composition using existing System Library prompts. Python syntax checked only; runtime tests not executed.
- New complete source-grounded System Definition, role prompts and Coder module-specific prompt library/coverage matrix remain open; no System Library files or MetaModule packages modified in this increment. P5/P6/P7 UI, actual tool/provider admission, AC-active BOT composition and owner acceptance remain open.

---

## BOT OneShot — implementation increment 2 (2026-12-26)

**P1/P2 PARTIAL — local selected actor capability and shared Studio memory.**
- Selected AC-free native BOT jobs capture a private execution capability at actual Q start from the owner-admitted identity and a current definition snapshot. No identity in CS arguments, no new command or provider-text execution. Closed jobs and revoked/changed definitions cannot exercise it. Human Q history publication remains separately selected.
- Existing BASIC registry/dispatcher handles exact get/set/cp/state.copy/delete; the selected state facade resolves mutation destinations through STATE resource identity, requires exact #BOT mount plus own payload or shared SM, and bypasses authority-bearing owner writers only after that guard. The own declaration and the Q-owned completed-turn chat branch are reserved from BOT mutation. Cross-BOT reads remain ordinary selected STATE reads (future AC policy). All other heads including add, run, event, import, installation and external tool/MCP invocation are unselected. No nested/deferred BOT execution or tree/input capability admitted; restricted dispatcher ceiling unchanged.
- Only inside that private scoped execution, exact # and #:descendant address #BOT:SM and its descendants. Existing explicit JSON set/get/cp/delete work; legacy bare-alias assignment sugar (# = ...) and add are not enabled. Human CS continues to interpret # normally.
- Existing Studio Symbolic Memory authoring collection selects #BOT:SM when the BOT mount is selected, exposes the exact root as item # and named/nested descendants, and uses ordinary human CS. Without BOT selection it retains $studio:memory. Existing project and legacy Studio memory are not deleted or copied; legacy Studio memory remains reachable by ordinary CS when the editor selects BOT memory. Current local SITE SymbolViewer already accepts an explicit symbol #BOT:SM; no package layout change in this increment.
- Regression source covers private capability lifecycle, owner-writer isolation, resolved mount mismatch, exact prefix collision, own/shared writes, cross-BOT/owner/Q-history denial, nested/control/external command rejection, legacy restricted ceiling, unchanged human path, shared root and nested Studio editor routing. Python/JS syntax checked only; no runtime tests executed. No new dependency or locked contract changes.

Remaining: actual supported model-facing dispatch binding (provider text remains inert), AC-active actor composition, nested/deferred BOT-safe admission if needed, full mutation closure and operator acceptance. P3/P4 system/Coder prompts and remaining GUI composition/backup still open. No changed MetaModule package in this increment.

---

## BOT OneShot — implementation increment 1 (2026-12-26)

P1 storage/binding slice implemented; **P1 remains PARTIAL**.
- Selected SQLite `#BOT` mount via existing adapter and owner setup; new setup selects `bot.sqlite`. Existing deployments without that mount retain legacy behavior. To upgrade, stop the runtime and explicitly select `#BOT` with `{"adapter":"sqlite","config":{"path":"bot.sqlite"}}` in config/state/bindings (or repeat existing chat setup with the same selected model/profile). Retain any legacy #CHAT binding and database. Do not copy or delete legacy keys manually.
- Native owner-admitted definitions at `#BOT:<id>`, completed history at `#BOT:<id>:chat`; SM reserved case-insensitively as an identity. Existing owner validation and exact role/alias/profile lookup remain. The root declaration is authority-bearing; no BOT-origin actor may modify it. Legacy package seeds and existing `q $Q:<id> ...` routines continue to resolve to the selected native binding.
- Additive boot migration validates turns and selected declarations, checks conflicting destination history/definition, keeps source history/definitions, and marks per-identity completion. Ordinary errors roll back entries created by the migration. Not a cross-database atomic transaction; interrupted migration relies on conflict checks and idempotent markers. Legacy explicit shared-history references are preserved through the existing operator-authorized Q publication path; no new model-origin grant.
- Generic Studio Chat Editor follows the selected owner mount, excludes reserved identities from native BOT selection, and creates the correct native root. No package definition changes; no backup package delta for this increment.
- Existing operator STATE writes can use `#BOT:SM` and descendants. This is storage only, not BOT-origin shared-memory authorization or the actor-local `#` alias.
- Regression source additions: native binding and reserved identity validation, legacy SQLite migration and legacy selector, preserved old turns, append to new history, restart preservation. Python syntax checked only; no native tests or project runtime executed. Operator: pull coderunner, run `test all`, verify old and new exact histories and UI. Additional collision/interrupted-migration acceptance still required.

Remaining gates: P1 trusted BOT ingress/resolved mutation guard, AC-active composition and complete mutation closure; P2 actor-local shared symbol translation and reusable memory UI; P3/P4 prompt definitions and source coverage; P5/P6 Settings/Input; P7/P8 GUI/acceptance/backup. Do not grant delegated BOT writes or tool invocation yet. No locked contract or dependency change. No claim of full OneShot completion.

---

## BOT OneShot — bounded implementation gate (2026-12-26)

Owner reconfirmed #BOT in SQLite. Do not reopen storage placement or invent a separate configuration store. Existing owner admission remains mandatory; runtime definitions are not raw protected component configuration. Preserve existing exact declaration validation; authority-bearing fields must not become self-grantable by BOT.

Source audit increment:
- Exact pinned CW Rules 4.4.0 blob 70524fa9c7e3c23fd0650dd0a5a317208b7e06a6 read: dependency parent=target, child=dependent, property owned by dependent; ownership parent=owner, child=owned; topology is not dependency or authority; cross-Entity canonical behavioral invocation is Event-mediated. Do not infer canonical correspondence from Python imports or filenames.
- MODULE_DEPENDENCY_CLASSES 96298648: A19-017/018/019/053 prohibit direct Core→Core and unapproved System→System dependencies; use selected composition and existing CS interfaces. COMMON_MANIFEST 05233715: exact entrypoints, declared dependencies, lifecycle, source-header authority. Alias delta v0.1.2 CMM-013: aliases cannot widen authority. DATA_OWNER_ISOLATION ab71b1d5 and PROTECTED_CONFIG_ACCESS 54fb635c preserve owner boundaries and raw /config protection.
- Dispatcher 54f2c7fb restricted ceiling is read/compute/result; STATE 8047cce4 has set/delete/replace_tree/input_writer and resolved identity. Do not weaken existing ToolDispatch ceiling. Implement separate trusted BOT-origin selected capability admission through existing CS composition, not generic STATE→Q dependency. Default deny any operation whose effects cannot be bounded. Direct set/cp/delete require resolved destination checks; tree replacement, input writers, owner writers, install/import/control and external calls remain unavailable to BOT unless explicitly proven safe. Nested/deferred execution must retain actor or be denied. Human ingress unchanged. No claim of existing mutation closure.
- Coder prompt coverage: use current Model shards, developer/contracts active baseline/deltas, selected module manifests and WebLayoutMONO contracts. Map each prompt to source identity/version; distinguish normative requirements, unlocked candidates, implementation evidence and missing mappings. Full module-by-module reading remains a P3/P4 implementation deliverable, not completed audit.

Ordered implementation gate (supersedes earlier P0 readiness wording only):
1. P1: selected SQLite #BOT mount, stable identity, reserve SM, owner-admitted definitions, collision-safe additive history migration, trusted actor context and resolved mutation guard. Keep Q-free and AC-free profiles valid; AC authorization live when active. Do not enable unverified delegated paths.
2. P2: shared #BOT:SM, actor-local # translation, existing memory editor and SymbolViewer.
3. P3/P4: source-grounded system/role/Coder prompts and coverage matrix, ordered execution-start snapshot.
4. P5/P6: reusable Chat Settings and compact Chat Input; capability-gate tools/MCP/images, no unsupported invocation claims.
5. P7/P8: Style/layout, source acceptance coverage, operator test instructions, commits and one-way package backup.

ONESHOT_READY = TRUE_FOR_BOUNDED_IMPLEMENTATION
P0_FULL_AUDIT = PARTIAL
MUTATION_CLOSURE = IMPLEMENTATION_AND_ACCEPTANCE_GATE
CANONICAL_VALIDATION = NOT_EXECUTED
RUNTIME_TESTING = OWNER_ONLY
No locked changes, no runtime tests. Exact remaining authority-field schema and full module coverage must be verified before enabling affected capabilities; stop only affected increment on genuine conflict. This is a conservative implementation proposal, not a new canonical contract.

---

## P0 implementation preparation — binding migration and acceptance (2026-12-26)

Source evidence from composition.py 5e982fea, onboarding.py 8ed1b0fb, coder/install.json b422f5cf and jeeves_chat/chat.json 90562ebd: QCInputs already resolves ordered prompt references; system prompt LIB is RO, user prompt LIB RW; Coder install references existing system prompts; Jeeves still binds legacy #ROLES:system:jeeves.role. Preserve compatibility while normalizing new bindings.

Proposed migration sequence (not a new canonical contract):
1. Keep owner-admitted configuration separate from BOT-writable payload; reuse current owner writer and existing exact declaration validation. Do not grant BOT control of its own authority. Exact configuration placement remains an owner/schema question.
2. Provision selected BOT storage using existing SQLite adapter; reserve SM; migrate history only after validating destination and source, refuse collisions, preserve old data until operator verifies. Update Q binding validation, history consumers, install definitions and projections together.
3. Bind trusted BOT identity at execution ingress; use existing TER context interface and CS path; deny unsupported delegated mutation paths. Keep human ingress unchanged and Q-free builds independent.
4. Bind shared memory through actor-local # translation; no global alias rewrite. Reuse existing memory editor.
5. Populate system prompts as existing JSON string LIB entries; explicit ordered references, no implicit recursive interpretation. Normalize role resolution without duplicate role system.
6. Gate settings and composer choices by real capabilities; runtime ToolTask and image support are not currently established.

Operator acceptance matrix (not executed): migration preserves exact turns, repeated migration no overwrite, collision rejection, own namespace write, shared memory write, other BOT write denial, SM identity collision rejection, alias/indirect destination rejection, root/tree mutation denial, owner configuration cannot be modified by BOT, nested and deferred context retention, human run unaffected, Q-free boot unchanged, AC active normal authorization, prompt order and start snapshot, shared memory visible to both bots, unsupported tools/images absent from selection.

P0 remains partial: pinned dependency rule bodies and complete module contract coverage not yet inspected; exact BOT configuration placement and full mutation closure unresolved. No runtime tests or source implementation.

---

## P0 audit continuation — Q, prompt inventory and canonical source constraints (2026-12-26)

- Model/model.cw blob 6c98cabb: AIGMOS19_CW_MODEL 0.6.10, unlocked, exact CW_CORE 1.6.0 pin 3b712798e8a21a15c4981119188f340a335334b7 reopened. Pin selects CCF 2.6.0 e6bc90a1d06542862296ff46ec3c8dc4dacb6fa0, NodeTypes 1.19.0 773db9e7bb1cfb2a9cadfe02741d077b18817e38, Rules 4.4.0 70524fa9c7e3c23fd0650dd0a5a317208b7e06a6. Bundle has immutable flag and unlocked candidate status; do not conflate with validator approval. No repin. Individual spec bodies not reopened in this increment.
- Actual model shards reopened: HARDCORE/STATE_ACCESS A19-007 requires general STATE operations through CS; HARDCORE/TER_CS_BOUNDARY A19-009 requires TER via CSi; STATE/KV_SYMBOL_ROOT CLEAN-003 addresses named dollar KV roots, not an explicit BOT schema; Q/OPTIONAL_Q_BOOT CLEAN-006 and BUILD/PRUNE_OPTIONAL_Q_AND_AC CLEAN-008 require optional Q and pruning. MODULES/EXTERNAL_COMMUNICATION MEC-001–006 requires explicit manifest surfaces and distinguishes declaration from enforcement. No explicit BOT schema found in model shard index. These are unlocked source-traced requirements, not proof of complete canonical correspondence.
- Q Chat 7026c4d6 hardcodes $Q root and $Q:<id>:ch history validation, completed turn schema prompt/response/done, text-only. Migration must change binding validation and projection consumers together; preserve exact history and conflict detection. Worker 62f307f7 _chat sets tool_binding=None for runtime chat_id, unlike static alias path. Therefore runtime chat tool selection is not operational merely by exposing lists. Existing ToolTask ad6373c4 requires legacy #ROLES role, exact #T leaves, non-streaming provider.tool_turn and bounded rounds. Local job currently only admits get/set. Reuse existing tool loop where compatible; do not remove read-only ToolDispatch ceiling or claim arbitrary write/MCP support.
- Worker compose_prompts already supports ordered exact references and bounded composition (262144 bytes), but runtime chat currently accepts only one extra prompt reference (32768 bytes), and Chat.prompt_reference allows development or selected scope. Coder composition requires explicit admitted system prompt references and execution-start snapshot, not an implicit recursive prompt interpreter. Existing prompts are JSON string files development.json, coder_prompt.json, coder_routine.json. Preserve existing prompt behavior; extend via actual LIB hierarchy and reuse ordered composition. Existing development prompt says bot proposes only; distinguish operator-approved implementation from bot authority when drafting new prompts.
- Ollama c5c7c7be chat validates exact role/content message keys, no images or tool calls. Chat history and provider wire schemas both need explicit compatible attachment support; do not just add picker. Current Ollama class inventory has invoke/chat, no tool_turn in inspected file. Capability gate by actual adapter support; no fabricated multimodal or tool availability.
- Inventory: 12 MetaModule install manifests (alias/chat/coder/jeeves/layout/mcp/prompt/role/routine/studio/symbolic_memory/tool); developer/contracts contains baseline v0.3.0, ownership parity, build profile/tool/CodeMarkup, common manifest through v0.1.2, external communication, backend, CS/error and transport deltas. This is path inventory only, not full content audit. Use actual current contract contents and module manifests for Coder prompt population, mark unmapped coverage.
- Acceptance additions: Q-free build unchanged; old chat history migration idempotent and collision-safe; shared memory alias never changes global #; cross-bot write denial by resolved identity; nested/deferred actor retained; human run unchanged; runtime tool selection only when actual dispatch/provider admitted; image controls only when end-to-end supported; prompt composition order and immutable execution-start binding.

P0 remains partial: exact BOT owner/data schema and migration plan, actual pinned spec bodies/dependency correspondence, complete module contract inventory and provider selection, acceptance mapping. No implementation or tests. No new owner decision presumed; do not silently decide whether BOT can overwrite its own authority-bearing configuration.

---

## P0 audit continuation — TER, ingress, storage and MCP (2026-12-26)

- TER engine 3d40c5f7 already supports execution_context.current/authorize/execute and trigger actor capture. emit captures current actor, events store actor, runner queues and run_once jobs retain actor across deferred steps. Earlier handler-level concern is resolved at TER interface level, NOT at local wiring level. Reuse this interface; no new scheduler. run.start is control of runner availability, not actor substitution. Preserve admission actor for each queued job.
- BOOT 21af68b8 lines 260–335: local Dispatcher receives selected command_state; TER context factory currently requires active AC (lines 190–193). AC-free BOT provenance therefore needs explicit selected composition through existing TER context interface, not AC emulation. Verify canonical dependency direction before modifying BOOT selection; keep ordinary local non-BOT behavior. Mounted command setup also receives authorization/restriction callbacks and must not expose bypass.
- AIGMos.py 07e1fd03 lines 761–796, 915–1010: Q local job is bound at actual start with exact history target and role/prompt resources; chat definition owner writer and tool/MCP owner writers are registered separately; install/import/control commands also capture state. Do not expose unrestricted registry to BOT. Preserve owner admission and operator-directed QC result publication separately from BOT-origin CS. Prefer bounded existing actor capability with resolved destination check; keep unverified operations closed.
- SiteProjection 96aade28 lines 525–597: existing execute route detects literal run command and forwards ordinary CS; send route forces q.send with literal prompt. Human Input Run can reuse trusted local/LAN execute ingress; no model-supplied flag, no new parser. Preserve existing visibility and authenticated ingress boundaries; BOT cannot invoke human route via tool dispatch.
- SQLite df995618 lines 98–179: exact opaque keys, colon-delimited navigation and transactional replace_tree with exact prefix boundary. Existing adapter supports candidate #BOT mount with relative keys SM, SM:<key>, <id>:chat, etc.; no new adapter. Root-level tree replacement can delete all keys, so do not grant it to BOT without complete scope enforcement. Explicit migration must preserve old histories and avoid silent overwrite; actual mount selection and declaration schema still need canonical review.
- Symbol syntax a9f5f99f: bare # is not accepted by ordinary storage reference validation; translate BOT-local # at trusted context boundary before existing storage validation, without global grammar changes. Exact segment comparison; reserve SM against BOT identity collision. Exact relative-memory notation beyond bare # remains to be verified/defined against existing conventions.
- MCP discover b65384d1 and save 11e3c0fa: selected loopback JSON-RPC initialize/tools/list only; inert definition contains endpoint and selected tool names, no tools/call in these modules. Do not present MCP invocation as implemented or infer read-only safety from discovery. Audit remaining Q dispatch for any invocation; keep external writes unavailable unless independently constrained.
- LIB 65bf1ccb supports text values and hierarchy; existing system prompt mount is RO. Verify exact prompt file representation and actual module inventory before population.

P0 remaining: actual canonical model/spec content and #BOT correspondence, full Q/provider dispatch and prompt inventory, exact migration/owner declaration vs BOT writable state, and final acceptance matrix. No runtime tests, no implementation, no locked changes. No owner decision requested yet; unresolved canonical or security conflict must be surfaced before affected implementation.

---

## P0 audit checkpoint — mutation and execution boundaries (2026-12-26)

SOURCE_AUDIT = PARTIAL / SECURITY_BOUNDARIES_IDENTIFIED

- HC.STATE engine (8047cce4): resource_identity resolves actual mount/key, set/delete call adapter directly; replace_tree and input_writer also exist. Bare # is currently global navigation, not a storage entry. BOT-local # must be translated in trusted actor-bound resolution before existing routing; do not globally redefine #. Existing mount selection remains sealed.
- DWHState (27ed8ec1): existing exact declaration provider supplies canonical identity, profiles and actions; no prefix-derived admission. Reuse resolved identity and structural admission; do not insert BOT dependencies into generic HC.STATE. Verify selected local composition actually uses this facade before relying on it.
- CS dispatcher (54f2c7fb): handler context currently invocation id/command/redacted parameters, not trusted BOT identity. Existing restricted effect ceiling read/compute/result must remain; do not remove it to enable BOT writes. Bind trusted actor context in selected composition, not command arguments or prompt.
- set (67745526) and cp (46b16f39) share optional publish callback; delete (cf9071e4) directly calls state.delete. Therefore guarding publish alone is insufficient. Inventory all mutation paths including tree replacement, owner-specific writers and install/control commands; expose only admitted capabilities to BOT. Preserve generic human CS.
- run.start (1d372708) and event.emit (4997cad7) call TER without passing handler context. Deferred runner/event provenance is not established by these handlers; trace TER scheduling and either preserve trusted actor through existing mechanism or keep BOT access to these paths closed until safe. Do not silently run BOT-triggered work as SYSTEM.
- LocalQContext (86c6ce38): current actor is local-operator, exact selected get/set and output target, job-scoped binding; ordered QC can write operator-selected target. Distinguish operator-directed QC result publication from BOT-origin arbitrary writes; do not grant unrestricted BOT CS or union job scopes. Worker already composes prompts.
- ToolDispatch (c5120b77): existing read-only gate admits read/compute/result, exact descriptor binding and actor.execute restricted; retain. External MCP write containment is not established by this gate; keep unverified write-capable paths unavailable to BOT pending audit.
- AccessBoundary (b67eb1d7): trusted opaque credential, synchronous nested executor and deferred capture; retain live AC and no actor substitution. BOT structural restriction is separate from AC and must also work in AC-free local profile.
- Symbolic Memory package README (9d69ed0a), web.json (2326c0e9): existing operator memory uses $project:<project>:memory:<key>, Studio target $studio:memory. Neither is currently shared BOT memory. Reuse editor/STATE mechanisms with explicitly selected #BOT:SM; no duplicate store or automatic context injection. Existing project memory preserved.
- onboarding (8ed1b0fb): #P:system already RO text LIB; #ROLE:system RO .role, #ROLE user RW. Populate prompt files through existing LIB and compose via existing Worker; inspect exact file suffix/hierarchy and role binding before population.

Remaining P0: inspect actual TER scheduling/BOOT command wiring, MCP invocation and human ingress, mount/adapter key semantics and actual pinned canonical contents; resolve #BOT migration and distinguish owner-controlled declarations from BOT-writable data. No formal validation or runtime testing. No claim that all BOT side effects are currently contained.

---

# Next OneShot — BOT, shared symbolic memory, system prompts and chat composition (2026-12-26)

STATUS = OWNER_DIRECTION_RECORDED / SOURCE_AUDIT_PENDING
This checkpoint controls the next implementation order and supersedes conflicting historical plans below. Locked canonical contracts remain unchanged; audit correspondence before implementation and escalate actual conflicts rather than silently amend contracts.

Previous regression fix f0c1031: owner reported tests passing. Exact count not supplied. Browser acceptance remains open (crowded Jeeves layout). No autonomous runtime tests.

## Owner decisions
- BOT is the actor, not CHAT or MODEL. Replace the overly narrow #CHAT actor definition with the existing #BOT mechanism where compatible; system-visible chat history #BOT:<id>:chat. Preserve existing definitions/history through explicit safe migration.
- Shared symbolic memory is #BOT:SM, exposed to Jeeves and Coder as #. Both use the same resource, not copied/synchronized memories. Bot may write under #BOT:<ownid> and shared #BOT:SM only. Enforce resolved resource identity structurally, including descendants; no prefix collision, alias bypass, caller-supplied identity or context escalation. Cross-bot reads are deferred to AccessCore; do not introduce a parallel ACL.
- CS itself is not BOT-bound. Apply BOT write boundary only to BOT-origin execution; non-BOT CS is not subject to that boundary. Human Input Run uses trusted human origin even within a bot chat; normal system/AC constraints remain. Nested routines and delegated operations must not escape BOT context. Audit external tool/MCP side effects; do not claim containment where enforcement is absent.
- Chat Settings is an independent optional MetaModule, detailed configuration of admitted chat capabilities. Chat Editor owns structural composition; Chat Input contains compact selection lists (tools and MCP included) and submission/attachments, not detailed editors. All chat instances can consume these capabilities; Jeeves is a composition, not a special implementation.
- Unsloth Settings is a functional/visual reference, not a dependency or architecture to copy. Inspect actual documentation/source before claiming coverage.
- Prioritize symbolic memory for Jeeves and Coder and comprehensive native Coder guidance before GUI expansion. Populate #P:system:roles as reusable role prompts; inspect existing #ROLE bindings to avoid duplicate role systems.

## Ordered implementation checklist
- [ ] P0 source audit: existing #BOT/#CHAT/#ROLE/#P, DWH/CS routing, Q, Runner, tool/MCP context, symbolic memory and canonical pins. Identify safe migration, reserved SM identity, exact operation boundaries and existing adapters. Stop for owner decision only on genuine contract conflict or unresolved security boundary.
- [ ] P1 BOT actor migration and trusted execution context; preserve Q alias queues, runtime admission, immutable execution-start binding snapshot, live authorization, history and local edits. No restart per bot. BOT write scope enforcement at actual mutation boundary; Human Input Run trusted human context. No new CS dialect or duplicate execution engine.
- [ ] P2 shared symbolic memory #BOT:SM -> # for Jeeves and Coder; reuse existing memory mechanism and SymbolViewer; separate history and shared memory. Verify actual read/write path, no new adapter unless explicitly approved.
- [ ] P3 populate System Definition Prompt and #P:system:roles. Derive guidance from actual current contracts and implementation: symbols, CS, routines, Trigger/Event/Runner, IAM/AC/DWH, Q, tools/MCP, MetaModules, WebEngine/WebGUI/Style, canonical model and development protocol. Role prompt is not authority.
- [ ] P4 #P:system:bot:coder: comprehensive module creation guidance with authoritative contract references. Prefer reusable module-specific prompt composition using existing mechanisms; no parallel SSOT. Audit all module coverage and explicitly mark missing or contradictory source material. Exact prompt composition/role inventory is implementation proposal pending source audit.
- [ ] P5 independent Chat Settings MetaModule; detailed admitted tool/MCP/model/prompt/routine/memory settings as supported. Inspect Unsloth reference. Reuse shared editor and settings components, no duplicate persistence or grant mechanism.
- [ ] P6 compact Chat Input selection lists from explicit bindings; tools/MCP at composer, no structural editor navigation in Jeeves. Keep settings optional and capability-driven. Audit model/image/file support; use existing admitted resource references and provider translation if supported, no invented symbol type or base64 history duplication. Unsupported capabilities must not be presented as working.
- [ ] P7 refine default Style and Jeeves layout: clear chat navigation, SymbolViewer/history and composer, compact context/model controls, settings on demand. Reuse WebGUI and scoped MetaModule overrides; no Jeeves-specific global CSS. Safe installed SITE migration; preserve local edits.
- [ ] P8 source-level acceptance coverage, documentation/handover, incremental commits, one-way changed MetaModule package backup with exact source commit/blob identifiers. Owner runs runtime tests and browser acceptance; include BOT scope, alias/indirect write rejection, nested routine context, Human Input Run, shared memory, history migration, Q queue/snapshot and GUI selection cases. Formal canonical validation remains pending; protected AC integration and prior blocked backup remain open.

KISS = TRUE; COMPOSITION_FIRST = TRUE; REUSE_EXISTING_CAPABILITIES = TRUE; NO_REDUNDANT_IMPLEMENTATIONS = TRUE; NO_NEW_DEPENDENCIES = TRUE; NO_UNAPPROVED_CONTRACT_CHANGES = TRUE; AUTONOMOUS_RUNTIME_TESTING = FALSE; RUNTIME_TEST_OWNER = OPERATOR.

No runtime implementation or canonical validation performed by this documentation checkpoint.

---

## OneShot source implementation checkpoint — 2026-12-26

Source increments on coderunner: e8f7d804 (runtime Q/chat, roles, Studio), e357e65a (install-time admission), f2e5b6b6 (shared editor collections and scoped Style). See [ONESHOT_IMPLEMENTATION.md](ONESHOT_IMPLEMENTATION.md) for current behavior and migration.

- [x] Local runtime #CHAT owner admission, immutable at-start Q binding snapshot, existing alias queue and live SymbolViewer selection.
- [x] Install-time chat declaration admission and explicit additive migration using existing selected adapters.
- [x] Studio nine-component composition and shared selected definition editor; aliases select installed model pins.
- [x] WebEngine selected projection and scoped package Style tokens/CSS; default Style refinements.
- [ ] Owner runs native tests and browser acceptance; verify live second chat, shared and independent histories, stale alias, denied operations and migration.
- [ ] Protected AC-enabled runtime composition: existing static paths preserved, not converted.
- [ ] Complete CS operation coverage and formal canonical correspondence; existing selected CS only, no locked model changes.
- [ ] Project memory selection/grants and complete GUI acceptance.
- [ ] Refresh one-way MetaModule source backup for latest package changes (previous backup 8d1fd7b9; latest cross-repository write blocked by automated review, awaiting approval).

IMPLEMENTATION = PARTIAL_SOURCE_IMPLEMENTED
CANONICAL_VALIDATION = NOT_EXECUTED
RUNTIME_TESTING = OWNER_ONLY / NOT_EXECUTED

The older preparation checkpoint below is historical. Implementation is not an acceptance pass.

---

## FINAL OneShot implementation gate — 2026-12-26

The four remaining preparation items have been completed as a source audit and translated into a single executable worklist: [FINAL_ONESHOT.md](FINAL_ONESHOT.md). This is the controlling implementation order; older unchecked audit gates and restart fallback proposals below are historical, not remaining tasks.

- Runtime admission: exact current storage mapping verified; selected optional #CHAT/#ROLE provisioning proposed using existing SQLite/LIB, stable instance id separate from queue alias; immutable at-execution-start Q snapshot, live authorization.
- CS: adapter-by-adapter operation/permission matrix and selected owner routing recorded; no generic CRUD or KE integration changes.
- GUI: selected action admission, runtime instance projections, explicit Studio component migration and scoped selected package styles specified; existing code gaps tied to files.
- Canonical: actual model pin CW_CORE v1.6.0 and three exact blobs resolved; older session reference versions compared without substituting them. Source-level constraints only; no formal CW conformance or runtime test claim.
- Final implementation sequence, migration gates, manual acceptance and backup instructions are recorded in FINAL_ONESHOT.md.

ONESHOT_READY = TRUE (bounded implementation)
IMPLEMENTATION = NOT_STARTED
CANONICAL_VALIDATION = NOT_EXECUTED
RUNTIME_TESTING = OWNER_ONLY / NOT_EXECUTED

Design choices in FINAL_ONESHOT.md (new optional bindings through existing adapters, explicit migration, stale queue alias rejection and scoped asset URL) are implementation proposals, not owner-approved locked contract amendments. Existing owner decisions remain binding. Full model conformance/runtime behavior must be verified after implementation.

---

## Integrated audit checkpoint — 2026-12-26

Source-confirmed findings (not runtime-tested):
- Q worker already snapshots history, resolves prompt/history before provider invocation, validates model pin and response correlation, reauthorizes completion and rejects concurrent history mutation with Q_CHAT_CHANGED. Preserve these mechanisms.
- AIGMos.py local_chat_selection rejects duplicate aliases and derives package-owned root/input/scopes; attach_local_q builds static resource sets and role-to-alias mapping. Replace BOOT-only chat selection with runtime owner admission, not unrestricted symbol access.
- LocalQContext uses frozen command/resource/input/output sets; _LocalJob pins model resource. Refactor to exact execution-scoped admission, retaining AC-free local operator boundary and separate live AC authorization.
- Concurrent.step reserves backend group before Worker.start; ensure resolved execution profile and reserved group agree. Do not bypass capacity or cancellation fencing.
- WebEngine symbolviewer branch has refresh() and setInterval(refresh,1000); retain projection mechanism, verify selected symbol and authorization for new instances.
- WebGUI framework contract is concept-free structural DOM, no application state or host-domain dependencies; root webgui.js public entry. Style owns visual tokens/themes and .wg-/.we- presentation, not behavior or domain selectors. WebEngine owns composition semantics. Scoped package overrides must not mutate shared defaults.
- CS existing registry, typed routing and cp remain the implementation path. Studio remains composition of independent editors; Chat Editor owns bindings, Layout Editor owns .tmpl. Installer migration must preserve local edits and history.

### Remaining preparation / implementation gates
- [ ] Verify runtime owner admission and DWH mount mapping for chat definitions, history and scopes; no speculative symbol changes.
- [ ] Verify exact CS adapter operation permissions and canonical compatibility against actual CCF/NodeTypes/Dependency Rules contents and repository pins. Earlier claims of complete canonical verification are not substantiated by recorded tool reads.
- [ ] Inspect WebEngine selected action admission, Studio component migration and scoped style asset path; retain compatibility routes until replacements and safe migration exist.
- [ ] Consolidate final OneShot sequence and owner acceptance cases; no autonomous runtime tests.

ONESHOT_READY = FALSE
IMPLEMENTATION_AUDIT = PARTIAL
RUNTIME_TESTING = NOT_EXECUTED
No source changes or package backup required for this documentation checkpoint.

---

## Owner decision — runtime chat composition and Q execution boundary (2026-12-26)

Supersedes earlier BOOT-bound chat selection and proposed restart fallback.

- Q runtime, configured providers and existing queue/worker initialize at BOOT. Chat instances are consumers, not Q runtime components.
- Chat creation and editing occur during runtime, without restarting Q or interrupting active jobs. Validate definitions and explicit scoped bindings on creation/edit and again at execution start.
- Queue requests retain chat identity and actor context. Resolve current bindings at actual execution start, not enqueue. Each active execution uses an immutable validated binding snapshot; edits affect subsequent executions, including waiting requests not yet started. Authorization remains live; snapshot is not an authorization grant.
- Multiple chat instances may consume the same Q alias and existing queue. No per-chat worker, new queue, parallel registry or hot reload. Preserve existing queue capacity, completion identity and cancellation semantics.
- Creating jeeves2 while jeeves is running must not interrupt the active job. A new question using the same Q alias joins its existing queue. On completion publish through existing CS to the selected history symbol; SymbolViewer projects that symbol, including results completed after the viewer was created. Independent history symbols remain independent; explicitly shared projections show the same admitted symbol.
- No new canonical primitive or contract change authorized.

```ini
Q_RUNTIME_INITIALIZATION = BOOT
CHAT_INSTANCE_CREATION = RUNTIME
CHAT_BINDING_VALIDATION = CREATE | EDIT | EXECUTE
Q_BINDING_RESOLUTION = AT_EXECUTION_START
Q_BINDING_SNAPSHOT = IMMUTABLE_DURING_EXECUTION
Q_BINDING_CHANGE_EFFECT = NEXT_EXECUTION
CHAT_INSTANCE_REQUIRES_RESTART = FALSE
Q_QUEUE = EXISTING
SYMBOLVIEWER = SYMBOL_PROJECTION
```

## Priority implementation delta — approved runtime chat lifecycle

- [ ] AIGMos.py: inspect selected_chat_modules/local_chat_selection/attach_local_q/build/restore and local Q context. Remove exclusive BOOT dependency of chat instances; retain provider provisioning. Reuse existing owner admission for newly created definitions, history and scoped resources. No broad grants.
- [ ] system/cm/q/service.py: _role_chat/_handler currently resolve static alias-to-chat mapping; enqueue at line 213 can capture dynamic profile early. Separate chat identity from scheduling alias and defer chat binding/profile resolution to actual start. Preserve existing ordered QC semantics unless separately approved.
- [ ] system/cm/q/queue.py: retain AliasQueue and private Job identity; carry explicit chat reference as needed without a second queue. Existing alias capacity and active ticket checks remain.
- [ ] system/cm/q/worker.py: _chat currently uses self._chats.get(job.alias) and job.profile. Resolve admitted chat definition and validate role digest, profile, prompt, tool/MCP selection and target at start; use execution-local snapshot. Preserve live authorization and existing publication. Review concurrent.py backend scheduling against resolved profile; no bypass of backend limits.
- [ ] system/cm/q/composition.py and local.py: reuse preflight and owner checks for runtime definitions; distinguish static provider validation from per-execution chat validation. Verify actual symbol mapping before changes; no speculative #CHAT/#ROLE migration.
- [ ] WebEngine/SymbolViewer: verify existing projection refresh after completion and newly created viewer. Do not bind result publication to GUI lifetime.
- [ ] Owner-run acceptance: create jeeves2 during active jeeves request; enqueue second question on same alias; edit waiting request bindings before start; verify active snapshot unchanged, next job sees latest validated bindings, correct history publication, independent histories and explicitly shared projections, cancellation and AC revocation. No autonomous runtime testing.

Architecture decision resolved; implementation and full admission/GUI/canonical conformance still unverified. ONESHOT_READY remains FALSE until remaining gates are completed.

---

# OneShot preparation checkpoint — 2026-12-26

STATUS = PREPARATION_PARTIAL
ONESHOT_READY = FALSE
RUNTIME_TEST_OWNER = OPERATOR
NO_NEW_DEPENDENCIES = TRUE
COMPOSITION_FIRST = TRUE

Owner requests a single implementation increment using existing mechanisms. This checkpoint preserves audit evidence and remaining gates, not a claim of completed validation.

## Source findings
- State dispatch: system/hc/state/engine.py, system/cm/dwh/state.py, system/lib/mount_registry.py. Exact admission and optional AC checks precede owner operations. No prefix-derived grants.
- Adapter interface inventory (method presence, not authorization):

| Adapter | get_entry | list_entries | set/delete | replace_tree |
|---|---|---|---|---|
| mem | yes | yes | yes | yes |
| sqlite | yes | yes | yes | yes |
| file | yes | yes | yes | no |
| lib | yes | yes | mode-dependent | no |
| psql | yes | yes | writable-dependent | no |
| psql_cw | entity/property | list | revision-bound apply | no |

Other adapters are specialized transports/services, not assumed STATE CRUD. Verify actual selected mount interfaces and value types before changing commands.
- system/library/commands/basic/bindings.json and basic commands: cp composes read/write; add composes read/typed append/write; state.copy delegates cp. Preserve compatibility unless explicitly approved. TER inspection and runtime lifecycle are not generic storage.
- AIGMos.py: selected_chat_modules, local_chat_selection, attach_local_q, selected_model, build/restore. Existing model selection reads per-module STATE; structural chat composition is selected at boot. system/cm/q/service.py QCService owns alias-indexed chats and validates unique targets; system/cm/q/profiles.py chat_model_profile resolves model selection. system/cm/q/roles.py pins role digests. system/cm/q/chat.py preserves history under root:ch. Current role syntax #ROLES:... .role conflicts with desired #ROLE; #CHAT mapping remains open. Do not invent migration or new registry.
- system/library/commands/install.py: explicit SITE migration protects local edits; existing upgrade checks constrain view changes and reject changed definitions. Ordinary INSTALL_DEFINITION masks underlying reason. Preserve safe diagnostic reason; do not expose raw filesystem errors or delete history.
- Studio manifest currently composes layout/routine/prompt/tool/MCP/symbolic-memory editors; alias/chat composition requires reconciliation. Jeeves manifest currently owns structural editor views. Keep compatibility until replacement works and safe migration is verified.
- Existing SITE projection functions in WebLayoutMONO/WebEngine/core/site-tree-projections.js already derive breadcrumbs and immediate children. Reuse rather than duplicate.

## Ordered file-level implementation worklist
1. P0 preflight: verify branch HEAD; read SYSTEM_GUI_AGREEMENTS.md and latest owner decisions. Complete selected mount/adapter operation matrix against adapter_registry.py, mount_registry.py, State and DWH. Compare supplied canonical CCF 2.4.2, NodeTypes 1.15.1, Dependency Rules 3.11.0 with repository pins and affected definitions; no canonical changes. Full conformance not yet established. Legacy 1.8 archive comparison remains unverified.
2. P0 installer: inspect install.py migration helpers and manifest schema; improve controlled rejection diagnostics, preserve explicit migration and local edits. Add owner-run regression cases in tests/system/test_build.py or existing relevant installer tests.
3. P1 Q composition: inspect AIGMos.py local_chat_selection/attach_local_q/build and system/cm/q/{composition,service,profiles,roles,chat}.py. Reuse model selection; verify structural rebinding lifecycle, active jobs and role digest validation. If no safe live mechanism exists, use explicit existing boot/restart activation rather than inventing hot reload. This is a proposed conservative fallback, not an approved new contract. Resolve #CHAT/#ROLE mapping before writes; stop for owner decision if existing contracts cannot support it. Preserve independent history roots and explicit tool grants.
4. P1 Chat Editor: compose independent library/metamodules/chat_editor package using existing definition editor and scoped CS owner operations. Inspect library/metamodules/{alias_editor,prompt_editor,tool_editor,mcp_editor,routine_editor,symbolic_memory}/install.json and views. Update studio/install.json and studio workbench/site templates using existing composition mechanism. No duplicate resource editors, implicit grants or runtime.
5. P2 Jeeves: library/metamodules/jeeves_chat/{chat.json,install.json,views/index.tmpl}; selected chat projection plus generic SymbolViewer history and optional generic CS/navigation/context/runtime controls. Move structural authoring into Studio only after replacement and migration are safe. Preserve existing published local edits, role and history.
6. P3 GUI: audit system/library/expose/webengine.py, WebLayoutMONO/WebEngine/core/{composition,site-tree-projections,renderer,actions}.js, Style/{style,webengine,webgui}.css, Style/themes and tokens, and WebEngine/Style contracts. Confirm ownership before edits. Shared minimal default; scoped optional MetaModule overrides; single breadcrumb, immediate children only, no sidebar on leaves, no duplicate navigation, composer-adjacent actions, compact controls, responsive overflow and focus. No branded hardcoded renderer. Context meter uses real counters, stale on model change.
7. P4 generic chat capability backlog: reuse admitted existing actions for prompts/tools/MCP/files/memory/exports; no invented capabilities or dependencies. JSONL/CSV/MD/HTML exports already reported committed; PDF unverified. All capabilities selectable per chat, not Jeeves-specific.
8. P5 owner acceptance: prepare existing system test coverage (test_chat.py, test_q_composition.py, test_build.py and relevant SITE tests); do not execute runtime tests. Owner checks two independent chats, model switch/history, AC boundaries, migration/local edits, visual widths and full suite. Commit implementation, update worklist/handover, then one-way backup complete changed MetaModule directories with exact source commit/blob identities to AIGMos-metamodules. AIGMos-1.9 remains SSOT.

## Remaining readiness gates
Structural Q rebind, final WebGUI/Style ownership, selected mount permissions and canonical compatibility are not fully verified. No runtime tests, source implementation or package backup performed in this preparation checkpoint. Do not claim ONESHOT_READY until gates are resolved. Existing owner decisions supersede historical plans; locked contracts remain unchanged.

---

# Current ordered worklist — 2026-12-26

Read CURRENT_ARCHITECTURE.md first. This list supersedes conflicting historical ordering. All items pending unless verified against current source and owner results.

## Owner direction — CS semantic recovery and Studio ownership (2026-12-26)

Supersedes conflicting editor/CS composition assumptions below. SITE shell remains required.

### P0 — symbol-directed CS audit and optimization
- [ ] Use owner-supplied latest 1.8 archive (new(3).zip) as semantic reference, not replacement architecture. Record exact source evidence and archive digest when available.
- [ ] Inventory actual registered commands; compare operation × symbol type, argument direction, resolution, resource owner delegation, side effects, errors and authorization. Classify equivalent, partial, missing, superseded or unverified.
- [ ] Symbol type determines resource mechanism. Audit parser/dispatcher, selected adapters and owners as one call chain; runtime resources are not merely stored data. Optimize existing delegation; no parallel parser or registry.
- [ ] Trace rm → delete through state.delete: KV, subtree, routine, trigger, event, runner, layout and nested resource removal; verify runtime cleanup and persistent definition ownership. No duplicate deletion command.
- [ ] Trace emit → event.emit through TER: event admission, manual trigger submission, trigger-to-event dispatch and errors. Keep event.emit; restore only missing capabilities.
- [ ] Verify run <command> executes as-is; run &source executes routine once, ordered, with nested calls and controlled failures. Runner lifecycle commands are not substitutes.
- [ ] Audit cp <src> <dst> against state.copy; canonical cp, no redundant copy operation.
- [ ] Audit remaining legacy command families: CRUD/list, import/export, mapping, expressions/math, bindings, TER lifecycle, HTTP/OSC, help/control and packaging/expose. Check exact legacy names and semantics before declaring gaps.
- [ ] Preserve current Q backend/provider changes. q <role> <prompt>; qc.<alias> <output> <prompt1> ... <promptN>; every operand after output is an ordered prompt part. No obsolete Q ownership.

### P0 — shared primitives and editor boundaries
- [ ] One CS Panel: optional default chat; ordinary input in chat mode sends q for that role, run <command> uses existing CS semantics; without default chat input is ordinary CS. All paths use existing parser. No separate chat send execution path.
- [ ] Generic SymbolViewer projects selected symbol, including chat history; no data ownership. Chat owns ChatRole and history; #CHAT is owner-directed address direction, exact storage mapping to verify. Same history across CLI/TUI/WebEngine and model changes.
- [ ] Routine Editor exposes all & routines including editor actions and its own actions, dot-separated names, .cs one command per line, nested routines, system library RO.
- [ ] Prompt Editor alongside Routine Editor: edits #P only. Editor actions use routines (run &name); no separate prompt orchestration.
- [ ] Alias Editor edits KV alias bindings only; default Ollama, explicit provider-qualified aliases, installed profiles, history retained.
- [ ] Role Editor edits ChatRole only; Jeeves core resides there. Verify existing role adapter and #CHAT mapping before migration.
- [ ] Tool, MCP, Symbolic Memory and Layout editors each edit only their own resource domain. Layout exports .tmpl. Trace existing save callbacks to parser; no renderer-owned persistence or parallel execution.
- [ ] Compose independent MetaModules into Studio and Jeeves. Current Studio manifest lacks Alias/Role Editor; routine/prompt/alias manifests have empty routine bindings (not proof of absent backend commands). Audit and fill existing structure.
- [ ] No new dependencies, runtime abstractions or mechanical legacy restoration. AC integration not required in this increment; retain existing active-AC boundaries. No autonomous tests; owner runs locally. No locked contract changes. Backup changed MetaModule definitions with source provenance after authorized implementation.

Evidence inspected: tree 361d370f891f03129ccc18e40fbf255bbb675cce; system/library/commands/basic.py, delete.py, event/emit.py, basic/bindings.json, system/hc/cs/command_registry.py, Studio and editor manifests. Backend equivalence not established; no confirmed missing-command count. Worklist, not runtime acceptance.

## Current owner priority — SITE navigation shell (2026-12-26)

- [ ] Inspect existing `projectBreadcrumbs`, `projectLocalNavigation`,
  `createWebEngineShell`, selected SITE publication/routes and Style.
  Do not add a parallel hierarchy or menu definition.
- [ ] Place a single root-to-current ` : ` breadcrumb in the shared top bar,
  immediately before content; link published ancestors, mark current.
  Remove duplicate root/page titles and old global nav in this shell.
- [ ] Render current page's immediate children as the only left navigation;
  omit pane for leaves. Keep navigation structural, not a hard-coded
  chat/editor action list. Content is current page's .tmpl, right pane
  only when its layout includes it. TUI uses same semantics.
- [ ] Reconcile the current chat action rail and editor sections with
  declared SITE pages/explicit panel controls without losing functionality.
  No implicit changes to installed package snapshots or editor permissions.
  Keep alias/model, context meter, prompt CRUD, Tool/MCP authoring and chat
  history functioning. One shared generic implementation.
- [ ] Local owner verification: root/child/grandchild/deeper hierarchy,
  sibling exclusion, ancestor navigation, leaf with no left sidebar, selected
  separate SITE targets, ordinary pages without chat, chat at root and nested
  chat, narrow/wide layout, no duplicate page/role labels, reserved route and
  unselected access rejection, history/session intact during navigation.
  Add regression source using existing test harness; do not run autonomously.
- [ ] Continue prior work after shell is accepted: general reusable
  Routine/Prompt/Tool/MCP/Alias/Symbolic Memory/Role/Bot/Chat editor
  composition, typed model settings and explicit tool grants/invocation.
  No fabricated sampling controls, monitors or capabilities.

Current implementation baseline 2689fe890a53ef29c6117dd63de9d7e9d58261bb; see ACTIVE HANDOVER.
Previous worklist entries describe incremental source work, not runtime
acceptance. No implementation code changed by this documentation decision.

## First implementation increment — live model selector (source prepared 2026-12-26)
- [x] Local Jeeves model/budget selection through the existing WebEngine panel and scoped STATE, no restart. Legacy boot profile remains fallback, CS queue aliases unchanged.
- [x] Exact installed digest resolved server-side; per-admission model snapshot, model-specific local deferred authority, history retained, telemetry includes provider/model/digest/request ID.
- [x] Extend BUILD.local_jeeves_expose for invalid selections, switching, context, restart and queued snapshots.
- [ ] Owner runs regressions and verifies live browser behavior.
- [ ] Provider Alias Editor, multi-chat shared provider setup, separate load/generation profiles, locked-contract migration and remaining P0/P1 closure.

## Provider alias increment — 2026-12-26 (owner tests pending)
- [x] One existing Q owner document supports separate local provider definitions and legacy queue/default model profiles. Explicit offline migration; no provider registry or BOOT write.
- [x] Provider Alias Editor MetaModule view and reusable WebEngine projector, composed in Jeeves; endpoint add/update via offline owner command, loopback Ollama only.
- [x] Per-chat provider/model selection among configured aliases, provider-specific inventory and digest, snapshot across queue and restart, existing chat history unchanged.
- [x] Extend scripted BUILD and Ollama tests for provider alias isolation, migration, invalid selections and provider switching.
- [ ] Owner runs regressions and live WebEngine check. Alias deletion, LAN/remote provider policy, Studio composition, independent multi-chat provisioning and load/generation profiles remain open.

## Tool/MCP authoring increment — 2026-12-26 (owner tests pending)
- [x] Shared JSON definition editor reused by Studio and the normal Jeeves #SITE; independent Tool/MCP panel templates and package ownership.
- [x] List/load/create/update/delete owned #T and #MCP documents, existing CS validators, explicit MCP discovery and selected tool names; no new registry or execution grant.
- [x] Deny cross-scope names, invalid write handlers, external MCP hosts and public authoring; direct standalone editor routes cannot send chat or mutate other definition types.
- [x] Explicit owner migration of existing extended LIB mounts; no BOOT config mutation.
- [ ] Owner runs regressions and browser checks, including invalid definitions and fake MCP discovery.
- [ ] Next: explicit role/tool/MCP binding admission through existing ToolDispatch/Q/TER; model-callable execution only after authority, provider capability and real FS-MCP scope checks.

## P0 — structural closure
- [ ] Verify HEAD, pinned CCF/CW/NodeTypes/Dependency Rules, selected manifests and current source. Record actual CS registrations, providers, effects and duplicate commands.
- [ ] Map Q provider alias, independent model/profile, parameter ownership, chat bindings and migration; preserve history and other chats.
- [ ] Map MetaModule originals, installed definitions, shared System Library and scoped memory ownership; eliminate dual writable SSOT.
- [ ] Audit #WEB -> StaticHTML and #SITE -> WebEngine against imported contracts and actual adapters; no intermediary #WEB store for WebEngine. Escalate locked-contract conflicts.
- [ ] Map local/active-AC authorization and Expose ingress; no implicit grants.

## P1 — Jeeves model and authoring vertical
- [ ] Provider Alias Editor and independent Model Selector; provider-native model/ModelFile inventory, next-turn switch without restart, in-flight snapshot, controlled errors.
- [ ] Model settings: load vs generation options, explicit context, presence_penalty=0 where supported; no invented capabilities.
- [ ] Context Meter: actual inference metadata correlated to provider/model/request; stale on switch; unknown if unsupported; no tokenizer dependency or extra inference.
- [ ] Shared Prompt Editor: system RO/user RW, ordered explicit bindings, compact development prompt.
- [ ] Native .cs install/execution and Routine Editor; verify nested calls, QC completion, retry and TOOL loop semantics using actual primitives.
- [ ] Role, Tool and MCP Editors; explicit tool selection and scoped authorization before model invocation.
- [ ] Symbolic Memory, Bot/Chat Editor; isolated histories, explicit project/MetaModule memory and binding ownership.
- [ ] Layout Editor and Studio composition; .tmpl only, shared projection, three-attempt layout proposal/lint flow and separate human publication.
- [ ] Compose each completed capability into Jeeves #SITE and Studio; complete package definitions and backup with source provenance.

## Acceptance
- [ ] Extend existing tests, owner runs build/boot and browser checks; model A/B, two chats one provider, persistence, invalid model, telemetry, authorization, routine closure and site/static separation.
- [ ] Report observed vs unverified results and blockers. No autonomous execution, no locked contract changes or implementation commits without explicit owner authorization.

---

# Historical worklist (superseded where conflicting)

# CodeRunner vertical — AIGMos 1.9

Status: UNLOCKED development worklist, not a new canonical contract or production admission.
Branch: coderunner, base 33b6762cec416449da752f4f6036edd9e55893bd.
Reference implementation: Th3Hypn0tist/Code-Runner d165662120f980a5bb8492fc3984ff254622cec9.
The standalone application is reference material, not another runtime to integrate.

## Owner direction, 2026-12-24

CodeRunner is a MetaModule composition. Chats are compositions of history (STATE/DWH),
Q, roles, tools, MCP and a selected routine. Per routine master role and per-step role;
the Routine Editor is one reusable projector, full/embedded/compact. Routines are
ordered command lists and bindings. The runner does not interpret command semantics.
Symbolic memory is STATE in AIGMos; symbols resolve through selected mounts/adapters.

## Vertical increments / acceptance

1. **Protected execution spine** (implemented and deterministic fixture passed): existing BOOT, HC.TER, CS, AC/IAM,
   Q/QC, DWH, STATE and SQLite. A selected event admits a routine. A QC result
   is written to symbolic STATE, not a repository file. The next command must
   wait for QC completion. Unauthorized actor and resource requests are rejected. An invalid QC result cannot publish or advance the routine.
   Restart preserves the result. Mount #MCP:filesystem:FS to MCP/filesystem/FS.json
   with the existing explicit FILE adapter. Test-only role, user, policy, fixture
   inventory and provider are isolated in a temporary installation.
2. **Real CodeRunner tools:** reconcile existing #T registry with the new #TOOLS
   owner naming and argument-schema editor; existing #ROLES *.role addresses
   with extensionless symbol addressing. Select real FS-MCP instance/config
   via #MCP; adapter/tool command and actual MCP scope enforcement. Use existing
   read-only ToolDispatch first; no free shell, external execution or policy
   changes via model output.
3. **Real architecture task:** inspect repository through the explicitly
   selected FS-MCP read tools and produce #ARCHITECTURE in the module's namespace.
   Current resolved fixture address is #CODERUNNER:ARCHITECTURE; short local
   symbol resolution remains to be specified, not a second alias registry.
4. **MetaModule composition declaration:** reconcile existing module manifest and
   composition selection with selected role/tool/MCP scope, state mounts and Q
   binding. Reuse existing #Q history/queue and actual CS command families.
   No automatic grant from composition, mount or role.
5. **Routine Editor:** single reusable WebEngine projector for ordered CS list
   + binder, master/step roles; full, embedded and compact projections.
   Reuse existing TER validation/admission and actual AC boundaries; no parallel
   runner. Bind edits through CS; queued routine snapshots remain immutable.
6. **Chat projections:** chat type is a MetaModule composition with one locked
   routine; routine/tool/role outputs are drafts in the same relevant editors.
   State/history and retention semantics derive from actual STATE/DWH and Q.
7. **Full vertical dogfood:** authenticated WebEngine ingress → CS → TER → Q/AC
   → tools/MCP → STATE → projection. Read/write separation, revoke during run,
   deterministic failures, output verification; operator-controlled tool
   installation, shell/Python execution only after its execution boundary.
8. **Implementation closure:** reconcile canonical CW/contracts and selected build
   manifests, module provenance and dependency rules. Do not add a separate
   runtime, duplicate state or grant policy, or skip unresolved AC requirements.

## Execute first spine

From repo root: `PYTHONPATH=. python3 tests/coderunner_vertical.py`.
Optional real local Ollama: supply `--model <installed-tag> --digest <exact SHA256>`.
No repository is inspected in this increment; input is deliberately synthetic.
Default test is deterministic. Live model output is still operator-reviewed.
No production credentials, policy, network listener or repo updates.

## Expose / LIB increment

- [x] LIB JSON directory adapter, colon directory + dotted document-member routing;
  R/RW immutable installation capability. R denied even under a write grant.
- [x] One actual System routine in system/library/routines/coderunner.json,
  read through &R.system and admitted by existing TER.
- [x] Authenticated same-origin HTTPS REST panel for task + manually supplied evidence,
  selected local Ollama profile, output in STATE; deterministic scripted HTTPS fixture passed.
- [ ] Normal AIGMos Expose composition: WebEngine is the machine's front on
  TCP 80, bind 0.0.0.0; address/port are instance configuration, not transport
  constants. Keep authenticated privileged operations behind the selected AC
  boundary; HTTP front does not imply cleartext credential or token submission.
  Extend the existing Expose View with instance list, create/edit/remove,
  start/stop/restart, boot order and live status through CS and HC.EXPOSE.
  Currently new instance registration is boot-only; dynamic lifecycle is pending.
  Retire the separate CodeRunner launcher once the normal composition works.
- [ ] Live owner test and restart/resume of selected development installation.
- [ ] Real FS-MCP model-callable read tools, #TOOLSsystem/#TOOLS scopes, math and timedate.
- [ ] Reusable WebEngine routine projector and remaining editor System routines,
  MetaModule declaration and selected manifest closure.

## Expose management acceptance

- Module manifests declare recommended ports and parameter definitions; no implicit listener or reservation.
- Persist actual instance parameters separately; multiple instances per type.
- CS-mediated create/edit/remove/start/stop/restart and boot order through HC.EXPOSE.
- Enumerate local interface addresses without external IP services; wildcard binds expand to actual addresses. Distinguish LAN from public WAN; never infer NAT reachability.
- Display scheme, address and port; omit standard HTTP/HTTPS ports in URLs. Open/Copy endpoint actions; stopped instances clearly marked.
- Homebrain WebEngine front: 0.0.0.0:80. Do not run the whole runtime as root to obtain a privileged port.
- CodeRunner is a MetaModule behind normal WebEngine, not a separate listener.

### Local Expose panel increment

- Normal CP launcher now accepts the backward-compatible `instances` catalog for multiple selected StaticHTML instances, with explicit boot order and actual per-instance ports.
- `/expose` in the local CS View displays registered services, status, bind and concrete HTTP(S) addresses, and delegates start/stop/restart to existing CS actions. Refresh explicitly. Copy endpoint text using terminal selection.
- Add/edit/remove currently via the protected owner configuration before boot; live registration, browser Open/Copy controls and the actual WebEngine transport/AC composition remain pending. StaticHTML is not WebEngine.

## MetaModule composition — owner clarification 2026-12-24

This section refines the presentation and composition requirements above.
A MetaModule declares a coherent functional composition, including Layouts,
WebModules, schemas, routines, roles, tools, MCP selections, symbolic mounts,
Q bindings and event/trigger bindings. It is not a new execution engine.
A Layout (.tmbl in owner terminology; verify canonical repository extension)
 is a definition; a View is its runtime instance. Panels are reusable components
bound within the Layout. A CS panel can bind to a chat composition, including
routine-authoring workflows equivalent to the web presentation. WebModules
and Layouts are distinct presentation resources of the same MetaModule.

### Implementation sequence

- [ ] Inspect existing manifest, Layout/View/Panel, WebModule and schema contracts;
  reconcile naming and references before extending them. No parallel registries.
- [ ] Define MetaModule composition manifest with explicit resource references,
  dependency validation and selected composition admission; no implicit AC grants.
- [ ] Implement normal Expose lifecycle and management panel per acceptance above;
  bind panel into existing Layout/View mechanism, not a standalone UI.
- [ ] Integrate WebEngine as a normal Expose type, with instance port 80 on homebrain.
- [ ] Compose CodeRunner resources in one MetaModule: schemas, mounts, Q, roles,
  tools, MCP, routines, Layouts and WebModules. Remove separate launcher only
  after equivalent normal composition is verified.
- [ ] Implement real FS-MCP read tools and protected architecture routine.
- [ ] Bind reusable Routine Editor and chat-bound CS panel into console Layouts;
  provide equivalent web authoring through WebModules. Both use the same CS,
  routine validation and STATE; generated definitions are drafts until admitted.
- [ ] Verify shared state and routine semantics across View instances and web
  presentation, independent instance bindings, restart/resume and AC denial.
- [ ] Dogfood CodeRunner to author a MetaModule Editor; reuse the same composition
  mechanism to create subsequent MetaModules. No autonomous shell, tests or git
  execution by the CodeRunner bot.

Acceptance: one CodeRunner MetaModule composition supplies both console and web
presentation without duplicating domain logic or runtime state. A Layout is not
 a View instance; a Panel does not own its Layout. Verify actual repository
file extension before any rename or migration.

## Owner decisions — Coder / Studio dogfooding and System Library (2026-12-24)

These decisions supersede conflicting earlier development notes. CodeRunner was a working name; the MetaModule is Coder. Existing branch, fixture paths and historical identifiers remain until an explicit migration. Coder is the full AIGMos vertical integration test, not a separate runtime. It authors routines, bot configuration (including roles, models and inference settings), prompts and tool bindings using reusable editors and its own explicit library mount. Studio is a subsequent MetaModule built using Coder, for composing further MetaModules. Both use the same system capabilities and normal CS/AC admission boundaries; neither receives special authority.

#R is the routine namespace; #R:system is the System routine library. A MetaModule may supply its own routines, reference System routines, or combine both. All use the existing Routine Engine. #P is the prompt namespace; #ROLE is singular and extensionless at the symbolic level. Reconcile #BOT and #T bindings with current canonical contracts before migration; do not introduce parallel registries. Earlier Q and TOOLS naming proposals require reconciliation with later owner decisions.

AIGMos system/library is the SSOT for reusable System definitions (routines, prompts, roles, bots, tools and libraries). The aggregate backup destination is https://github.com/Th3Hypn0tist/AIGMos-1.9-System-Library.git (main; public). Backup flows from AIGMos to this repository; no automatic reverse sync or runtime dependency. Preserve the System Library tree and provenance. The existing individual library backup destinations remain separately configurable. Single/all backup operations use the same restricted operator-authorized tool and reusable panel/projector. No secrets, private data, runtime state or unapproved third-party content may be published. Verify publication rights, especially S3D, before any push. Restore is a separate explicit operation. Normal System Library mounts remain R; authoring drafts does not grant System write access. No autonomous shell, tests, git or execution by bots.

Acceptance: Coder produces reusable routines and definitions; Studio consumes them to compose new MetaModules; subsequent improvements benefit both without duplicated execution or permission mechanisms. Human admission remains required. These are owner requirements, not claims of implementation or canonical validation.

## Shared layout projection increment

- Implemented (not executed/validated): `system.view.engine.project_web_layout` derives the layout-only tree from the same `.tmpl` parser used by console Views; WebEngine 0.17.0 accepts this as optional `#WEB.layout` and mounts the existing ordered projector placements in matching panel slots. The layout cannot declare renderer URLs, CS, bindings or authorization. Browser geometry is responsive, not guaranteed terminal pixel/cell parity.
- DWH producer selection of the MetaModule template and projector bindings, CW validation, actual WebEngine Expose transport and authenticated Coder editors remain pending. No new standalone runner or listener.
- Owner checks from repo root: `PYTHONPATH=. python3 tests/test_web_layout_projection.py` and `node --test system/library/WebLayoutMONO/WebEngine/tests/composition.test.js`.

## Normal public WebEngine Expose increment

- Implemented (owner execution pending): normal `AIGMos.py` CP selection registers WebEngine and StaticHTML independently with HC.EXPOSE. New onboarding selects both but starts neither; explicit `boot_order` controls autostart. Existing static-only configuration is backward-compatible. New mixed catalogs use the selected instance network IP unless an explicit per-service bind is configured; both ports default to 80. The OS bind remains authoritative; conflicting autostart endpoints are rejected, and manual conflicts do not replace the first owner.
- WebEngine's public transport serves the selected library assets under /lib/webengine/, /lib/webgui/ and /style/, and accepts trusted, explicitly selected public page asset routes from a host composition. HTTP does not route into the filesystem, accept credentials or expose DWH/STATE/CS. No MetaModule layout/policy is inferred by the transport. The bare local profile displays a transport-ready front, not the Coder UI.
- Shared public route validation is also used by the authenticated TLS REST binding, replacing the former hardcoded three-asset limit. /rest and /rest/* cannot be public asset routes; protected operations remain subject to the existing IAM/AC ingress.
- `/expose` in the normal Console includes P for the OS socket inventory, F refresh, and existing S/X/R operations. Existing installations must select the WebEngine instance once in their owner config (see `development/config.exposes.json.example`); live registration/config editing is still not implemented.
- Owner check: `test build` includes BUILD.webengine_expose. No tests run by the coding bot. The authenticated foundation control/selection, Coder MetaModule DWH producer, actual editor routines and sandbox remain open.

## Protected local Expose control and normal Coder development selection

- Implemented (owner execution pending): opt-in active-AC Expose facade in BOOT. Exact selected instance resource identity is supplied by the trusted composition; CS command grant and separate live resource read/start/stop grants are required. Inventory filters unauthorized identities. Lifecycle commands are direct local CS only, not remote ingress, nested calls, TER or deferred inference. No raw owner registration/binding API is exposed.
- Normal `AIGMos.py --profile coder` selects the existing secured development vertical in one BOOT / one ConsoleSession. Explicit `--initialize` creates a new isolated owner-provisioned fixture directory; never changes an existing normal installation. Restart reads its existing config and private grants, uses a fresh volatile operator session token, and does not recreate storage or grants. Network bind is in config/config.json; port, TLS identity, exact host and optional boot_order are in config/exposes.json.
- The selected HTTPS WebEngine instance is stopped by default and starts from the same /expose panel. Its explicitly selected public assets include the WebEngine library and existing Coder single-routine test page; REST/TER/Q remain on the existing authenticated path. No insecure HTTP token ingress. The old fixture launcher remains for historical compatibility.
- The page is still the earlier Coder test UI, not the finished .tmpl/DWH Studio/editor composition. One selected system routine, manual evidence, no FS-MCP model-callable loop, no approved Python/sandbox or persistent editor admission. Full common source-manifest/CW closure and the general protected multi-MetaModule deployment remain UNLOCKED. Tests added/updated, not run by the coding bot.

## System Library owner backup and onboarding

- The aggregate same-owner public backup preserves the selected AIGMos source paths and original license/provenance notices. AIGMos is SSOT; the backup is not a network dependency. `system/library/manifest.json` is the explicit bundled-file import selection, not a second catalog of symbolic authority. Update it when adding/removing bundled files. The backup also preserves the bundled `library/setups` declarations separately.
- Normal onboarding explicitly asks whether to install the bundled System Library before the final configuration preview and confirmation. No is the default. Yes copies only selected local source bytes to the installation's `system/library`; an in-place checkout already contains that library. Existing different content is never overwritten, and no content is executed. No automatic reverse sync, network fetch, grant or mount is created. Existing symbolic namespace/mount migrations remain pending.
- The system configuration is still the onboarding commit marker. A matching previously imported tree can be retried; an incomplete/different tree requires explicit owner recovery. Owner test: `test build` includes the import choice and no-overwrite checks. Not executed by the coding bot.

## Coder complete command closure — owner requirement 2026-12-25

Mandatory: every executable command in every routine resolves to an actual CS command implemented by a selected System or User Module. A routine is composition, not a command implementation. No placeholders, implicit Python calls, invented commands, parallel dispatchers or Coder-specific bypasses. Reuse existing commands first; add missing primitives to their proper owner. The following is an ordered worklist, not a declaration of new command identities.

- [ ] Inventory all existing CS registrations, source owners, manifests, argument interfaces, effects and selected profiles. Inventory every routine step (including nested routine references) and map it to its actual provider. Start with the seven existing coderunner.json routines: set and qc.architect/review/plan/implementation/routine/role/tool. Verify each QC binding in the selected normal instance, not merely the fixture.
- [ ] Resolve symbolic library bindings (#R:system, #P, #ROLE, #BOT, tool and #MCP namespaces) against canonical contracts. System library R; explicit User Module authoring mount RW. Implement missing list/read/create/update/delete primitives through existing CS and adapters; no System writes from draft editing.
- [ ] Routine editor: list/read/draft/create/update/delete, ordered step editing, argument and role bindings, validate, human admission, run/status/stop through existing TER. Immutable admitted execution snapshot.
- [ ] Prompt and role editors: list/read/draft/edit/delete, generate through selected QC, validate and human admit. Bind prompts and roles to routines/bots without granting authority.
- [ ] Bot editor: list/read/draft/edit/delete, selected model/weights, context and inference settings, role/prompt/tool/MCP/routine bindings. Reuse existing Q/QC execution where selected; reconcile public symbols before migration.
- [ ] Tool editor: list/read/draft/edit/delete, argument and result schemas, Python snippet source, validation, manual sandbox test, human approval and admitted invocation. Sandbox is a User Module dependency under metamodule-dependencies; no autonomous testing, shell or git. Missing sandbox fails closed for the requiring operation.
- [ ] MCP editor: list/read/draft/edit/delete instance configuration, selected tool discovery and invocation, status, explicit scope and AC enforcement. Real FS-MCP read/write only as individually authorized.
- [ ] Chat: session create/list/read/close, history read/summarize/clear, send/regenerate, selected routine execution and result projection. STATE/DWH and existing Q/QC; no duplicate history.
- [ ] Library and backup: list/read mounts and selected definitions, explicit owner-authorized single/all backup, provenance and result reporting; no automatic restore or remote writes by bots.
- [ ] Populate complete executable System routine library and supporting prompts, roles, bot/tool definitions and manifest file selection. Coder-specific compositions and commands belong to selected User Modules where appropriate; shared primitives remain reusable.
- [ ] Compose Coder pages/panels from .tmpl and admitted MetaModule structure, with event/trigger/action bindings through existing CS/TER. Normal Expose lifecycle; no hardcoded Coder routes in WebEngine.
- [ ] Add closure validation to existing admission/build mechanism: reject unresolved, ambiguous, unselected or incompatible command providers, invalid argument bindings and unresolved nested routine references. Verify actual CS registration and source/manifest correspondence. AC checks remain mandatory at execution; successful structural validation never grants permission.
- [ ] Add native positive and negative fixtures for each command family and full Coder workflows, including missing provider, denied operation, immutable snapshots, restart and shared console/web state. Owner runs tests locally.
- [ ] Acceptance: fresh normal instance with selected Coder composition and imported System Library supports all editors and routines; Coder can author Studio without adding a separate runtime. No routine is marked complete while any required command/provider or binding is missing.

Track each routine with its exact symbol, step index, command identity, provider module/source, selected profile, interface/effect, validation and owner-test status. Mark unresolved entries UNLOCKED; do not treat this worklist as canonical admission. Command identities beyond the existing routine inventory are deliberately not invented here.

## Routine draft validation increment (owner execution pending)

- BASIC now registers `run.validate <routine-symbol>` whenever TER is selected.
  It reads through the existing guarded STATE facade and calls the exact TER
  snapshot validator also used by reload/admission. CSo is the validated step count.
  Unknown/unselected command identities, forbidden activation, malformed CSi,
  empty sequences and ambiguous legacy indexed objects fail; validation neither
  runs nor queues steps. This is command-head closure, not argument-schema,
  authorization, transitive event closure or provider availability proof.
- Fresh isolated Coder installations grant the operator get/set on the
  exact persistent User LIB draft `&R:coder.draft` via existing CS; no wildcard
  or automatic grant migration. Active AC delete is deliberately denied by the
  current boundary; clearing the draft uses set with an empty list. No delete bypass.
  The existing System LIB remains adapter-enforced R.
  The historical `&R` addresses are intentionally unchanged pending #R migration.
- Manual CS exercise: `set &R:coder.draft ["get &R.system:coderunner.architecture"]`,
  `run.validate &R:coder.draft`, `get &R:coder.draft`, `set &R:coder.draft []`.
  This does not admit a routine. Native BOOT and protected Coder fixtures extended.
  Owner runs `test boot` and `PYTHONPATH=. python3 tests/coderunner_expose.py`.
  The selected profile still binds one QC alias, not all seven concurrently;
  general editor admission, namespace migration and WebEngine controls remain open.

## Coder multi-workflow composition (owner execution pending)

- Fresh normal Coder development initialization selects all seven existing System
  routines by default; each has its exact QC binding, pinned role, trigger/event/
  runner and separate input/status/output scope. One selected BOOT, no second runner.
- Existing selection flag may restrict the new installation to one workflow. Old
  single-workflow roots retain their copied definitions and private policy unchanged.
- HTML development projection selects a fixed workflow route; no arbitrary CS ingress.
  All results are drafts. No implicit grant migration, file execution or tool admission.
- Native protected integration fixture extended for all seven commands, result isolation
  and interrupted restart. Owner execution pending. The generic .tmpl-driven editor
  projection, MCP tool loop, actual Studio authoring, prompts/bot/tool editors and
  explicit admission remain open. Same-workflow multi-client submission is not atomic.

## Coder Routine Editor first vertical (owner execution pending)

- Reusable draft editor in the existing HTTPS Coder page. Load the selected System
  routine, load a User draft, optionally import an actual JSON string array from QC,
  edit/reorder/add/remove CS lines, save and explicitly validate the saved draft.
- System routine `&R.system:coderunner.editor.save` is an actual TER sequence:
  status, submit reset, `state.copy #REST:editor:draft &R:coder.draft`, status.
  The new BASIC `state.copy <source> <target>` uses the selected STATE facade for
  both operations, requiring read and write authority separately; it never
  interprets or executes the value. No REST ingress or AC semantics changed.
- GET validation uses the existing restricted expression mapping to
  `run.validate &R:coder.draft`. Invalid or empty drafts may be saved but cannot
  validate. System LIB is R; the validated draft is not executable admission.
- New development roots (scope_version 3) select the exact editor trigger, event,
  runner, System save routine and resources. Existing roots remain unchanged;
  editor is hidden if it was not selected. This is a fixed single draft slot,
  not a simultaneous multi-client editor or the final .tmpl/DWH projector.
- Owner tests cover typed copy, real registry correspondence, protected REST
  save/read/validate, rejection, restart preservation and System R. Corrected
  the earlier routine validation fixture to use a $ symbol for legacy indexed
  objects; & requires an array. Tests not executed by the coding bot.

## REST direct event admission (owner clarification, owner tests pending)

- REST # POST still writes validated JSON to the route-derived #REST symbol.
  An optional trusted exact POST path -> TER event binding emits the fixed
  `event.emit <name>` CS command only after a successful write and before
  optional response evaluation. No request-derived command or event identity.
  GET and $ mode never emit. Authenticated requests use the same live IAM
  credential for each command; TER independently checks the event and runner.
- New Coder roots select scope_version 4, with eight event bindings (seven QC
  workflows and editor save) and no trigger definitions or trigger actor.
  The POST /run and /editor/save payload "queued" and the subsequent runner
  status share the same #REST key. Three real CS steps per routine; no boolean
  submit latch/reset and no extra status copy. Direct CS writes do not emit.
- Existing v1-3 roots keep their already-copied routines, trigger definitions
  and private grants. No automatic migration or authority expansion.
- A successful emit is admission to the TER event queue, not routine completion.
  A write followed by a failed emit/response is not rolled back; the HTTP call
  fails, and any queued-looking status must be inspected/reset by the operator.
  Repeated valid POSTs each emit; no deduplication, transaction or automatic replay.
  Existing single-operator mutable input model remains.
- Native REST and authenticated fixtures cover same-payload repeated emission,
  fixed event mapping, no GET trigger, denied write/event, missing event and
  write preservation after failed emission. Coder fixture verifies ordinary
  STATE writes do not launch routines and interruption/restart remains safe.
  Tests not executed by coding bot.

## Two editor variants / separate chat histories (owner clarification)

- One reusable authoring panel and one existing Q Chat implementation. Routine
  content is an ordered CS array in the existing User routine mount; prompt
  content is exact text in the new explicit text-only #P LIB mount.
- One shared editor role and pinned local Ollama profile, two explicit Q aliases
  (editor_routine, editor_prompt) and independent persistent STATE histories
  $Q:coder:routine:ch and $Q:coder:prompt:ch. The same browser chat component
  switches history by selected editor. No transcript copy, implicit clearing,
  cross-editor context injection or second chat engine.
- Direct REST binds the prompt save and both chat turns to real System routines.
  Both save paths use state.copy and their existing typed STATE boundaries.
  Prompt text is a draft, not an installed role or automatic system instruction.
- New development roots select scope_version 5; previous roots keep their
  already provisioned resources and UI capabilities. Shared tools are still
  unselected in the Coder composition: both chats use the same empty tool scope.
  Real common FS-MCP selection remains pending. No new tool grants.
- Native Ollama adapter now exposes plain nonstreaming Q chat through the same
  local adapter. Existing QC invocation stays unchanged. Tests cover prompt
  type/restart, chat separation and continuation, shared role and transport;
  owner execution pending. The .tmpl-driven generic projection and actual
  prompt/routine admission still open.

## Owner correction — module-specific installation

- One AIGMos entrypoint and one instance; no separate Coder profile, root or launch marker.
- System Library import is definition provisioning only: #R:system and #P:system read-only, #R and #P user definition libraries read/write. System roles stay in their existing physical role library.
- Imported routines are not & routines. Module-specific install is a separate explicit operation: each module owns its installation definition and selects its needed library definitions. No implicit runner, event, tool, role grant or Expose activation from import.
- Coder installation still needs a real module-specific install operation and selected normal Q/QC/TER/AC/WebEngine composition. Validate every referenced CS command before admission; the ordinary local runtime does not yet include all of Coder's QC commands.
- Owner checks: native BUILD.onboarding_system_library plus normal startup and Expose tests. No autonomous execution.

MP/HardCore minimal build closure remains unchanged. LIB is an explicit CP build selection only; install and authoring are optional desktop/runtime capabilities, not requirements of AIGMos itself.

## Owner decisions — editor composition and first explicit install

- Studio is initially a simple template editor (.tmbl in owner terminology;
  the existing layout parser reads .tmpl). Every editor has its own .tmpl.
  Views are compositions of panels, and their geometry is projected through
  the existing project_web_layout. Do not fork a separate HTML application
  per editor. Composite/reusable panel templates and the actual editor panel
  bindings are the next view-layer work, not new runtime primitives.
- Build the minimal Studio view editor first on the UI side, with a hand-written
  initial template; then use Studio to compose/change Routine and Prompt
  Editor views. Their storage/save services are independent of Studio and can
  be installed now. Chat editor comes after these, using Studio and the common
  chat panel with per-editor histories. No need for chat to bootstrap Studio.
- The optional CP install command reads an explicitly selected module's own
  library/metamodules/<id>/install.json. It validates real CS command closure,
  module-owned & targets, prompt references and explicit event/runner links.
  It copies library routine arrays into & only on explicit install and restores
  their installed snapshots after reboot. No import invokes install; no
  installation starts a runner, grants authority or opens Expose. Exact
  installations are idempotent and changed definitions need explicit migration.
- Coder supplies only two installed save services at this stage, and two
  module-owned .tmpl view declarations. No chat/Q, authenticated WebEngine
  editor binding, or source-code editing is claimed. The editor panel type is
  still a declaration until registered; do not confuse template parse with a
  live UI. The routine draft remains a library definition; validation is
  separate. The protected multiuser install binding and upgrade/removal
  lifecycle still require implementation. Ordinary local CP only.
- Owner checks: BUILD.module_install and BUILD.real_closure. Not run by bot.

## Latest owner clarification — 2026-12-25 shared GUI / Studio first

Read [GUI_ARCHITECTURE.md](GUI_ARCHITECTURE.md) and [HANDOVER.md](HANDOVER.md) for the current plan; they supersede the older ordering and provisional startup instructions. #SITE consists of .tmpl data; directories give main-page/submenu hierarchy, nested .tmpl gives reusable panel composition and basic layout. TUI and WebEngine derive the same structure; WebGUI renders the panels and Style can freely arrange them. StaticHTML/custom WebGL remains independent. Studio is a simple layout editor for placing panels across the page, including its own .tmpl; it is the first UI to build. Use Studio for Routine/Prompt views and then Chat Editor with shared chat/tools and separate histories. No new runtime or duplicate layout schema. Existing WebEngine #SITE/#WEB DWH contracts require explicit reconciliation; exact inter-template references and main-page convention are still open. Normal install/save implementation is in 3c9064c; owner tests pending. Next actual coding: shared resolver + #SITE hierarchy -> Studio layout editor -> actual normal WebEngine/TUI projections; do not advance to Chat Editor before usable Studio.

## Shared template resolver increment (owner execution pending)

- Added selected-map recursive .tmpl include resolution in existing ViewEngine
  and a derived SiteTree compatibility helper with explicit DWH Page IDs.
- Both ViewEngine.compose_site and project_site_layout share the resolver and
  preserve existing panel binding/geometry semantics. See GUI_ARCHITECTURE.md
  for the provisional include and index conventions and the exact boundary.
- Added owner-run fixtures: `PYTHONPATH=. python3 tests/test_web_layout_projection.py`.
  No autonomous execution. No new selected dependency, locked contract or
  public mutation endpoint. Still open: real #SITE/#WEB producer/host selection,
  panel parameter inventory, Studio seed and authorized edit/save/publish.
- BUILD.real_closure remains owner verification pending; request precise local
  failure output if still failing. Do not mask the error.

## Local #SITE / console preview increment (owner execution pending)

- Owner reported previous shared resolver fixture passing.
- Selected `#SITE` SQLite mount via ordinary config, explicit Page IDs in
  layout root, derived tree and geometry, actual local CS tree/preview/publish
  commands with source manifests. One draft slot, no direct filesystem write.
- Hand-authored Studio console seed and normal /site preview /cs navigation.
  No authenticated browser write or interactive graphical editing yet.
- Corrected INSTALL misplaced HC.STATE dependency declaration, without
  changing private HC.STATE or build rules. Owner tests: BUILD.real_closure,
  BUILD.site_local and BUILD.module_install, normal `test build` / `test boot`.
- Next: actual reusable Studio panel inventory and graphical placement/
  reorder/resize/binding authoring, authenticated DWH/WebEngine composition
  on the same #SITE data. Preserve existing domain services.

## Recursive table Studio editor (owner execution pending)

- Owner result 318/318 for preceding runtime increment.
- Existing parse_layout tree is the editor model. Nested table rows/cells,
  panel placement, relative sizing, reorder, cross-cell move, declared
  inspector, one-edit undo and .tmpl serialization. Preview uses existing
  plan_layout. No free pixel placement model.
- Normal /studio entry uses owner-selected #SITE or single draft,
  existing View and CS, actual Studio seed .tmpl, selected factories.
  Save draft and explicit publish remain separate; no autonomous action.
- Owner tests: BUILD.studio_layout exercises nested edits and real
  local CS publication. Manual /studio keyboard/editor acceptance pending.
- No authenticated WebEngine editor yet; selected Coder editor/Q/chat
  providers and general symbolic bindings remain unimplemented.

## Shared Studio authoring surface (owner execution pending)

- Shared selected panel catalog; local `site.edit` pure typed CS editing
  and private inspector/preview projection. Existing STATE save/publish
  unchanged. BUILD.studio_layout covers pure nested creation, invalid
  binding/direction rejection and no implicit STATE write.
- Candidate Studio projector renderer composes the existing seed and
  draft geometry, edits only through selected injected capabilities.
  Not exposed or mounted yet. No duplicate layout engine.
- Next: normal protected WebEngine composition and selected action
  adapter for Studio; then owner browser acceptance, template inventory/
  creation workflow and additional actual editor pane providers.

## Selected source and guarded authoring bridge (owner execution pending)

- Explicit shared SITE registrar and site.open/site.save. TUI uses
  site.open and validated save. Exact JSON site.publish avoids reading
  a possibly different global draft. Path-only compatibility remains.
- Complete guarded navigation for whole-site validation; hidden children
  reject the operation rather than being silently ignored.
- StudioActions selects only open/edit/save/publish through actual BOOT
  authenticated ingress capabilities. EXPOSE.studio_action_bridge covers
  live IAM/AC denial, revocation, exact publication and arbitrary action
  rejection. BUILD.studio_layout covers bootstrap, save and exact source.
  AC.resources covers complete vs filtered navigation.
- Next: decide/select the normal checkout's existing IAM provider and AC
  canonical resource/structural selection, then compose the protected
  HTTPS WebEngine and browser transport on that foundation. No listener,
  routes or credential bootstrap introduced in this increment. Existing
  normal public WebEngine is unchanged. Owner runs test all.

## 2026-12-25 owner decisions — superseding earlier work order and security gating

Read CODER_IMPLEMENTATION.json as the current implementation plan. Normal WebEngine must be usable on the LAN using the existing one-time-password/session mechanism and TLS. Final IAM/AC integration is deferred; the dedicated IAM machine is not ready. Keep existing boundaries and document AC requirements per operation; no arbitrary public CS/state write endpoint, no alternate runtime or IAM. OTP is development ingress authentication, not operation-level authorization. Reuse existing mechanisms and expose only selected actions. No public exposure.

Studio is infrastructure: recursively nested tables, shared .tmpl definitions in #SITE. Build Routine, Prompt, Tool and MCP editors before Chat Editor. Tool and MCP preceding Chat is explicitly owner-confirmed. Project owns shared Symbolic Memory; each chat owns its independent History Context. No cross-chat history inheritance, no project-memory mutation by history reset/summary, no KE dependency. Chat consumes existing resources. All five editors plus project memory must work before KE development begins. Plan thoroughly; implement minimally. Preserve prior sandbox and library constraints. Exact new symbols and bindings remain unresolved; do not invent them or change locked contracts.

Baseline c0088c463ee6ca5803b3b17ae9860ccb3f383d25: site.open/edit/save/publish and terminal Studio exist; normal browser integration is not yet complete. Owner previously reported 318/318 tests on an earlier increment only. No tests run for this documentation update. Next: inspect actual normal Expose and historical OTP implementation, wire minimal selected Studio actions into ordinary LAN WebEngine, then follow dependency order in the JSON. Owner runs local verification.


## Static WebEngine projection increment — owner verification pending

- [x] Opt-in normal WebEngine public-layout snapshot from #SITE .tmpl.
- [x] Derived exact routes, shared navigation and nested panel geometry.
- [x] Extend BUILD.site_local for real Expose GET, private binding
  omission, raw source rejection and POST rejection (not run).
- [ ] Owner verification: test build, test boot, then browser smoke.
- [ ] Generic selected panel projector bindings, separate protected
  OTP/TLS action ingress for interactive Studio. No editor routes or
  authority in static WebEngine.
- [ ] Routine / Prompt / Tool / MCP / project memory / Chat, then KE.


## Latest owner clarification — 2026-12-25

Read [ROUTINE_COMPOSITION.md](ROUTINE_COMPOSITION.md) for the authoritative current development decisions (supersedes conflicting earlier planning). Routine = ordered CS OneShot list; nested routines allowed; no user wait. Studio original .tmpl is System Library RO; WebEngine static projection permits JS interaction. Studio exports only .tmpl; AI proposal uses one linter, three total attempts, exact previous result + error, preview then separate user acceptance. Owner baseline 320/320 passed. Planning/audit only before further implementation.


## Latest owner decisions — Studio composition

Read [STUDIO_COMPOSITION.md](STUDIO_COMPOSITION.md) first for the updated MetaModule hierarchy, bootstrap, TOOL clarification and unified delivery. It supersedes conflicting earlier Studio/Coder naming and delivery order.


## Shared all-editor structure audit — 2026-12-25

Read [STUDIO_STRUCTURE_AUDIT.md](STUDIO_STRUCTURE_AUDIT.md) before the next implementation. Audited branch HEAD `85aac00b0a756e042be3f5ee6c2569ff10f136e4` without executing code or tests. The audit classifies implemented code, UNLOCKED design, contract gaps and duplicate mechanisms for every independent editor, project/chat memory, MetaModule composition, System Library bootstrap, #SITE/#WEB, and authentication. Critical blockers: existing install.json handles only routine/prompt/event/runner definitions, not a complete MetaModule assembly; current #SITE is static/unbound and its DWH #WEB authority needs reconciliation; #T/#ROLES naming conflicts with owner targets; nested routine and QC+lint retries lack proved registered command closure; Tool/MCP normal integration and project memory not selected; protected normal Expose not wired. No locked contract modification. Preserve latest STUDIO_COMPOSITION.md precedence. Owner's 320/320 result is historical and was not rerun.

## Implementation increment — protected templates and draft isolation

Latest code supersedes earlier single-slot and user-package seed examples.
Trusted original Studio index and independent Layout Editor view now reside
in system/library/views and the selected System Library manifest. Existing
`import.code system/library/views/studio #SITE` provisions an empty selected
tree only; no automatic replacement or migration. The /layout entry point opens Layout Editor; /studio remains a compatibility name. Draft save,
open, preview and path-only publication resolve the same exact path-scoped
`$studio:drafts:<relative .tmpl path segments>` STATE symbol. Existing
`$studio:draft` content is never guessed or automatically migrated.
Exact JSON publication remains separate. Updated owner test cases cover
path isolation and the guarded fixture. No runtime tests executed here.
This is a base increment, not a complete all-editor delivery. Outstanding:
independent editor install/binding closure, named routine nesting and
bounded QC retries, role/tool/MCP/Bot/Q normal selection, project/chat
memory and protected OTP/TLS actions. No KE or locked contract changes.


## Routine and Prompt local definition editor increment

Shared DefinitionSession and selected ViewEngine editor factory, with
independent System Library .tmpl views. Normal local /routine <name> and
/prompt <name> use get/set through CS; System definitions are RO. Routine
save validates a detached temporary STATE value via existing run.validate
before writing user #R; prompt uses #P text. Ctrl-S saves definitions
only, no install/start/event/inference. Listing is the ordinary ls command.
New BUILD.definition_editor covers invalid routine rejection, preservation,
RO originals and independent panel projection. No tests run here.
This local editor uses one selected definition per interactive view;
it does not yet implement routine binders, role bindings, browser actions
or MetaModule install metadata. Continue directly with these closures and
Tool/MCP before Chat. Do not equate this slice with the integrated suite.

## MetaModule view installation increment

See [METAMODULE_VIEW_INSTALL.md](METAMODULE_VIEW_INSTALL.md). Extended the existing install command and its STATE record with explicit v2 view snapshots and already-installed component selection. v1 plans retain their original semantics. Independent layout/routine/prompt packages now have install plans; /routine and /prompt select installed snapshots. BUILD.metamodule_views added, not executed. No new registry or runtime. No canonical locked contract changed. Studio remains incomplete: /layout uses installed snapshots when selected, with the old bootstrap and published override retained; provider binding and protected browser ingress are not yet selected; role/bot/tool/MCP/project/chat work remains.

## Composed local development workbench

The Studio package now explicitly selects Layout/Routine/Prompt Editor packages and its protected workbench.tmpl includes their independent installed view snapshots. The selected local /workbench path.tmpl routine_name prompt_name uses the existing ViewEngine and actual editor factories, with F6 focus and separate save/publication. No second GUI runtime. This is deliberately partial until Role/Bot/Tool/MCP/Project/Chat and protected LAN actions are selected; do not announce Studio acceptance yet. Existing /studio alias remains Layout Editor during migration. The old import directory example is superseded: use import.code system/library/views/studio/index.tmpl #SITE only on an empty site. workbench.tmpl is not a #SITE page source. BUILD.metamodule_views extended for actual compose/focus/save, no tests run here. Nested routine completion still lacks an admitted TER contract; do not add a separate runner.


## MetaModule backup — owner decision 2026-12-25

Aggregate one-way backup target: https://github.com/Th3Hypn0tist/AIGMos-metamodules (main; public). AIGMos remains SSOT. Preserve the original checkout-relative library/metamodules and selected System Library definition paths; never publish runtime state, credentials, conversation histories, machine configuration, private evidence or unapproved third-party content. No reverse sync, automatic restore or runtime GitHub dependency. A future independent Backup Editor MetaModule should reuse the selected operator-authorized backup operation for single/all MetaModule and System Library backups; do not create a second backup engine.

Initial verified snapshot: source 63dc4a983f5b58274b7fed45aa194b96aa378f47, backup commit a130d6fbd9206038c60b4ba6742735745305d0ad. All 32 copied blobs match the source, including all five present package directories (coder, layout_editor, routine_editor, prompt_editor, studio), selected .tmpl, Coder prompts/routines and CodeRunner role definitions. The manifest is backup metadata, not canonical admission or proof of a complete Studio. No runtime tests executed. Additional editor packages are backed up when they actually exist; missing implementations are not manufactured for backup.


## Tool, MCP and Symbolic Memory authoring increment

Three independent packages now select real shared definition editor views:
`tool_editor`, `mcp_editor`, `symbolic_memory`. Existing #T Tool V1
validator and read/compute/result handler selection are reused by tool.save;
no #TOOL alias or Python execution. MCP save stores the existing
endpoint/tools format in MCP/<provider>/<instance>.json and explicit
mcp.discover selects loopback-only JSON-RPC initialize, initialized and
tools/list; no invocation or auto connection. Symbolic Memory writes JSON
values to existing persistent STATE at $project:<project>:memory:<key>.
No alternate storage, KE or history coupling. Project membership/AC and
model tool dispatch integration remain unimplemented.

New provisioning selects #T:system (RO), #T (RW), #MCP (RW) using existing
LIB; existing four-mount configurations still boot and retain existing
install support. Existing installations must explicitly provision the new
directories/originals and add the three mounts; no config migration is
performed automatically. Studio install v2 includes all six local editors;
changed already-installed plans require explicit migration, not overwrite.
The original three-editor workbench is retained and extended workbench uses
one shared ViewEngine. Role/Bot/Chat, protected web ingress and live
bot-callable MCP tools are still pending. Owner tests only.


## MetaModule package ownership correction (2026-12-25)

Each package is the complete `library/metamodules/<module>/` directory, not the install.json or .tmpl alone. v2 install reads the package's `views/` sources; matching System Library views are retained for provisioning/bootstrap compatibility. Coder owns its existing `routines/`, `prompts/`, `roles/` and `views/` originals; existing v1 symbol-based selection remains unchanged, so provision matching System Library originals. Copy the full directory when restoring. No new runtime or admission semantics; owner tests pending.


## Web-first authoring increment

See `development/coderunner/WEB_FIRST_INCREMENT.md` for opt-in single-machine browser setup, six selected component document bindings, test plan and native `.cs`/`cp` migration limitations. No owner tests executed. Protected remote authoring/Chat and native routine migration remain open.

## Current priority — provider/model separation (2026-12-25)

Supersedes earlier conflicting alias/model assumptions. See JEEVES_NEXT_WORK_PACKAGE.md, new owner architecture decision.

- [ ] Verify current HEAD, Q contracts, profiles, worker, chat, Ollama adapter, owner configuration, CS registrations, WebEngine and package bindings. Map dependencies against pinned CW/CCF; distinguish actual implementation from historical notes.
- [ ] Specify provider alias independently of model selection. Define explicit per-chat model/profile and parameter binding, validation, migration of existing default alias without losing history or silently changing other chats. No parallel registry.
- [ ] Implement provider Alias Editor and independent Model Selector using existing Q ownership. List provider-native installed models/ModelFile tags; switch model for next turn without restart or changing other chats. Snapshot selection for in-flight requests; controlled errors for unavailable models. Preserve role, prompts, tools, memory and history.
- [ ] Separate provider-specific load options from generation options; preserve explicit settings and presence_penalty=0 for local profiles where supported. No invented provider capabilities.
- [ ] Reuse context telemetry from actual inference; correlate provider/model/request and requested capacity, mark stale on switch; unknown when unsupported. No tokenizer dependency or extra inference for counting. Real-time only where provider supplies valid metadata.
- [ ] Generalize Prompt Editor from current Jeeves scope into reusable MetaModule, system RO/user RW, explicit ordered prompt bindings, compact development prompt; no implicit grants.
- [ ] Complete reusable Routine (.cs, one CS per line), Role, Tool, MCP, Symbolic Memory, Bot/Chat and Layout editors. Tool/MCP binding before bot-callable execution. Reuse existing CS/TER/STATE and selected adapters; reconcile legacy symbols against contracts rather than invent aliases. Compose every completed capability into Jeeves #SITE and Studio.
- [ ] Review complete MetaModule directories, ownership, explicit shared references and installer selection; backup complete changed packages to AIGMos-metamodules with provenance. No private state/config/history in backup.
- [ ] Extend existing regression tests; owner runs locally: build validation, browser login/chat, model switch A/B and two chats sharing provider, history/prompt persistence, telemetry, invalid model, denied operations, restart. No autonomous execution.
- [ ] Report actual verification and blockers; commit only within explicit owner authorization, no force/main merge.

Reference policy: study Unsloth workflows and failure modes, never copy code or add compatibility dependencies. Web first, normal Expose/WebEngine reads selected #SITE; no separate app. Preserve working Jeeves.


## Shared chat workspace and model picker (2026-12-26)

Unsloth workflow reference only: use a searchable installed-model catalog and
keep the conversation central, navigation on the left and run controls on the
right; original AIGMos theme and components, no copied code. The shared
WebEngine chat projector is mounted from the existing #SITE; no extra app,
new dependencies or new State schema. Provider alias remains independent;
catalog exposes selected native installed names, parameter size, quantization,
family and file size only when reported. Existing name-only API retained.
Click an installed variant to select on the next turn; independent context and
output controls, server-side pin resolution, history retained. No automatic
download, sampling sliders, multi-chat list, hardware telemetry or fabricated
capabilities. Owner validation: open Jeeves, search/select models from two
configured providers, change token limits, verify history remains, next-turn
context resets then measures real usage; test denied catalog and selection
routes, layout on wide/narrow screens, existing editors and missing inventory.
Regression assertions added; not executed here. Backup full Jeeves package.


## Active OneShot — owner direction 2026-12-26

This section supersedes conflicting historical worklist directions. First correct the tests, then the system, then the MetaModule compositions. Existing completed increments are audit/reuse targets, not instructions to reimplement.

### 01 Contract-driven test architecture
- [ ] Inventory all tests/assertions; trace each to contract, structural owner, operation and requirement; check coverage in reverse.
- [ ] Generalize all personalized tests by type. Studio, Jeeves and Coder are fixtures for MetaModule or other appropriate type tests, never special requirements for generic mechanisms.
- [ ] Replace local_jeeves_expose with local_expose; test Expose lifecycle, registration, selection, ports, transport, delegation, visibility, rejection and cleanup only. Move Q, CS, MCP and editor assertions to their owners.
- [ ] Audit BUILD, BOOT, auth_expose, panel, REST, coderunner vertical/expose and remaining suites; split mixed assertions by actual contract, not filename alone.
- [ ] Remove incidental panel indices, names, private attributes and implementation coupling unless contract requires them. Preserve distinct coverage; remove redundancy, add missing coverage, verify isolation.
- [ ] Fix ShareSession test using take_password before attempt exhaustion; preserve original browser failure before discovery assertions. Preserve provenance validator; do not make manifest mismatch pass.
- [ ] Classify VALID, OWNERSHIP_DRIFT, CONTRACT_DRIFT, IMPLEMENTATION_DRIFT, IMPLEMENTATION_COUPLING, LEGACY_DRIFT, MANIFEST_DRIFT, REDUNDANT, MISSING_COVERAGE, SPECIFICATION_GAP, ERROR_MASKING.
- [ ] Update existing test registration; retain test all. No new framework/registry. Correct tests before implementation; valid failures remain visible. Owner executes locally.

### 02 CS semantic recovery
- [ ] Compare latest 1.8 reference (verify archive identity) against current CS; inventory missing, changed and redundant operations. Preserve current approved Q extensions.
- [ ] Audit operation x resource type; command delegates to owning mechanism, not generic stored data. Trace rm/delete and emit/event.emit before deciding equivalence; verify resource cleanup.
- [ ] Verify CRUD, list, import/export, mapping, expressions, bindings, TER lifecycle, HTTP/OSC, help/control, packaging/expose against existing contracts.
- [ ] Verify canonical cp, run <command>, run &routine, nested routines, #/$ stored commands/lists, ordered execution, error propagation, event.emit. No mechanical legacy restoration or parallel parser.

### 03 Runtime and manifest
- [ ] Correct expose.start binder provenance (actual bind vs declared bind_action); audit declared inputs/outputs against contract. Preserve validator.
- [ ] Correct verified implementation drifts after test correction. Generic Expose lifecycle, ports, transport, visibility, controlled failures and cleanup; no personalized runtime exceptions or weakened access boundaries.

### 04 Layout/WebEngine/Style
- [ ] Investigate screenshot geometry: chat squeezed to left, settings occupy center, unused right. Trace .tmpl interpretation, nested row/cell projection and Style; fix actual owner.
- [ ] Respect declared geometry, independent pane scroll, prevent content-driven width/overflow/overlap; narrow/wide and collapsible side panes with reclaimed space. Layout owns geometry, Style appearance; no Jeeves-specific CSS.

### 05 SITE navigation
- [ ] One root-to-current breadcrumb with ancestor links; immediate published children only in local SITE navigation, hidden on leaves. No redundant titles/global rail; independent SITE targets, reserved/unselected rejection. Keep project/chat navigation distinct. #SITE WebEngine, #WEB static.

### 06 Three-column workspace
- [ ] Left projects/chats, center Context Meter + SymbolViewer + CS Panel, right active model settings. Proposed initial widths 18/60/22, both side panes collapsible.
- [ ] Bind existing project/chat symbols, selection switches history. Verify actual symbol ownership before binding; no new project registry. .tmpl composition reusable by Studio.

### 07 SymbolViewer
- [ ] Generic bound-symbol projection, no ownership/history store or execution. Independent scrolling, Markdown, readable code blocks/copy, safe SVG projection within existing boundaries.

### 08 CS Panel
- [ ] Independent existing parser ingress, ordinary CS without default chat; with default chat plain input q <role> <prompt>. run <command> retains existing semantics, not a second parser. Routines via run &name; compact input geometry; shared CLI/TUI/WebEngine execution and history.

### 09 Q/QC
- [ ] q <role> <prompt>; qc.<alias> <output> <prompt1> ... <promptN>. All arguments after output are ordered prompt parts, #/$ resolution existing; no separate orchestration.
- [ ] Provider-qualified aliases, default Ollama, independent model/profile selection, history retained, local Q without AC permitted; active AC boundaries preserved.

### 10 Model settings and telemetry
- [ ] Separate from editors; active provider/model, installed profile picker, context/output independent, temperature/top_p/presence_penalty (default 0).
- [ ] Actual prompt_eval_count/eval_count correlated with request/model/provider, stale on switch, unknown when unsupported; actual token/s from inference metadata, no extra inference.

### 11 Routine Editor
- [ ] Independent MetaModule; all routines including editor actions, dot-separated names, full ordered .cs list, one CS command per line, create/edit, subroutines, & symbols, System Library RO. Editor actions via routines; no second registry.

### 12 Prompt Editor
- [ ] Independent #P-only editor, create/edit, save via routine, QC ordered prompt parts, System Library development prompt, simultaneous Routine Editor use.

### 13 Alias Editor
- [ ] Independent existing KV alias editor; alias to installed model profile, provider-qualified/default shorthand, rebinding preserves history; remove from chat settings, no duplicate registry.

### 14 Chat/Role
- [ ] Chat owns ChatRole and history; audit #CHAT migration before selecting schema. Independent Role Editor edits ChatRole including Jeeves; separate model aliases. Verify selection and SymbolViewer binding. Audit Chat/Bot Editor responsibilities; no duplicate resource editors.

### 15 Tool/MCP
- [ ] Independent editors, resource CRUD via existing CS/routines, remove from Run settings; explicit manual discovery, approval boundaries, no implicit runtime grants or autonomous tool execution. Audit Q/QC bindings.

### 16 Symbolic Memory
- [ ] Independent MetaModule, # hierarchical and $ KV. Project navigation and symbol viewing/editing through existing owners; no parallel memory. Historical $project memory direction is superseded by owner hierarchy clarification; inspect actual migration.

### 17 Studio
- [ ] Declaratively compose Layout, Routine, Prompt, Alias, Role, Tool, MCP, Symbolic Memory and necessary generic CS Panel/SymbolViewer. Independent editor use, actions via routines, Layout exports .tmpl only. No duplicate implementations.

### 18 Jeeves
- [ ] Compose three-column workspace, project/chat selection, SymbolViewer, CS Panel, Context Meter, model settings and independent editors; editable ChatRole, shared CLI/TUI/web history. Preserve user data; explicit publication/reinstall, never silently overwrite installed SITE snapshots.

### 19 Documentation/backup
- [ ] Update WORKLIST, HANDOVER and affected architecture docs; record test ownership, drifts, gaps and local verification/setup instructions.
- [ ] AIGMos-1.9 SSOT; one-way backup complete changed MetaModule directories to AIGMos-metamodules with source commit/blob provenance, no runtime dependency or private state.

### 20 Owner verification
- [ ] Owner runs test all locally after test correction and again after implementation as appropriate; classify remaining failures. Verify three-column workspace, project/chat selection, Routine/Prompt editors and Studio/Jeeves composition. No autonomous test execution.

### Constraints and deferred scope
Contract is SSOT for implementation and tests. Test by type and ownership; personalized instance is fixture. No undeclared requirements/dependencies, assertion weakening, error masking, special cases, unnecessary abstractions, parallel implementations, locked contract changes or silent user data overwrite. Existing mechanisms first, KISS. Report real gaps and assumptions. Deferred: AIGMos MCP server for external Unsloth delegation, scoped #UNSLOTH RW, new AC integration layer, OSC runtime trace. No new external dependencies. Exact #CHAT schema, project/chat binding, geometry root cause, full CS reference comparison and assertion-level audit remain open; do not invent solutions. The width split is a proposed default, not a locked contract.

### OneShot implementation checkpoint
See [ONESHOT_IMPLEMENTATION.md](ONESHOT_IMPLEMENTATION.md) for implemented scope,
test-only commit, exact legacy comparison evidence, outstanding contract gaps
and local SITE migration. Do not mark the entire OneShot complete until owner
verification and the explicitly remaining features are closed.


## Active OneShot — CS navigation and project-scoped memory tools (2026-12-26)

Latest owner direction; supersedes conflicting editor inventory and navigation proposals. Previous OneShot remains partially verified. Owner reported METAMODULE.chat_composition: Native routine save HTTP 500 REST_EXECUTION after c6303b730cbd2ce9ddab6cf5d1e11c78ea598dd4. Exact failing operation not confirmed. Source inspection confirms site_projection.py _routine_inventory recursively walks #R and #R:system, scans ls $SQLITE and uses require_success before saving. Current ls delegates almost entirely to state.list_entries; this is structural drift, not proof of the exact HTTP failure. Do not patch around it in the editor.

### 1. Semantic reference
- [ ] Reopen AIGMos 1.8 new(3).zip (original ls.py, cat.py, state_ops.py, symbol_rules.py, COMMANDS.md, SYMBOLS.md); compare exact behavior and result shapes to current branch. If archive unavailable, report blocker rather than reconstruct from assumptions.
- [ ] Preserve intentional 1.9 changes, existing parser, STATE/DWH/TER/Expose owners and authority boundaries. Command delegates by resource type, not generic stored data.

### 2. Restore ls
- [ ] Restore no-argument primitive inventory; typed roots $, #, &, !, @, |; preserve current > Expose inventory. Verify exact supported types against reference.
- [ ] Restore immediate children, prefix search (e.g. ls $foo*), colon hierarchy and dot-as-name semantics; distinguish missing from existing empty. Verify exact result shapes.
- [ ] Delegate trigger/event/layout and other resource navigation to their actual owners. No physical adapter address required by callers, no parallel registry.

### 3. Restore cat
- [ ] Register cat as universal typed inspection; preserve ordered routine contents, inspect active resources via their owners, verify all reference-supported types.
- [ ] Compare get/cat semantics and share implementation where equivalent without breaking existing consumers.
- [ ] Update BASIC registration, manifests, bindings and read effects. Single parser, no new AC integration.

### 4. Correct Routine Editor and other projections
- [ ] Replace editor-owned recursive inventory and ls $SQLITE with ls & and existing library mechanisms; cat for inspection. Preserve system library RO, admitted runner protection, TER validation, ordered .cs commands and all routine visibility.
- [ ] Trace exact Native routine save failure; retain safe REST response and useful internal diagnosis, no error masking or weakened assertions.
- [ ] Audit Prompt (#P), Alias (KV), Tool (#TOOL), MCP (#MCP), Role (ChatRole), Symbolic Memory and SymbolViewer; use shared ls/cat where semantically appropriate, preserve resource ownership and routine-based editor actions. No duplicate mechanisms.

### 5. Project-scoped #TOOL ls and cat
- [ ] Add two read-only System Library tool definitions using existing TOOL format and Q/TOOL binding mechanism. System CS ls/cat navigate authorized system resources; AI tools navigate ONLY the bound project's symbolic memory.
- [ ] Root is bound by trusted system/project context, never supplied or changed by AI. Use existing project binding; inspect actual mechanism before choosing address/schema. No general CS execution grant.
- [ ] Proposed relative argument examples (not locked syntax): root #project:coder; tool ls -> CS ls #project:coder; ls tasks -> ls #project:coder:tasks; cat tasks:current -> cat #project:coder:tasks:current.
- [ ] Validate relative references structurally; reject absolute symbols, command injection, traversal, wildcard escape, alias/mount redirection outside project. Enforce scope at execution boundary, not prompt. Same CS parser and command implementation. No writes, no new AC requirement; existing AC authority remains when active. Preserve optional role/bot tool bindings.
- [ ] Secure by limitations: restrict addressable capability before authorization. No new dependencies or separate memory API.

### 6. Contract-owned tests and local verification
- [ ] Audit tests first, by resource type/contract owner; personalized instances are fixtures. Cover typed ls/cat, hierarchy, prefix, empty/missing, routine read/save and RO, project tools and scope escape/injection/write rejection, manifest evidence, error integrity. Preserve valid assertions; do not make tests define architecture.
- [ ] Owner runs test all locally; no autonomous test execution or cloud runtime tests. Report actual remaining failures.

### 7. Delivery
- [ ] Update command documentation, WORKLIST, HANDOVER and implementation evidence; record gaps and decisions.
- [ ] Commit coherent implementation to coderunner; AIGMos-1.9 remains SSOT. Backup complete changed MetaModule packages to AIGMos-metamodules with source commit/blob provenance, no runtime dependency/private state.
- [ ] No new dependencies, parallel mechanisms, personalized exceptions, locked contract changes, silent installed SITE overwrite or new AC integration. Fill existing structure, KISS. Report blockers, commit and owner verification instructions.

Status: documentation only. No ls/cat implementation or project tools committed by this note. Exact legacy result shapes, project binding and tool placement, and first failing HTTP operation remain to verify.

### Navigation implementation checkpoint
- Implemented BASIC `cat` (typed Outcome, shared exact STATE read), no-argument `ls`, logical $/#/& roots, prefix wildcard, TER !/@/% inventories and inspection, existing > inventory; updated source manifest, bindings and owner fixtures.
- Fixed a concrete source-level failure path: #R:system library lists both JSON document stems and dotted routine leaves; the editor previously recursed into a stored dictionary and the library directory walker rejected the document as a collision. Existing inventory now stops at stored documents and native & discovery uses ls &, not ls $SQLITE. Library navigation of a document returns no colon children while preserving real file/directory collision detection. HTTP reproduction remains owner-run.
- Added trusted `project_read_tools(root)` descriptor factory for #T:system:ls/cat, strict relative path mapping, mandatory ToolDispatch structural gate and STATE route check; cat tool returns JSON text, CS cat remains typed. No AC dependency added to the structural gate. Exact project/chat mount, per-job project selection and role grants are not yet selected in normal local Q composition; tools are not automatically offered to chat. No parallel memory store.
- Remaining: layout |/¤ owner integration, ? enumeration, exact legacy missing-vs-empty state navigation and full reference shape reconciliation, remaining editor ownership and project binding. Do not claim full legacy parity. Reference is owner-provided new(3).zip (SHA256 9c4d1a0223549f501eca64e3cc35b01d9cb00cabee2710ee608504f5df5145f9); its README identifies 2.0 QA/release candidate, not independently confirmed as 1.8.
- Static Python syntax/JSON checks only; owner runs test all. No MetaModule package source changed in this increment.


## Active OneShot V2 — composition first (2026-12-26)

Supersedes conflicting earlier implementation approaches; functional goals remain. Owner reports native routine save passes after pull; remaining METAMODULE.chat_composition: Tool inventory. Canonical Tool namespace #T, not #TOOL.

1. **Invariants:** CS parser delegates to resource owner; symbols address resources; & routines compose CS; .tmpl composes elements and bindings; WebEngine/TUI project; Style presents; MetaModule packages; Studio composes. No editor-specific runtime, parser, storage, registry or redundant CRUD. Reuse existing primitives; fill genuine shared gaps once at proper owner.
2. **Tests:** Audit by contract owner/type, personalized instances as fixtures, actual composition tests at MetaModule level. Trace Tool inventory failure against contract/system library visibility; do not assume empty inventory or weaken valid assertions.
3. **CS inventory:** Registered commands, new(3).zip comparison, operation × resource-type matrix, redundancy/gaps, owner delegation, symbolic argument resolution. Preserve cp, event.emit and run semantics.
4. **Navigation:** Complete ls/cat roots, hierarchy, prefix/wildcard, missing versus empty, system/user visibility, RO resources; remove redundant editor inventory mechanisms. No physical storage knowledge in editor.
5. **UI primitives:** Audit existing .tmpl capabilities and bindings: symbol selection, hierarchy, text/multiline input, selection, count, ordered lists, key/value, preview, routine action, SymbolViewer, CS Panel, status. Verify dynamic lists, selected-resource binding, input values in routines and result projection. Capabilities, not mandated new element types.
6. **Tool Editor reference:** Name field opens #T hierarchy; select individual tool, cat reads definition. Argument count selector on right; dynamic argument rows, inputs left and CS argument bindings right. Preview CS command <1> <2> <3> (illustrative slots, not new parser syntax). Compose JSON under existing contract; exact argument representation must be verified. Save via & routine: `set #T:<selected tool> <tool definition as JSON>`. Existing owner validation, result display, system library RO. Editor neither invokes tool nor grants authority.
7. **Common editor model:** ls -> select -> cat -> bound inputs -> definition -> preview -> run &routine -> CS parser -> resource owner -> result. Replace redundant editor-specific implementations with .tmpl/.cs. Validation stays with owner. No new Editor Engine.
8. **Routine Editor:** Navigate & and #R, select and display full ordered CS list, add/remove/reorder lines, subroutines, validate/save through CS, system library RO, expose all editor action routines.
9. **Prompt Editor:** #P hierarchy, select/read/edit/create/save routine, system library RO and development prompt. No prompt orchestration in editor. qc.coder #project:output #P:system:command:module-def $tasks:make_command $task:command-def : first arg output, all subsequent args ordered prompt parts.
10. **Alias Editor:** Existing Q alias list/select, provider and installed model/ModelFile profile, binding/save routine, preserve history, context meter stale on switch. Ollama default, explicit provider without duplicate registry. Examples q.reasoning = profile-gpt-oss-20b:128k; q.decision = laya; q.fastgen = nemotron-bolt-3.5-E4B.
11. **MCP Editor:** #MCP navigation, server definition, existing discovery, display/select tools explicitly, save routine; discovery separate from save, preserve authority, no new client.
12. **Symbolic Memory Editor:** Hierarchy, select/read/edit within resource type, save routines, project selection/isolation, no parallel store. Integrate project-scoped #T ls/cat into normal local Q: trusted project root, relative addresses, reject escape, existing CS, model cannot choose system root.
13. **Role/Chat Editor:** Chat owns ChatRole; Role Editor edits ChatRole. Audit existing structure against #CHAT direction; select/edit role, prompt/tool/model alias bindings, save routines, chat composition; no overlapping ownership. Exact #CHAT schema follows existing contracts; report gaps.
14. **Layout Editor:** Select .tmpl, position elements, rows/cells, bindings, preview, existing linter, save .tmpl only; TUI/WebEngine compatibility, nested geometry, independent scroll, hide panes and redistribute space. Layout does not own element behavior.
15. **SymbolViewer:** Generic symbol binding, content display/update, existing presentation; chat history projection, Markdown, code copy, safe SVG. No history ownership or CS execution.
16. **CS Panel:** Same CLI parser, optional default chat; plain text with default becomes q <role> <prompt>; run <command> retains existing run semantics; routines, results, controlled errors. No second parser/send runtime.
17. **Chat Workspace:** Left projects/chats; center context meter, SymbolViewer, compact CS Panel; right active chat provider/model/context/output/sampling settings. Hide sidebars, independent history scroll. No Tool/Prompt/MCP editors in settings. Actual provider token counts and tokens/s, separate context/output limits, presence penalty default 0.
18. **WebEngine/SITE:** #SITE UI source, #WEB static; one generic breadcrumb, immediate children only, no duplicate hierarchy; existing projection and CS execution; remove redundant resource-specific CRUD paths while preserving Expose boundaries, local operation without mandatory AC and existing active-AC authorization.
19. **Studio:** Independent Layout, Routine, Prompt, Tool, MCP, Alias, Symbolic Memory, Role and Chat editor packages; .tmpl, .cs, required prompts, explicit bindings; Studio composes without copying implementations; independent use; Jeeves uses same mechanisms; system defaults in System Library.
20. **Delivery:** Update WORKLIST, HANDOVER, STUDIO_COMPOSITION, GUI_ARCHITECTURE, ROUTINE_COMPOSITION; document primitives, ownership, composition and real gaps. Backup complete changed MetaModule packages to AIGMos-metamodules with source commit/blob provenance; AIGMos-1.9 sole SSOT.

### Execution order
Tests/CS audit -> ls/cat -> existing elements/bindings audit -> Tool Editor reference (fill necessary generic gaps as encountered) -> Routine/Prompt -> Alias/MCP/Memory -> Role/Chat -> Layout -> SymbolViewer/CS Panel -> Workspace/Jeeves -> Studio -> docs/backup -> owner local test all.

### Constraints and acceptance
Existing architecture; composition first; no new dependencies, parallel mechanisms, editor-specific runtime/storage/parser, autonomous tests or locked specification changes. Report undefined contracts. Owner runs runtime verification locally. Preserve existing installed SITE publication boundaries. Open checks: Tool inventory root cause, actual .tmpl capabilities, exact Tool argument binding schema, #CHAT ownership compatibility. Key acceptance criterion: a subsequent editor requires no new Python/JavaScript implementation when its required primitives already exist.

Status: owner-directed worklist only; no implementation or runtime verification in this documentation commit.

### OneShot V2 implementation checkpoint — navigation
- Fixed LIB directory/document distinction: reads of directory nodes return missing, listing real directories works, actual collisions and writes over a directory remain rejected. This is the source-level cause of the reported Tool inventory HTTP failure; owner verification pending.
- STATE ls now includes bound nested mount children via the existing mount registry; DWH/AC still filter children. Routine inventory uses STATE prefix enumeration (`ls #R*`, `ls &*`) rather than editor-local recursion.
- Added resource-level regression assertions for nested mount visibility, directory listing, missing document, collisions, prefix inventory and empty directory. No runtime tests executed.
- Remaining Tool Editor composition gap: current .tmpl supports containers and opaque selected panels, not declarative value binding, dynamic rows or routine actions. Existing V1 handler arguments admit literal tokens and a final JSON argument, not arbitrary slot substitution. Do not invent these semantics or bypass the existing Tool owner validator. Remaining V2 items stay open.

### OneShot V2 implementation checkpoint — common write ingress
- BASIC `set`, `cp`/`state.copy`, and `add` now delegate selected definition writes to the trusted existing Tool/MCP owner validators. AIGMos explicitly binds those writers with the already selected editor facilities; other builds retain normal STATE writes. Compatibility `tool.save`/`mcp.save` use the same validators, no separate implementation. Tool/MCP definitions remain inert; selected read/compute/result handler and loopback endpoint checks remain intact.
- Existing TUI, local authoring and SITE definition editors now write through `set`, without special save commands. TUI routine source is one CS command per line, stored as the same ordered list; owner tests updated for that interface, invalid routine and invalid definition assertions preserved. Tests also cover rejection via generic set/cp.
- This is shared ingress plumbing, not the finished .tmpl/.cs editor composition. No new editor engine, selected-resource schema, dynamic row contract or automatic tool grant. `import.code` and trusted internal STATE mutation paths are not claimed to be routed through these BASIC writers. Remaining V2 items open; owner runs runtime tests.

### OneShot V2 implementation checkpoint — shared browser editor
- Replaced separate SITE Prompt/Routine editing loops and local authoring text/JSON loops with the existing shared `mountDefinitionEditor`. Resource-specific transport adapters only select the existing inventory/read/save/remove/discovery/bind operations. Same dirty-state guard, name selection, read-only state, status, loading and source control. Routine text remains one command per line, and existing system originals remain read-only.
- Added a reusable ordered one-key binding list presentation in that editor. Tool V1 selects existing `handler.ref` / `handler.arguments`, argument count (0–16), literal/JSON input binding rows and a non-executable CS preview. Full JSON remains available for input/output schemas, scope, effects and other descriptor fields. Existing owner validation is authoritative; final JSON input mapping, schema correspondence, effect and grant constraints remain unchanged. No new parser slots, no execution or authority granted. Existing reserved mappings are not offered for editing.
- Studio fixed-document authoring and SITE scoped editors share the same component. This is a shared renderer increment, not a finished declarative .tmpl/.cs form contract. Whole #T navigation, editor action routines, field-level input schema authoring and independent unbound MetaModule composition remain open; current SITE scopes are retained intentionally. No package source changes or backup needed. Python/JS syntax checks only; owner verifies the UI and runtime.


### Final OneShot — scoped definition navigation and routine deletion (2026-12-26)
- IMPLEMENTED: selected SITE Tool Editor enumerates concrete #T leaves through canonical CS prefix navigation, supports colon-separated nested names, and displays grouped branch/leaf selection in the shared definition editor. Existing flat names and read/save/delete paths remain compatible; REST route dots encode colon separators only for Tool V1. MCP remains restricted to its selected single-level owner namespace.
- IMPLEMENTED: Routine Editor deletes selected mutable native/library list definitions through existing CS delete; protected system definitions and admitted runner source records remain read-only. Installed-record read errors other than missing now fail closed.
- PARTIAL: Tool browsing is limited to the already trusted package-owned scope; system and sibling tool scopes are not exposed by this increment. Grouped selection is not a new general tree widget. Fully declarative .tmpl/.cs editor actions, system tool visibility, QC ordered prompt parts, project-to-chat root selection, Alias/Role/Chat composition, layout navigation and full Studio acceptance remain unresolved. No new contract, runtime, parser or dependency.
- OWNER_VERIFICATION_REQUIRED: regression assertions for nested tool save/list/read/delete and mutable routine deletion/protected routine rejection are added to the existing MetaModule composition fixture. Python AST and JavaScript syntax checked; no runtime tests executed. Owner runs `test metamodule` then `test all` locally and verifies grouped selection and deletion in the browser. No MetaModule package definition changed; backup unchanged.


### Final OneShot — ordered QC and resource-owner editor increment (2026-12-26)
- IMPLEMENTED (owner verification required): a selected ordinary AC-free local Q configuration admits `qc[.<alias>] <output> <prompt1> ... <promptN>` through the same registry, queue, worker and Ollama adapter. Exact operator-provided input/output addresses are captured per job, read at dequeue, composed in argument order (UTF-8 text or canonical JSON for non-text values, two newlines between parts), with no history, model-selected resource or tool grant. Plain output is stored as exact text via existing CS set; structured QC still validates its pinned role/definition and now accepts ordered prompt parts within TEXT. No new transport, scheduler, parser or dependency. The protected structured Q path still executes through normal AccessCore; plain local order mode is explicitly AC-free, not an AC bypass.
- IMPLEMENTED (owner verification required): existing offline Q owner command `python3 AIGMos.py --q-alias coder MODEL --q-provider-name ollama` creates/repins model queue aliases against exact installed inventory; default profile and chat history are preserved. Existing provider-alias panel now shows actual queue profiles and prepares owner commands separately from provider endpoints. Runtime chat model selection remains live; alias writes remain offline in the existing config owner and require restart. No live alias registry or implicit profile mutation.
- IMPLEMENTED (owner verification required): Prompt Editor uses canonical prefix inventory and nested colon names at the existing selected package scope; nested prompt binding follows the existing Chat owner and the shared lexical validator. The system development prompt remains protected. Tool Editor command choices come from the actual registered handlers whose existing Tool owner effects permit read/compute/result; no tool invocation or grant is added. Generic ordered argument mapping stays owner-validated.
- PARTIAL: tool and prompt hierarchy is package-scoped; complete #T/#P system and sibling selection is not exposed. Generic .tmpl dynamic bindings and reusable parameterized editor routines remain absent; do not fabricate new binding/parser semantics.
- BLOCKED: trusted project-to-chat root selection and the matching existing #project mount/grants are not specified by the current local chat declaration; do not automatically offer project tools globally. #CHAT/ChatRole writable ownership and alias-to-chat live binding contracts need owner clarification before replacing the current $Q/#ROLES arrangement. Layout | runtime navigation remains unbound to a selected View owner. Full Studio composition depends on actual supported standalone role/chat/alias and memory editors, not simply manifest entries. These are not marked completed.
- OWNER_VERIFICATION_REQUIRED: regression assertions for local ordered QC, protected structured prompt order, alias creation/model selection, nested prompts, effect-filtered handler choices. Python AST / source metadata and JavaScript syntax checked; no runtime tests executed. Owner runs test all locally. No MetaModule package source changes in this increment; backup unchanged.

### Owner-reported source validation correction
- Fixed forbidden direct SYMBOL_SYNTAX imports in Q chat/local and WEB_AUTHORING SITE projection: use the existing HC.CS parser interface, which already owns the allowed SYMBOL_SYNTAX edge. The same shared lexical validator is retained. No dependency-rule changes and no additional implementation. Runtime verification remains owner-run.

## Chat-instance capabilities — composition-first backlog (2026-12-26)

Owner requested the capabilities shown in Unsloth Chat as a functional reference, not a UI clone. Implement in the native AIGMos SITE/MetaModule architecture. All listed features are capabilities of the generic Chat instance/composition, not Jeeves-specific features. A chat instance can select and bind any subset of these capabilities through the same existing Chat Editor/composition mechanism, subject to owner admission and provider support. Jeeves is the first configured instance; Coder, editor chats and future chat instances may use the same features without depending on Jeeves. No duplicated panel/runtime or Jeeves-specific capability routing. Instance history, prompt/role/model bindings, enabled capabilities and applicable permissions remain independent. Underlying tool, resource and execution ownership stays with the existing owners. These are implementation targets, not claims of current support. Earlier OneShot acceptance and outstanding contract gates remain open.

### Ordered implementation worklist

- [ ] **C0 — audit and finish shared prerequisites.** Reconcile actual CS handlers, Q/QC provider capabilities, #T tool definitions, MCP owner, prompt/role/chat bindings, System Library resources, DWH/AC admission, View/.tmpl interactions and TER runner bindings with current contracts. Finish the earlier shared editors, alias/context meter, scoped inventories and project binding. Resolve the existing documented ownership/parameterization gaps before dependent work; do not silently invent contracts.
- [ ] **C1 — dynamic capability menu.** Compose the shared native Chat instance action menu from installed, explicitly bound and currently admitted capabilities. Separate operator actions from tool grants to QC; capability discovery is not authorization. Reuse shared .tmpl presentation/interaction and owner-selected actions. Show availability and allow authorized enable/disable where supported; no global discovery leak, automatic grants, hardcoded provider product menus or new registry. Verify equivalent actions remain callable from their existing CS/routine/MetaModule entry points where applicable.
- [ ] **C2 — saved prompts and prompt enhancement.** Reuse #P, Prompt Editor and the existing explicit chat prompt binding; select, reuse and manage admitted prompts. Enhance a draft through an explicit QC action using ordered prompt parts and an owned enhancement prompt; preview/accept instead of auto-sending or overwriting. Preserve protected system originals and chat state.
- [ ] **C3 — tools, MCP and connected apps.** Present eligible #T capabilities, tool selections and MCP connections using existing Tool/MCP owner and editors. Display actual status, scope and availability; connect/configure using existing adapter owners, never invent a connector store. Add web search and browser use as separately selected Tool/MCP capabilities when an admitted implementation exists. No automatic external access, credentials in chat history, global tool grants or new dependencies. Existing ToolDispatch/AC gates remain authoritative.
- [ ] **C4 — file attachment and Library selection.** Support Add photos & files and Add Library files through existing authorized import/storage and DWH symbol selection. Bind selected resources explicitly to the chat request; validate type, limits and exact resource access. Multimodal input only through confirmed Q/provider support; no pretending unsupported models can process an image. Keep file ownership, persistence and previews with existing owners. No arbitrary filesystem access, second upload store or new parser.
- [ ] **C5 — chat with files.** Use explicit admitted DWH references and existing QC composition; reuse selected document extraction/retrieval capabilities if present. Add optional retrieval/RAG only as an independently specified capability if required and approved. Preserve provenance, bounded context, resource isolation and honest unsupported-format feedback.
- [ ] **C6 — memory and skills.** Complete Symbolic Memory MetaModule integration with an explicit chat binding, scope and enable/disable control; no implicit recall/write authority. Skills are reusable MetaModule compositions of their owned prompts/routines/tools and bindings, selectable according to actual admission; no second skill runtime or implicit installation. Project memory remains separate from general chat history.
- [ ] **C7 — chat modes.** Character Chat (one persona or selected group) uses the existing role owner, Q aliases and explicit chat composition; verify group turn ordering against existing routine/runner contracts before implementation. Assistant Chat is a selectable assistant composition for any chat instance; Jeeves is an example, not a required dependency. Compare Chat shows two independently bound model/chat instances side by side, with isolated histories, model settings and context meters; an operator may explicitly submit the same input to both. Resolve existing chat/role ownership and live alias binding gates first. No shared hidden history, no new model scheduler.
- [ ] **C8 — composed research and image capabilities.** Deep research is an explicit research MetaModule/routine composition using admitted QC, search/retrieval tools and existing Runner mechanisms; define bounded work, human-visible status, actual sources and citations, failure/cancel semantics where available. Do not treat a OneShot routine as an implicit autonomous agent loop. Create image delegates to an explicitly selected and admitted image-capable model/tool/MCP, with output via the existing artifact owner; no bundled generator or new provider dependency assumed. Fail closed if capability absent.
- [ ] **C9 — chat export.** Export selected admitted history as JSONL, CSV, Markdown, HTML and PDF through existing resource/export mechanisms if supported. Preserve message order, roles and relevant explicit metadata; escape HTML/CSV correctly, exclude credentials and hidden internal data. Audit native PDF capability (do not introduce a dependency or mark PDF complete if absent). Owner selects destination; no implicit upload.
- [ ] **C10 — complete acceptance and source backup.** Integrate completed capabilities into the generic Chat Editor/instance composition and configure Jeeves as the first consumer. Verify at least one other independently configured chat instance can select the same capabilities without Jeeves installed or referenced. Verify instance-local selection and isolation, with and without AC under the existing selected local Q policy; preserve normal AC authorization, denied-resource behavior, protected System Library definitions, separate histories and context-meter staleness after alias/model changes. Add targeted regression assertions for existing mechanisms and new compositions; run no autonomous tests. Owner runs source validation, relevant local suites and test all, then UI smoke checks. Record actual completed/partial/blocked states and exact commit IDs. Back up every changed complete MetaModule package one-way to AIGMos-metamodules with source commit/blob identity; AIGMos-1.9 remains SSOT and backup is not a runtime dependency.

Implementation rules: composition first; reuse existing commands, symbol semantics, handlers, owner APIs, Tool/MCP adapters, Q queues, TER and SITE rendering; no new dependencies, parser, scheduler, storage, registry, permission mechanism or locked contract changes. Any genuinely absent primitive gets an explicit gap and owner decision, not a workaround. Keep chat capability selection instance-local and reusable across all chat compositions; underlying functions remain usable outside chat through their existing owners. Do not copy Unsloth's proprietary interface; implement equivalent capabilities in AIGMos's native design. Work in dependency order; don't wait for unrelated external capability providers to finish independently implementable items. No runtime tests by agent.

### Chat-instance increment — selected actions and export (2026-12-26)
- C1 PARTIAL: shared opt-in `<chat_actions id="actions" alias="default" export="true">` projector works with any selected Chat instance. The action list comes only from actual admitted/selected SITE projections for the same chat, linking to existing panels (settings, prompt, tool, MCP, alias, routine and context); no inferred capabilities or new tool grants. Omitting `export` disables the history export route. Local/LAN only under the existing selected SITE exposure policy; public projection has no actions panel.
- C9 PARTIAL: explicit history export reads only the selected chat's existing completed history through the existing read path; browser-local JSONL, CSV (spreadsheet formula protection), Markdown literal message blocks and escaped non-executable HTML. No new storage or dependency. PDF export is not implemented; HTML can be printed using a browser's own PDF facility, not an AIGMos PDF generator.
- Jeeves is the first opt-in package composition; no Jeeves-specific runtime code. Other instances can declare the same panel with their own selected alias. Existing installed SITE views require the normal explicit protected `install jeeves_chat site` migration; it must not overwrite local edits.
- Regression assertions cover selected route exposure, two unrelated chat aliases with independent capability sets, export opt-in, public projection denial, no history write/tool execution authority, and exact exported history snapshot. Python AST and embedded JS syntax checked; no runtime tests executed. Owner runs source validation and `test all`, then browser download checks for all four formats.
- Remaining C0 and C2–C8/C10 and full C1/C9 remain open. No new dependency or locked contract changes.

## Latest owner direction — next session priority (2026-12-26)
Supersedes conflicting earlier ordering and Jeeves-specific feature assumptions. Read SYSTEM_GUI_AGREEMENTS.md.
- [ ] P0: Audit current source, contracts, symbol grammar and CS operation × type matrix; reconcile existing worklist and actual implemented status. No speculative new symbols.
- [ ] P0: Installer diagnostics: preserve safe actual rejection reason; verify existing explicit SITE migration and local-edit protection. Owner observed INSTALL_DEFINITION on ordinary install; source shows changed snapshot rejection, instance-specific cause unconfirmed. Stop Expose before install jeeves_chat site; do not delete history.
- [ ] P1: Implement independent Chat Editor MetaModule in Studio, reuse existing resource editors and owner interfaces; resolve #CHAT, alias and binding ownership before writes. Explicit scoped bindings, no implicit grants. Preserve history and role; verify two independent chat instances.
- [ ] P2: Simplify Jeeves to selected chat projection plus SymbolViewer history and selected generic CS/navigation/context/runtime controls. Move structural editor routes to Studio after replacement works. No Jeeves-specific runtime.
- [ ] P3: Audit WebGUI/Style ownership and implement minimal polished default, isolated optional MetaModule overrides, shared menu/wrapping/overflow/pane collapse/typography/focus. Fix screenshot defects: duplicate navigation, overlapping actions, oversized Execute, settings clutter. Actions near composer; context meter real data only. No hardcoded branded renderer.
- [ ] P4: Continue generic chat capability backlog: prompt selection/enhance, tools/MCP/web/browser, files/photos/library, chat with files, memory/skills, character/assistant/compare, bounded research/image, exports. Existing chat_actions and JSONL/CSV/MD/HTML exports committed 30e6127, runtime acceptance pending. PDF primitive unverified; no dependency addition. All capabilities selectable for any chat.
- [ ] P5: Owner acceptance: test all and targeted owner cases, visual checks at reference widths, two-instance isolation, AC boundaries, migration and history preservation. Update handover and one-way complete package backup after code changes.


### 2026-12-26 continuation — local model tool path
- [x] Owner-approved System Library backup (346 exact source blobs, 72 changed; `536cdc36`).
- [x] Native Ollama non-stream tool-turn adapter and shared ToolTask correlation/budget/round checks; explicitly granted instance-owned fixed get tools through existing ToolDispatch, live descriptor and SQLite resource checks; source regressions added (not run).
- [ ] Operator tests: actual Ollama invocation and selected #T tool, denied foreign scope, changed descriptor, existing plain Q/QC, context meter and browser.
- [ ] Remaining implementation: general project ls/cat / MCP invocation; model-facing BOT write capability with full mutation closure, AC-active authority, nested/deferred safe execution; attachment transport, Studio replacement acceptance. No claim of full parity.


### Local BOT tool navigation and context telemetry
- Selected fixed literal `get`, `cat`, `ls` #T tools use the existing ToolDispatch, restricted CS and exact resolved #BOT payload/shared scope. No wildcard, model-chosen address, other BOT, history, writes or MCP grant.
- ToolTask accepts optional correlated provider usage; final native Ollama turn reports actual prompt and evaluation counts and optional positive duration to existing Context Meter. No extra inference; earlier provider responses are not summed as context occupancy. Legacy adapters remain valid without usage.
- Source regression cases updated; syntax checked, no runtime tests executed. General project-relative paths and MCP execution remain open.


### CS/MCP vertical audit — continuation (2026-12-26)
- [x] Source-confirmed: Jeeves routine submits ordinary q. Runtime q resolves chat selector and queues prompt; Worker._chat resolves the bound role/profile and uses ToolTask only when selected. The local host constructs that binding exclusively from role tool_grants; #T/#MCP inventory scope alone grants nothing.
- [x] Source-confirmed: service registers qt/qt.<alias> only for configured tool_tasks. Worker._tool already supports target plus literal or single symbolic prompt, shared ToolTask flow and result publication. Local SelectedQ boot does not supply tool_tasks; attach_local_q does not admit qt. Thus existing worker primitive is not reachable as an independent local routine tool stage. Do not prescribe qt syntax as currently executable.
- [x] Source-confirmed: MCP save accepts exact #MCP:<owner>:<instance>, endpoint http://127.0.0.1:<unprivileged-port>/mcp and explicit tools list. Discovery performs initialize/initialized/tools/list, not tools/call. Local #T admission accepts only fixed get/cat/ls against selected SQLite BOT resources. Adding MCP definitions or changing prompts cannot close this gap.
- [ ] Audit remaining runner pending-result/nested-routine semantics, ordered QC parser and local actor publication before selecting the minimal binding change. Confirm exact command registration and argument grammar.
- [ ] Close MCP invocation at existing MCP owner, with explicit selected endpoint/tool, schema validation, bounded transport, fail-closed errors and no model-selected endpoint. Integrate via existing ToolDispatch admission, not a second model loop. Determine exact descriptor/authority mapping before implementation.
- [ ] Restore tool-aware Q/QC composition according to owner correction below. Do not expose or restore qt.
- [ ] Derive executable CS sequence from registered handlers only, including setup of ports 9999/9997, tool grants, E4B task and parent result. Owner runs actual endpoint and Ollama acceptance; no autonomous runtime tests.
Status: source audit partial; no runtime changes in this increment. Existing handover remains authoritative. The qt proposal is rejected by owner; see superseding direction below.

### Superseding owner correction — Q/QC composition (2026-12-26)
- qt was rejected previously. Do not restore it or introduce another tool command family. ToolTask is an internal Q/QC mechanism.
- Presence of #T in Q/QC composition activates tool handling; #MCP follows the same mechanism. Other symbols resolve normally. Audit existing grammar and historical implementation before changing handlers; presence selects capability, not authorization. Preserve explicit scope and admission.
- Chat system prompt must be easily editable through the generic chat instance, using #BOT:<identity>:system as active owner; #P is a copy-source library only. No Jeeves-specific runtime or duplicate prompt store.
- Symbolic memory must be integrated into the same work package. Preserve existing #BOT:SM shared symbolic memory and BOT isolation; audit current memory owner, editor and Q/QC symbol resolution before selecting implementation. Do not invent memory syntax or implicit write grants.
- Retain separate E4B tool-loop model and reusable subroutine requirement from handover, implemented through Q/QC, not qt. Audit how to compose this using existing primitives.
- Next: trace historical Q/QC #T/#MCP handling, current ordered argument resolution, generic chat prompt binding and symbolic memory; reconcile with ToolDispatch and MCP invocation gap. No autonomous runtime tests.

### Owner clarification — active system prompt and unified tool inventory (2026-12-26)
Authoritative development direction; supersedes earlier live #P binding and static MCP catalog proposals.

- Active system prompt SSOT: `#BOT:<identity>:system` (e.g. `#BOT:jeeves:system`), in existing BOT SQLite ownership. Generic chat UI must make this directly editable. `#P` is a prompt library from which content can be copied, not a live binding or active prompt owner. Library edits must not silently change active BOT prompts.
- System prompt composition contains instructions and symbolic references. Q/QC resolves ordinary symbols normally; recognizes #T and #MCP before losing their semantic identity. Their presence activates the shared tool mechanism. No qt.
- `#T:math` is the illustrative native tool reference: resolve the actual definition into JSON with model-usable name, description, parameter schema and invocation semantics. Do not assume the illustrative leaf is already installed.
- #MCP references define MCP connections, not a static catalog of tool definitions. Probe each selected server using standard MCP initialization and tools/list; the server is the source of its actual tool inventory. No duplicated #T descriptors for MCP tools. Existing configured tool-name selection, if retained as an authorization restriction, must not be confused with discovery or a static catalog; reconcile its exact semantics with existing authority contracts.
- Aggregate all admitted native and discovered MCP tools into ONE model-facing tools list regardless of number of servers or references. Preserve internal routing identity for each entry, handle collisions without ambiguity, and adapt schemas to the provider's native tool calling interface. Do not merely paste JSON into prompt text and claim native calling works.
- Reuse one ToolTask loop and ToolDispatch; route native calls to existing CS handlers and MCP calls to standard tools/call at the selected endpoint. Discovery is not authorization. Keep bounded execution, scope, actor and failure semantics. No model-selected endpoints or new parallel execution mechanism.
- Symbolic memory remains in scope: #BOT:SM shared memory, ordinary symbol resolution, explicit admitted read/write and generic chat integration. Retain E4B reusable tool-loop subroutine requirement.
- Acceptance: editable active prompt independent of library edits; native math tool schema/call (if installed); actual tools/list on both local endpoints 9999/9997; merged inventory and unambiguous routing; authorized native and MCP round trips; ordinary symbol resolution unchanged; symbolic memory isolation; no fabricated availability on failed probe. Owner runs runtime tests.
Implementation pending. Exact stored prompt representation, discovery lifetime/session handling, collision naming and authority mapping must be derived from source and contracts, not invented here.

### Final owner clarification — shared Q/QC systemp and implementation worklist (2026-12-26)
Supersedes earlier copy-only #P wording and open prompt storage question.
- #BOT:<identity>:system is plain text in existing SQLite BOT storage; ordinary symbol editing, no envelope or separate binding store.
- #P:bot:systemp maps to library/bot/systemp/. User may create own prompts there. #P:system:bot:systemp:<name> is the system prompt library (jeeves leaf for Jeeves); verify physical system path against existing adapter. Both libraries may be referenced directly in active system text, or copied; system library is protected. Live references resolve at execution; copies are independent.
- Q and QC use the SAME systemp mechanism and shared inference/tool semantics. Q adds chat history to prompt and updates history; QC publishes output directly to selected symbol. No qt. Model separation is routine composition: E4B QC tool stage writes output symbol, conversation Q consumes it. No special inter-model transport.
- #T resolves native tool definition JSON; #MCP references connections and probes standard MCP tools/list dynamically; all admitted tools from all selected sources form one provider tools list. Other symbols resolve normally. Shared ToolTask/ToolDispatch; no duplicate MCP descriptors. Symbolic memory #BOT:SM integrated through normal symbol operations.

Implementation sequence (owner direction settled; source verification gates remain):
- [ ] 1. Audit actual #P adapter paths, SQLite BOT system leaf, Q/QC argument grammar, existing role and prompt ownership, symbol resolution (including nested references/cycles), routine pending completion and result publication. Record exact existing primitives and incompatibilities; no invented syntax.
- [ ] 2. Implement shared plain-text systemp resolution for Q/QC, direct system/user library references and ordinary symbols; generic SymbolEditor access to BOT system. Preserve history, protected system library and explicit migration of old bindings without data loss.
- [ ] 3. Implement common #T/#MCP activation during systemp resolution before semantic identity is lost; derive native provider schemas; reconcile legacy role grants with selected scope and AC authority. No implicit permission expansion.
- [ ] 4. Complete existing MCP adapter: probe selected endpoints, standard initialization/session/list/call, bounded errors and schema checks; merge all admitted tools with native tools in one list; deterministic unambiguous routing, no static duplicate catalog. Verify existing selection restrictions and transport support against source before changing them.
- [ ] 5. Reuse shared ToolTask/ToolDispatch for both Q and QC; preserve correlation, bounds, actor, output and audit. Handle unsupported streaming explicitly; no second loop or qt.
- [ ] 6. Integrate #BOT:SM symbolic memory and generic editor using existing symbol operations and ownership; preserve BOT isolation and explicit write authority.
- [ ] 7. Compose E4B QC tool subroutine and conversation Q via explicit output symbol, verify runner waits for completion and prevents stale result use. Derive executable CS list from actual registered syntax; configure Jeeves as first consumer, no Jeeves-specific runtime.
- [ ] 8. Add regression assertions and owner acceptance instructions: system/user prompt references and edits, ordinary symbols, native math if installed, actual MCP probes/calls on 9999/9997, merged inventory/collisions/failure, Q/QC parity, output symbol and history, memory isolation, AC on/off, two independent instances. No autonomous runtime tests. Update handover and complete changed package backups with exact source provenance.
Open implementation gates, not new architecture decisions: exact parser syntax, system-library physical mapping, MCP session/transport compatibility and naming, authority reconciliation, streaming and pending runner behavior. Fail closed and report any contract conflict before widening authority. No new dependencies or locked contract changes.

### Systemp owner correction and source audit — supersedes preceding systemp proposals
BOT system leaf is a protected selector only, not editable prompt text. Select any prompt under #P:system:bot:systemp or #P:bot:systemp; no fixed names. Single dereference, no recursive prompt composition. Missing selection, missing/deleted prompt and empty prompt all yield empty system prompt; absence is legal, not a permission bypass. Prompt Editor owns content; Chat Editor selects; Tool/MCP Editors are separate work packages. No generic SymbolEditor write bypass.
Source audit:
- AIGMos.py:498–532 local_chat_row restricts prompt_scope to #P:<identity>, creates volatile $<identity>:prompt and accepts system_prompts list. Incompatible with two shared libraries and persistent selector. 695–707 inspect rejects missing/empty system prompts and missing selected prompt; inventory silently drops invalid instances. Remove absence rejection for new selector. 740 and 867 initialization currently seeds legacy selection; migrate without replacing history.
- AIGMos.py:925–946 BotCommandScope._destination admits any own non-chat leaf, including system; set/delete therefore bypass selector protection today. Guard at owner boundary for human and BOT paths, including tree replacement and generic writers; do not rely on GUI.
- SQLiteAdapter 91–113 supports strings already; no schema change. replace_tree 140ff can replace/delete descendants; audit owner paths rather than embedding BOT policy in generic SQLite.
- worker.py:260–304 _ordered is actual plain local QC: hardcoded empty role.system, provider.chat, direct target publish; no tool loop. _chat 306ff builds role system, appends system_prompts and legacy selected prompt, then history. Shared resolver must be called by both; remove additive legacy prompt behavior for new BOT composition. Structured QCInputs (composition.py:22–52) is distinct schema/definition contract; preserve structured validation, do not conflate with plain QC.
- Existing local tool activation still role grants, not systemp references; separate subsequent tool work package.
Ordered remaining systemp work: (1) verify #P adapter physical mapping and editor/owner write paths; (2) protected selector and persistence/migration; (3) shared one-hop resolver with legal absence, distinguish authorization failure; (4) wire plain QC identity and Q, preserve structured QC contract and history; (5) editor selection from both libraries, no content editing there; (6) owner-run acceptance including missing/deleted prompt, generic write/delete/tree bypass, arbitrary library names, Q/QC parity. Exact QC identity syntax and legacy migration precedence remain source-audit gates, not approved new syntax. No runtime tests executed.

### Adapter decision and consolidated systemp worklist — 2026-12-26
Owner decision: reuse existing LIB adapter unchanged for this work package. General FILE adapter derivation from LIB is deferred; no adapter consolidation now.
Source evidence: system/library/adapters/file.py is a statically bound JSON document adapter requiring explicit document mapping, not a dynamic R/RW library. Its module.json and bindings.json exist. system/library/adapters/lib.py implements LibraryAdapter(directory, mode, value_type=None, suffix=".json"), colon directory traversal, dynamic listing/create/delete, R/RW enforced by _mutable, text value validation, missing entry (False,None), atomic replacement, no-follow directory/file access. Text is stored as a JSON string, not raw text. Existing implementation is sufficient for prompt libraries.
Required logical mapping: #P:system:bot:systemp -> system/library/bot/systemp (R, text); #P:bot:systemp -> library/bot/systemp (RW, text). Physical mount mapping still needs verification in boot/config; do not introduce duplicate mounts if existing #P roots already provide this.
Locked systemp behavior: #BOT:<identity>:system stores only a selected prompt symbol from either library, arbitrary valid prompt names, one dereference. Missing selection, missing/deleted prompt, or empty content yields empty systemprompt. Authorization failures are not absence. No free text editing of selector; selection-only owner operation, no generic write bypass. Prompt Editor owns content; Chat Editor selects; Tool Editor and MCP Editor are separate. Q and plain QC share systemp semantics; Q adds history, QC writes target. Preserve structured QC validation.
Consolidated ordered checklist (supersedes earlier conflicting proposals):
- [x] Audit FILE/LIB implementation and select LIB.
- [x] Audit SQLite text compatibility, existing Q prompt composition, plain QC empty system, BOT own-leaf write bypass.
- [ ] Verify actual #P mount configuration and paths, existing text library modes and provisioning; reuse LIB without changes.
- [ ] Trace all selector write/delete/tree replacement paths and existing owner selection API; protect system leaf at owner boundary.
- [ ] Audit Chat Editor and Prompt Editor existing operations; select from both libraries, no content editing in selector.
- [ ] Derive plain QC BOT identity binding from actual registered syntax; no invented command.
- [ ] Determine migration from volatile prompt selection and legacy system_prompts/role composition without history loss; record conflicts before implementation.
- [ ] Implement protected selector, one-hop shared resolver and Q/plain QC integration; legal absence, preserve authorization and structured QC contract.
- [ ] Integrate editor selection and prepare owner-run regression/acceptance cases (both libraries, arbitrary names, missing/deleted/empty prompt, bypass attempts, Q/QC parity, history preservation).
- [ ] Continue separate tool/MCP work package only after systemp boundary is established; no qt, no duplicate loop.
No runtime edits, tests or adapter changes in this audit. Actual mount configuration, QC identity syntax, migration precedence and complete owner write-path audit remain unverified.

### Owner-approved full vertical oneshot scope — 2026-12-26
Supersedes any earlier instruction to defer ToolTask, MCP loop or Tool Editor to a subsequent implementation round. Separate ownership boundaries are not separate delivery rounds. Deliver the entire generic chat/QC tool-capable vertical in one implementation work package, in dependency order:
- [ ] 1. Existing LIB R/RW text prompt libraries and protected SQLite #BOT:<identity>:system selector; one-hop resolution, missing/empty prompt legal.
- [ ] 2. Shared Q/plain QC systemprompt and inference composition; preserve history and structured QC contract.
- [ ] 3. Resolve #T native definitions and #MCP connection references in selected systemprompt; normal resolution for other symbols.
- [ ] 4. Complete existing MCP discovery and tools/call adapter, including actual selected endpoints 9999/9997 for owner acceptance.
- [ ] 5. One combined provider-native tool inventory with unambiguous routing and explicit authority.
- [ ] 6. Shared ToolTask/ToolDispatch and tool loop for Q/QC; no qt, no parallel dispatcher, no implicit grants.
- [ ] 7. Prompt Editor content management.
- [ ] 8. Tool Editor definition management.
- [ ] 9. MCP Editor connection management.
- [ ] 10. Shared symbolic memory #BOT:SM through existing symbol operations and admitted authority.
- [ ] 11. Chat Editor generic capability composition and prompt selection; editors remain independent MetaModules.
- [ ] 12. Reusable Nemotron Bolt E4B QC tool subroutine publishing to explicit result symbol.
- [ ] 13. Jeeves as first consumer via existing CS routines; derive exact executable CS sequence, no consumer-specific Python.
- [ ] 14. Regression assertions, owner-run local acceptance instructions, documentation/handover, commit and complete changed MetaModule package backup with exact source provenance.
Carry forward all earlier audit gates into this same oneshot: mount configuration, selector write paths, QC identity, migration, MCP session/transport/collision routing, authority reconciliation, streaming capability and nested routine completion/result freshness. Resolve against existing source and contracts; stop on genuine unresolved contract conflict rather than inventing syntax or widening authority. No new dependencies, locked contract changes or autonomous runtime tests. AIGMos-1.9 remains SSOT. This commit records scope only, not implementation or acceptance.

### OneShot implementation checkpoint — shared local BOT system prompt and tool inventory
Source implementation (owner runtime acceptance pending; no runtime tests executed):
- Added optional paired existing LIB mounts `#P:system:bot:systemp` (R, system/library/bot/systemp) and `#P:bot:systemp` (RW, library/bot/systemp). Upgrade via existing offline `--setup-editors`; an external installation with an older copied System Library needs an explicit owner restore of the changed System Library first. No FILE adapter or SQLite schema change.
- BOT selector is a plain validated reference or empty string at `#BOT:<identity>:system`. Generic owner writes validate the two roots and exact mount; BOT-origin writes, selector deletion and BOT tree import are blocked. Existing legacy prompt keys, declarations and histories remain untouched; new BOTs do not concatenate old role/system_prompts text. Existing legacy #CHAT remains compatible. Missing/deleted/empty selected text yields empty prompt. Old arbitrary prompt text is not silently migrated into the new library; select the desired new library prompt explicitly.
- Local Q and ordered QC share the local BOT composition and ToolTask. Existing ordered QC grammar unchanged: when the explicit output is an admitted BOT payload `#BOT:<identity>:result`, that identity selects its system prompt; the suffix alias selects the model. Arbitrary ordinary QC targets retain the original stateless behavior; structured QC is unchanged. This target-to-owner association is an implementation decision, not a new command grammar. Q adds history; QC writes only the selected target. QC cannot publish a BOT declaration, system selector or chat history.
- Selected system text recognizes exact #T / #MCP references. Native role grants remain required, and the existing read-only local BOT resource scope is retained. MCP admits exact owner-scoped connection references plus existing explicitly selected tool-name allowlist; probe all advertised tools but call only selected names. No fabricated static tool catalog or parallel loop. Existing schemas, correlation, max 32 admitted tools, three tool rounds and bounded completion apply. Tool-capable jobs select nonstreaming tool transport. Native math is illustrative; no installed math CS handler found. Generic arbitrary native compute and write handlers are not granted here.
- MCP owner now implements Streamable HTTP JSON and POST SSE response, initialization/notification, session ID/version, bounded paginated tools/list, tools/call, session close; two endpoint tools of the same name route by selected server + name, provider uses existing tN names. JSON Schema annotation normalization retains the existing supported schema subset; unsupported schema constructs fail closed. No auth-enabled, remote, stdio or other MCP transport is added. Real 9999/9997 acceptance is still required. Discovery and calls are synchronous bounded loopback IO at the existing owner; hard real-time total transport timeout, server-initiated requests and dynamic list-changed notifications are not implemented.
- Existing shared editor components: Chat Editor selects the system prompt separately from declaration; SITE composer selects from both roots, permits empty text and deleting an active user prompt; standalone Tool Editor accepts exact single/nested tool names; MCP Editor uses actual discovery; shared memory editor remains the existing #BOT:SM owner. Selected system text can interpolate admitted own payload / shared BOT memory as JSON. Normal exact Q/QC input references are still resolved by existing paths; general inline non-BOT symbols and model-facing BOT write admission remain open.
- System Library includes selectable Jeeves prompt and reusable example `#R:system:bot:toolstage`, using explicitly provisioned alias e4b and BOT toolstage. TER source confirms nested run awaits PendingOutcome and aborts on failure, so sequential parent routine cannot consume stale output after a failed QC. No new scheduler. Actual E4B model install, provider capability and MCP tool selections require the owner. No MetaModule package directory modified; no MetaModule backup increment required.
- Remaining gates: full protected AC-active BOT systemp/tool/memory authority, complete removal of legacy non-local protected qt compatibility path (not registered in local BOT composition), broad #T compute/tool mappings and full MCP JSON Schema/transport coverage. Existing legacy tests depend on qt; no new qt command used. General QC output-to-BOT selection outside the explicit BOT payload target remains unresolved. Full UI, owner-run regression and endpoint checks not performed. See Q_QC_TOOL_ACCEPTANCE.md.

### Owner-reported regression correction — 2026-12-27
- `QC_SERVICE.runtime_chat_admission`: the previous Q worker change required a four-member callback result, breaking the established three-member local chat admission. Accept the original (binding, profile, roles) and the BOT extension (binding, profile, roles, system_override); ordered QC gets a separate explicit optional owner hook to the **same** composition function, rather than calling an existing one-argument chat hook with two arguments. Preserve the existing regression and original role behavior; early worker failure in the manual flow had masked the root cause as BOOT_CLOSE.
- `METAMODULE.install`: all 14 tracked legacy Coder mirror files match their System Library counterparts byte-for-byte, and all are present in the selected System Library manifest. The reported failure cannot be traced to a differing file in the clean repository snapshot. Preserve rather than weaken the byte-exact invariant; the assertion now identifies both mismatching paths. Owner should compare the named pair in their checkout before any restore; local edits must not be overwritten automatically.
- Syntax and source/manifest comparison only; owner reruns the two reported cases and test all. No MetaModule package contents changed.

### Native test progress in the CS monitor — 2026-12-27
- Direct interactive `test all` or `test <group>` shows TEST RUNNING before fixture loading, then TEST | START | group followed by each native case's existing result row on completion, in the existing bounded CS buffer. The original CSo report (including totals, failure detail and slowest tests) is preserved; already rendered rows are not duplicated on final completion.
- Existing Test Runner and synchronous BOOT owner retained. Trusted optional presentation callback only; same-thread curses redraw, no new scheduler, thread, command, dependency or STATE write. Other invocations including noninteractive CS/REST keep their final report; input cannot be processed during the synchronous test case itself.
- Added owner-run CS native live-report and PANEL live-buffer assertions for start order, per-case observation, final report, failure and deduplication. Python AST / git whitespace checks only; no autonomous runtime tests. No MetaModule package contents changed.

### Legacy elimination and BOT vertical — owner decision 2026-12-27
Supersedes earlier legacy compatibility decisions. Owner reported TOTAL 335 | OK 335 | ERROR 0 | 31458.560 ms. Live acceptance nevertheless reports NO_RUNTIME_TOOLS, ls #BOT* returns [], get #BOT:jeeves_chat:system returns MOUNT_UNKNOWN, while #MCP and #T definitions exist. After --setup-editors, #P:system:bot:systemp:jeeves exists; empty user prompt library is legal. /clear also reported nonfunctional; root cause not yet audited.
#### Verified source findings
- AIGMos.py setup_local_editors (1640ff) provisions library_bindings and system_prompt_bindings but not #BOT. setup_local_chat (1717) provisions #BOT SQLite bot.sqlite. This explains why editor upgrade alone does not create BOT storage; actual owner config has not been inspected.
- Boot (1319ff) selects #BOT or #CHAT according to configured mounts. local_chat_store (603–900) has three paths: BOT, legacy CHAT with $Q history, and unmounted package seeds. This masks missing required storage. Do not retain runtime compatibility.
- Existing restore() migrates legacy #CHAT declarations and installed seeds, normalizes $Q roots/history references, validates histories, detects collisions, stages writes and rolls back ordinary exceptions, records migration markers. It runs in runtime restoration; extract/reuse appropriate validation in explicit offline migration, not a boot fallback. Do not simply add #BOT before preserving existing data. Crash recovery and actual storage paths still require audit.
- inventory() silently skips malformed definitions/roles. Keep isolation between instances but surface controlled diagnostics.
- Keep $Q alias selection and other legitimate volatile symbols; remove legacy $Q history only. Preserve structured QC contract and authority boundaries.
#### Worklist (audit then one coherent implementation)
- [ ] 01 Inventory all #CHAT dependencies, adapters, commands, projections, tests and package declarations.
- [x] 02 Identify missing BOT provision path (source verified; owner config not inspected).
- [ ] 03 Correct owner provisioning of SQLite #BOT.
- [ ] 04 Explicit one-time offline migration of definitions, histories and necessary bindings; validate collisions, interruption/retry and preservation.
- [ ] 05 Remove #CHAT and unmounted seed runtime fallbacks, bot/legacy switches and legacy history resolution.
- [ ] 06 Fail closed at boot for missing required chat mounts; no fallback or implicit migration.
- [ ] 07 Audit BOT ownership, selector writes, admission and visible invalid-instance diagnostics.
- [ ] 08 Unify Q/QC systemprompt composition; preserve distinct output targets and structured QC.
- [ ] 09 Verify R/RW prompt libraries and legal empty selection.
- [ ] 10 Audit/remove qt legacy execution and dependent tests.
- [ ] 11 Verify native #T resolution.
- [ ] 12 Verify #MCP discovery, selection and tools/call.
- [ ] 13 Single ToolTask/ToolDispatch/loop and provider inventory; no implicit grants.
- [ ] 14 Audit chat commands end to end.
- [ ] 15 Restore generic instance-level /clear; clear only selected history, preserve alias, prompt, tools and memory.
- [ ] 16 Chat Editor canonical bindings.
- [ ] 17 Prompt Editor existing LIB.
- [ ] 18 Tool Editor native definitions.
- [ ] 19 MCP Editor connections and allowlists.
- [ ] 20 #BOT:SM explicit authority.
- [ ] 21 E4B reusable QC stage with explicit result.
- [ ] 22 Verify nested runner completion/failure and fresh result.
- [ ] 23 Jeeves generic composition.
- [ ] 24 Coder generic composition.
- [ ] 25 Replace tests requiring obsolete runtime architecture.
- [ ] 26 Regression coverage for upgrade, mounts, migration, Q/QC, tools and chat commands.
- [ ] 27 Validate against locked CCF 2.4.2 / NodeTypes 1.15.1 / Dependency Rules 3.11.0 supplied in project; no contract changes.
- [ ] 28 Update contracts/docs/worklist/handover.
- [ ] 29 Commit coherent implementation to coderunner.
- [ ] 30 Backup complete changed MetaModule packages with source provenance.
- [ ] 31 Owner-run test all and live MCP/Ollama acceptance.
No new dependencies, autonomous runtime tests, widened authority or consumer-specific runtime. Migration is a one-time state transition, not compatibility. No runtime source changes in this audit checkpoint. Next inspect boot composition, SQLite/config storage and all legacy consumers before implementation.

#### BOOT / STATE / WebEngine audit checkpoint — 2026-12-27
Verified against AIGMos.py on coderunner:
- Lines 190–280: _local_config accepts #CHAT and #BOT in structured-state calculation and mount allowlist. _local_dependencies checks both SQLite paths for protected-directory overlap and duplicate paths/inodes. Remove #CHAT from runtime validation after explicit migration; preserve path isolation and use equivalent checks for offline source and destination.
- Lines 1310–1345: Q-owned mounts require selected Q, but selected Q does not require BOT storage. BOOT chooses BOT, CHAT or unmounted seed mode, consults installed-module records and migration markers, and may write legacy migration markers. Remove runtime migration and storage fallback; require canonical BOT storage for selected chat capability (do not impose chat storage on unrelated stateless Q without auditing that use case). Preserve explicit installation admission and deletion semantics.
- Lines 1346–1373: save_chat dispatches legacy declarations, BOT declarations, protected system selectors and BOT payloads. When both mounts exist writers["#CHAT"] points to save_chat although the function rejects non-BOT prefixes. Remove contradictory registration and legacy branch; retain protected selector validation, exact owner admission and separate payload semantics. Audit all write/delete/tree paths before changing authority.
- Lines 1500–1542: authoring projection selects chat_target="#BOT" or "#CHAT"; Boot mount allowlist contains both. Remove projection fallback and runtime legacy mount admission together. Verify editor behavior when no chat capability is selected.
- Preserve BotCommandScope as the existing private local BOT capability boundary; no implicit expansion of model permissions.
Acceptance: canonical upgraded config boots with preserved data; legacy-only chat config is rejected with actionable controlled diagnostics; no BOOT migration writes; no #CHAT writer or projection fallback; unrelated non-chat configurations remain valid; invalid BOT instances are diagnosed without admitting work.
Status: configuration and BOOT storage selection audited, WebEngine target selection audited, migration only partially audited. Remaining: SQLite adapter and interruption-safe offline migration, INSTALL/package declarations, Q/QC/qt consumers, /clear vertical, regressions and locked contract validation. No runtime edits or tests executed. Not implementation-ready.

#### SQLite / QCService audit checkpoint — 2026-12-27
- system/library/adapters/sqlite.py: existing persistent kv(symbol,value) schema, strict JSON validation, parameterized operations and colon-boundary navigation suffice for BOT. set/delete each commit independently; replace_tree is one transaction but deletes the selected subtree (or entire mount for empty prefix). Existing restore() compensating rollback is not process-crash atomic. No new adapter/schema/dependency needed.
- Proposed offline migration order (not yet implementation-approved): validate source/destination, prepare complete merged BOT data, atomically publish SQLite data, verify, then publish config. Preserve original source data outside runtime. Audit actual mount-relative keys, existing destination rows, interruption between DB/config publication, retry and collision semantics before choosing replace_tree or another existing mechanism. Never blindly replace a populated BOT mount.
- system/cm/q/service.py: tool_tasks drives explicit qt/qt.default/qt.<alias> registration; removal must include configuration, admission, queue and worker dependencies. local_chat_roles/_role_chat retains explicit migration fallback; _runtime_select accepts $Q:<identity> alias for BOT roots; self.chats is a separate static binding registry from dynamic chat_inventory. Audit protected/static consumers before removing or converging these paths; preserve structured QC and AC checks. Retain shared AliasQueue, PendingOutcome, authorization and result publication.
- QCService has no clear-history command; q.send decodes chat/prompt and queues literal text. This does not establish the /clear root cause: inspect WebEngine and chat routines, including pending-job/shared-history behavior, before choosing implementation.
- INSTALL lookup at system/library/commands/install/__init__.py returned 404; locate actual tracked module via repository tree. INSTALL not audited in this pass.
Acceptance: crash/retry-safe migration with no data loss or runtime legacy fallback; existing BOT rows preserved; no qt execution family after convergence; Q/QC authority and structured contracts preserved; /clear isolated to selected history with explicit pending-job semantics.
Status: SQLite adapter and QCService inspected; migration design incomplete, Worker/Queue/Composition, INSTALL, WebEngine chat commands, tests and locked contracts still open. No runtime edits or autonomous tests. Not implementation-ready.

#### INSTALL / Worker / Queue / Composition dependency checkpoint — 2026-12-27
Targeted source dependency scan, not full functional audit:
- system/library/commands/install.py:257,358: existing bind(..., prepare_chat=None) and prepare_chat(module) hook. Reuse existing installation composition; remove legacy behavior behind hook. Inspect application/rollback ordering before edits.
- system/cm/q/worker.py:63,84,131,456ff: tool_tasks constructor/state, explicit job.family == "qt" dispatch and _tool() path. Remove separate qt execution family only after converging its admitted capabilities into Q/QC; retain shared ToolTask/ToolDispatch and protected authority.
- system/cm/q/queue.py:16: _FAMILIES = ("q", "qc", "qt"). Remove qt family in concert with registration, parser, worker and tests; preserve queue and pending outcome semantics.
- system/cm/q/composition.py:65,87,94,146–147: tool_tasks participates in selected-service validation, provider selection, setup and preflight. Remove obsolete qt configuration coherently, not just command registration.
Dependency chain: Composition -> QCService -> command registry -> Queue -> Worker -> shared ToolTask/ToolDispatch. The last layer is retained.
Acceptance: no qt-specific execution family/configuration/registration; Q/QC share tool execution without widening authority; INSTALL uses existing hook and canonical BOT admission with rollback. Remaining full functional checks include installer transaction ordering, worker/queue/composition admission and failure paths, WebEngine chat commands, regression inventory and locked contracts. No runtime edits/tests. Not implementation-ready.

#### INSTALL publication / Q execution functional checkpoint — 2026-12-27
- INSTALL (system/library/commands/install.py:257–396): validates plan, views, routines, prompts and TER candidate before writes; prepare_chat(module) stages a callable. Publication order SITE -> routines -> chat_apply() -> install record -> TER.reload. Identical reinstall can apply chat alone. chat_apply returns undo callback. Exception recovery calls undo_chat, restores record, deletes created targets and restores updated targets; rollback failure can interrupt remaining recovery. No cross-STATE/process-crash atomicity claimed by source. Retain existing hook; canonical BOT provisioning behind it, not ongoing legacy migration.
- Worker (system/cm/q/worker.py:256–487): ordered QC and Q already share ToolTask.flow, provider pin checks, deadline, authorization and publication primitives. No new tool loop required. Ordered QC uses _ordered_start and direct target publication; Q uses _chat_start, history snapshot and append. Q retains 3/4-element admission tuples, static _chats branch and old role/system_prompts/prompt_selection composition. Converge canonical BOT admission and systemprompt logic, preserve structured QC and verify protected static consumers before removing them. Remove separate _tool/qt path only with equivalent authorized capability.
- Queue (system/cm/q/queue.py:1–168): preserve alias capacity, one active slot, Q priority, private job identity, cancellation confirmation, bounded terminal metadata and payload cleanup. _FAMILIES includes qt; command_identity validates against it. Header explicitly cites historical locked AIGMos_docs runtime/queue/00_Q_QC_QT_Queue_Profiles.json and 01_Q_QC_QT_Runtime_Queue.json. Inspect exact contracts and establish permitted evolution before removing qt; do not silently modify locked contracts.
- Composition (system/cm/q/composition.py:1–169): SelectedQ is trusted QCService wrapper, not separate runtime. Preserve QCInputs pinned role/definition and schema, provider capability preflight, explicit tool grants, BOOT owner validation. Remove tool_tasks selection/preflight coherently with service/queue/worker only after contract review.
- Clear-history concurrency: Worker compares encoded history snapshot before publish, raises Q_CHAT_CHANGED on mismatch. This does not invalidate queued jobs or an active job whose original history was already empty. Audit WebEngine/routine command routing and shared history ownership; define pending-job semantics explicitly before implementation. Do not treat snapshot comparison as complete clear-history protection.
Open: WebEngine /clear routing, regression inventory, exact locked contracts, static consumer scope, clear cancellation semantics, full admission/error coverage. No runtime edits or autonomous tests. Not implementation-ready.

#### WebEngine / regression / locked contract audit — 2026-12-27
- webengine.py:373–509: chat actions export history; selected instance route; Send uses request('send', input.value), human Run separate. Jeeves chat.cs and Coder jeeves.chat.cs still address $Q roots.
- site_projection.py:181–242,561–end: _select validates route, selected alias, visibility and operation. write(send) -> _submit_cs(chat_only=True) -> q.send JSON literal in runtime_chats branch; requires PendingOutcome and records job. No /clear interception here. Legacy branch constructs q role_name command and writes input symbol for multiline/symbol-looking text. Human Run explicitly separate trusted local/LAN action. Do not implement arbitrary slash-to-CS dispatch. Generic clear must have explicit admitted operation and distinct synchronous success handling; preserve selected instance, authorization, history owner and pending-job semantics. Remove legacy branch only after equivalent canonical admission.
- rest.py:114–170,234–end: authenticated mapping uses restricted get / admitted set / event.emit, validates method/path/body/JSON, maps authority denial to 403, missing route to 404. Preserve REST gateway; no direct STATE write from GUI. REST tests cover ingress and authority, not evidence of clear coverage.
- chat.py:34–62 accepts BOT and $Q roots/history, legacy prompt parameters; retain history validation, ordering and bounds. test_chat.py, test_q_composition.py and test_qc_service.py contain legacy history fixtures. test_q_queue.py exercises qt scheduling/cancellation; test_qt.py tests round trip/no tools/failures; test_shared_tool.py imports TOOL, reply, bind from test_qt.py:11. Extract shared fixtures before deleting QT tests. Preserve structured QC, role/provider pins (test_q_profiles.py), queue lifecycle and selected-history isolation (test_build.py:2735ff,2781–2803). Full suite dependency scan still open.
- Locked source contracts located under AIGMos_docs/canonical/json/runtime/ (previous 404 was incorrect path). queue/00_Q_QC_QT_Queue_Profiles.json identity AIGMos_2.0_Q_QC_QT_Queue_Profiles v1.1 and queue/01_Q_QC_QT_Runtime_Queue.json identity AIGMOS_RUNTIME_CONTRACT:q_qc_qt_alias_queue v2 both explicitly locked and explicitly enumerate qt. Removing qt is a contract-surface change requiring owner-approved applicability/supersession decision; do not silently edit locks. Preserve resolved-alias queues, one active slot, nonpreemptive Q priority, FIFO otherwise, deferred expansion, terminal release, inert model/tool output, core authorization and bounded default three-round loop. Runtime contract also requires job/error history and system prompt resolution maximum 16 passes (single-hop selector is narrower; verify other resolution paths).
- state/00_Backend_Persistence.json identity AIGMOS_STATE_BACKEND_CONTRACT v1 locked: SQLite default, all persistent writes through core gateway, atomic per command, multi-root transaction, precommit normalization, postcommit events only after success, rollback, backup before destructive migration, migration version record, fail closed on corruption. Offline migration must respect core ownership; direct external SQLite write is not approved by this contract. INSTALL compensation is not proof of multi-root atomicity. BOT persistence compatible in principle, not full conformance proof.
- Remaining: full test dependency inventory, CanonicalWireframe/CCF rule comparison, exact applicable contract revision and owner decision on QT supersession, clear admission/concurrency policy. No runtime edits/tests. Not implementation-ready.


#### Consolidated legacy-removal worklist and source checkpoints — 2026-12-27
Owner requests implementation after audit closure. The active implementation order is [LEGACY_REMOVAL_ONESHOT.md](LEGACY_REMOVAL_ONESHOT.md), A1–A3 then B1–B8. It supersedes earlier scattered legacy-removal worklist ordering, not historical contracts. 
- [REGRESSION_DEPENDENCY_AUDIT.md](REGRESSION_DEPENDENCY_AUDIT.md), commit 05ee532959dff313144d9d3671060b334c011489: file-level native regression dependency map and preservation requirements.
- [LEGACY_REMOVAL_ONESHOT.md](LEGACY_REMOVAL_ONESHOT.md), commits 4df3b32734c3bcd31db4935659a47148033cf2cf and 2b10b96bb3e32da08a39f3c634ca1b130ad0384f: additional live/test consumers, development/coderunner/expose.py legacy history dependency, exact pinned CW bundle/spec source comparison, model shard path closure and relevant Entity/Link sample findings.
- [CLEAR_HISTORY_AUDIT.md](CLEAR_HISTORY_AUDIT.md), commit ba70e91173de0973c4cba182e2c7559071fe42d7: explicit selected history owner, existing job-cancellation fence, shared-history and queued rebind semantics, fail-closed write ordering and acceptance.
- Remaining before runtime: complete source review of test_build middle, component/historical fixtures as applicable; canonical shard semantic scope and difference applicability; identify exact active registry for a new versioned Q/QC replacement of historical QT contracts; integrate clear design into canonical admission. No historical locked contract modifications, no new dependencies/fallbacks.
- Audit remains open. No runtime edits and no tests executed. Report as partial until gates actually close.


## Tool routine correction — 2026-12-28
See [TOOL_ROUTINE_COMPOSITION.md](TOOL_ROUTINE_COMPOSITION.md). Explicit SQLite BOT tools/mcp selections replace prompt scanning; native and MCP QC stages use the existing bounded ToolTask and TER. Owner setup and local acceptance pending. Automatic q.send parent-routine binding remains open; no tests executed or locked contracts modified.


## INSTALL_DEFINITION — 2026-12-28
INSTALL now reports the failed admission/publication phase and safe installer-owned rejection reason rather than collapsing all ValueError/OSError cases into one message. Explicit `install <module> site` admits a combined owned SITE change and initially absent routines/events/runners, subject to the same existing validation, migration and ownership checks. Existing routine replacements, local SITE edits and unrelated manifest changes remain rejected. The source gap is confirmed; the exact cause of the owner's local rejection is not yet established. Regression source extended; no autonomous tests executed. Local acceptance: pull/restart, use ordinary install for a fresh package or explicit site upgrade for an already installed changed SITE; report the new phase/reason if rejected.


### Jeeves installed routine migration — 2026-12-28
Owner reported INSTALL_DEFINITION at selected routine `&jeeves_chat:chat`. Repository history verifies the stock package changed from `q $Q:jeeves_chat $jeeves_chat:input` (0baf8d6929c1a95b9e2cef5f31570272feec33c5) to `q #BOT:jeeves_chat $jeeves_chat:input` (1fc92cdf3e1219b834a50d20497658b47ce12f1d). The actual local content has not been inspected. The install guard is correct: it must not overwrite an existing routine blindly. Human CS: `get &jeeves_chat:chat`; only if it is the old unmodified stock routine (or the owner explicitly wants to replace it), `set &jeeves_chat:chat ["q #BOT:jeeves_chat $jeeves_chat:input"]`; then `install jeeves_chat site` and restart to refresh admitted TER definitions. If customized, preserve custom steps and explicitly reconcile the final Q instruction with current BOT/input binding. No compatibility handler, new migration command or automatic overwrite. Installer diagnostic and regression source updated; no tests executed.


## Jeeves pending turn and actual thinking stream — 2026-12-28
The existing Ollama adapter lacked the `stream_chat` operation required by the existing Q Live mailbox. Plain Q now uses bounded native /api/chat NDJSON over the same local HTTP transport and the same request/result validation as non-streaming Q. Thinking fragments are forwarded separately from response text; no inference on behalf of the UI, synthetic thinking, persisted thinking or second history. The existing model profile flags (stream, think, view_thinking) remain user-owned; enable them in Model settings for a thinking-capable model. Tool-bound Q and QC stages still use the existing non-streaming ToolTask path; no claim that thinking is available for those stages. The existing SITE live projection includes canonical completed history plus the currently admitted literal on the pending outcome, so the browser renders the prompt immediately on successful send, refreshes the same projection, and removes it when the authoritative completed history arrives. Thinking auto-opens at the first fragment and closes at response/completion; manual detail toggle remains available while the captured transient content is displayed. Existing RO/owner boundaries preserved. No MetaModule package edits, no autonomous tests. Regression source extended; local acceptance pending.


## Chat-owned stream presentation and compact BOT context — 2026-12-28
Owner clarification supersedes preceding transient-only debug decision. Actual Q thinking and QC routine thinking/output are captured by the same Q Live mailbox and existing bounded ToolTask/Ollama NDJSON transport, including native and MCP tool stages; ordered chat QC selects streaming regardless of the display mode. Exact single-call/tool schema and authority checks remain. No synthetic thinking or second tool loop. QC output is published only to the selected CS target; debug from completed parent stages and final Q thinking is additionally metadata of the existing completed `#BOT:<identity>:chat` turn, alongside the actual epoch-second timestamp. Q answer exists once in canonical history. No intermediate history write. Failed/cancelled turns retain only their existing current-receipt debug projection where available. Prior turns without a timestamp remain valid and are not given fabricated timestamps. Existing 1 MiB history bound and 32-stage debug bound remain; excess complete debug stages are explicitly counted as omitted, without deleting prior data or truncating text silently. 
- Model-facing BOT history is now one compact text projection: `timestamp >Q< prompt >A< response`, then current `>Q< prompt`; system/role prompt remains separate. Only historical timestamp, prompt and answer participate. No debug, JSON field names, done flags or tool trace are fed back as history. QC still reads only explicit CS inputs.
- Per-chat `stream_view` in the existing BOT declaration: response live/after; thinking and QC live/after/hidden; independent automatic close switches for thinking and QC. Settings are persisted via ordinary validated BOT publication; changing presentation does not alter tool admission. Model transport and think remain model settings. Q transports use selected model stream flag; QC in parent chat routines always selects native streaming. The live endpoint serves admitted prompt and stream projections independently of the canonical history endpoint; completed debug is rendered from the canonical JSON and not duplicated by terminal live receipts.
- No MetaModule package change, no new dependencies, no new CS commands, no locked contract changes, no autonomous tests executed. Regression source extended; local acceptance pending. Pull/restart; existing Model settings popup is the chat_settings panel and now includes Chat streams. Verify QC stages, direct Q thinking, storage metadata and actual inference payload separately.


## MCP runtime visibility and explicit composition — 2026-12-28
Source-confirmed: Jeeves' packaged `routines/chat.cs` contains only Q; installed `chat.json` does not select MCP or a parent routine. Mere MCP save/discover is not binding, and direct BOT binding is not separate QC composition. Local owner state and actual endpoints are not available in the development connection, so the model's NO_RUNTIME_TOOLS text cannot diagnose the failure. FS-MCP main source implements loopback /mcp, initialize/notifications, tools/list and tools/call; its R profile includes list_files/read_file/search_files. Do not select endpoint or tool authority from that fact alone; confirm actual local inventory.
- Existing Chat Settings projector now lists the canonical routine inventory and selects the parent through the existing validated BOT writer. The same parent admission checks final Q target at publication and execution. Routine Editor remains the authoring path; no generated/parallel routines or silent grant.
- The existing Q Live mailbox records actual native model request tool wire/ref pairs, including empty request inventories, plus actual dispatch start/ok/error. Both streaming and nonstreaming local Q use this trace (not generated reasoning). It is projected and persisted in the existing chat debug metadata; no arguments or tool output duplicated into diagnostic fields or model history. Existing ToolTask/ToolDispatch remains the only loop. MCP initialize/list/call failures identify the selected symbol, no retries or fallback.
- Owner acceptance: get #BOT:jeeves_chat, get #BOT:mcpstage, get &jeeves_chat:chat, ls #MCP:*; discover each explicitly selected connection; select the actual MCP tools in the stage BOT, configure e4b alias, select parent routine with QC stage and final Q. For final Q to consume result, explicitly copy it to its own payload and include that exact symbol in the chosen system prompt; no implicit grant or automatic result injection. Existing user routines/bindings are not overwritten. Source regressions extended; no autonomous tests or real endpoint calls in development. No MetaModule package change.

## Q live/debug regression correction — 2026-12-28
Local acceptance reported `METAMODULE.chat_composition` (Local Q turn not completed) and `STREAM.overlay` (unexpected live shape). The worker now keeps the encoded history comparison snapshot distinct from the stream mailbox snapshot, retaining the existing concurrent-history publication fence. Tool traces are collected only for selected BOT chats and their ordered QC stages; the QC job carries the existing parent stream group, not a second trace mechanism. Ordinary Q live overlays retain exactly response/thinking, while BOT chat debug retains actual request inventories and dispatch evidence. No data migration, package changes, dependency additions or test execution. Existing acceptance cases remain unchanged; local rerun pending.

## Explicit MCP stage composition in the shared MCP editor — 2026-12-28
Operator runtime evidence was `Round 1 - request tools: none`, not an Ollama/MCP transport failure. The default chat routine is Q-only and MCP discovery is not a grant. The existing MCP popup now provides an explicit stage setup: select saved connections (each with explicitly selected tools) and a configured QC model alias; e4b is suggested when present. It authors ordinary per-chat BOT and scoped MCP definitions, `&<chat>:mcp_stage` (one QC), `&<chat>:mcp_chat` (run stage, cp result to the owning chat, final Q), and a selected composed prompt containing the prior prompt by exact reference and the explicit result symbol. The common system-prompt resolver resolves standalone exact prompt-reference lines before existing ordinary BOT payload substitution. Existing MCP endpoint definitions are retained; selected definitions are copied into the independent stage scope and any direct parent MCP bindings are explicitly removed on activation. No automatic endpoint probing/grant, no new CS syntax, no additional inference/dispatch path. After activation the same editor directly operates on the stage scope through the existing instance-selection route. Setup refuses a custom parent or conflicting destination rather than overwriting local data. A failed publication can leave inert authored symbols; the active parent is selected last and the prompt selector is restored if the final write fails. The acceptance fixture exercises editor setup, two MCP calls, result copy and final Q; not executed here. Existing packages and locked contracts unchanged. Pull/restart; in MCP popup select saved connections and alias, Enable MCP stage. No MetaModule reinstall. Local acceptance pending; actual endpoints/model not accessed.

## Expose management MetaModule — canonical REST list (2026-12-28)

- [x] Package `library/metamodules/expose`: `#SITE:expose` template, read-only `?REST:expose:status` expression, installed events/runners for start/stop, ordinary CS routines. No extra HTTP action dispatcher or lifecycle owner.
- [x] Generic `rest_list` SITE projection: `read`, `key`, `columns` (field:label pairs), `action.<label>` (admitted REST event path). WebEngine renders the declarative projection and WebGUI supplies controls. REST admission is determined by the selected installed package, not the template. Actual status is read through EXP; actions submit only the selected JSON identity and return admission, not completion. Refresh reads current status. Existing REST input slots retain their defined write/event semantics, not an independent request queue.
- [x] Reuse native Expose start/stop with a single explicit symbolic identity operand resolved by the restricted CS getter; literal local operator operations unchanged. Symbolic sharing mode is rejected; no password returned via REST. Existing HC.EXPOSE exact membership and lifecycle checks remain authoritative.
- [ ] Owner runs `METAMODULE.expose_projection` and `test all` locally. No autonomous testing. Setup instructions in package README; explicit selection of `site: "#SITE:expose"` and `rest_modules: ["expose"]` for a loopback # mode REST instance; install and start runners before starting manager. No user-data migration.
- [ ] Complete remaining management UI (owner configuration, port inventory, boot order, controlled sharing), migrate existing editor/chat/diagnostic callbacks to installed routine/EXP bindings, and remove superseded routes and writers. Existing local console remains a presentation of the same CS operations; existing interactive SITE paths are not migrated by this slice. Routine flowchart editor and remaining Jeeves/MCP acceptance still open. No new dependencies, CS command names or locked-contract edits.

## INSTALL all — definition-only catalog composition (2026-12-28)

- [x] Existing `install` command now accepts the explicit reserved selector `all`. It reads only local `library/metamodules/<module>/install.json` package plans, rejects linked catalog entries, invalid identities, missing components, cycles and depth/size violations, and sorts component dependencies before their consumers.
- [x] Each package uses the same ordinary INSTALL admission/publication path, with its selected plan. No automatic migration or overwrite, no CS routine execution, no Expose start. Stop at first rejection; packages successfully installed before a later package-level failure remain installed (no cross-package transaction). All selected SITE packages require the SITE mount. Chat prerequisites and existing per-package validation remain authoritative.
- [x] Extend the existing METAMODULE.views acceptance fixture for invalid graph, no writes on graph rejection, component order, idempotence and routine preparation without execution. Source only; no autonomous testing.
- [ ] Native `&` LIB migration is NOT implemented by this commit. Current `#R` JSON mounts and basic-store `&` arrays are still active; do not claim ROUTINE-LIB-001–004 complete. Next implement native .cs in existing LIB, one exact reversible address grammar, explicit preserve-data migration of existing mounts/arrays and all package/runner/BOT/editor references, then remove old storage routes together. No duplicate adapter or transparent fallback.
- [ ] Owner accepts with `install all` only after local SITE/Q/EXP prerequisites are selected. Run tests locally; then explicitly start REST and WebEngine in that order. Remaining REST projection conversion and CW/KE composition are still open.

## Native CS LIB format — implemented source-side (2026-12-28)

- [x] Existing LibraryAdapter now selects `.cs` alongside its JSON/role formats. Colon directories and literal dotted terminal filenames are reversible; `.cs` extension is not exposed. The native body is a UTF-8 ordered string array, one nonempty command line per item, optional final newline and CRLF accepted; multiline elements, NUL and malformed/oversize sources rejected. Existing safe open, symlink/hardlink checks, atomic writes, RO/RW and list/delete mechanisms retained. No JSON fallback or alternate adapter.
- [x] Replaced INSTALL's independent native routine/expression source reader with this LIB format, selected by the trusted local build. Nested native sources are accepted by the plan grammar. Existing CS/TER validation remains mandatory; no autonomous execution.
- [x] Existing onboarding and MetaModule acceptance fixtures extend coverage for native bytes, inventory, no fallback, RO, replacement/deletion, and nested native source through install all. Tests not run.
- [ ] Remaining cutover: ordinary & storage mounts and installed reference namespace are still unchanged, not yet native persistence. Existing basic arrays, JSON #R sources, generated chat routines, installed runner/BOT bindings and editor writes must migrate together with explicit preservation of local edits. Colons remain directories; dotted terminal filename permits `MM.<module>.<routine>.cs` without interpreting dots as JSON members. Exact mount/address and offline migration remain to be implemented; no parallel active native mount has been introduced.

## Owner clarification — clean development-instance cutover (2026-12-28)

**PRESERVE_USER_DATA = FALSE for this development cutover.** The owner explicitly waived preservation of old runtime user data. This supersedes earlier preservation/migration requirements in worklists and handovers. Do not develop or retain legacy readers, migration utilities, dual stores, aliases or fallback paths merely to preserve old installations. Remove replaced code/data formats and update tracked package definitions, system routines, manifests, BOT/TER references and fixtures together. Acceptance uses a fresh development instance with the new definitions, `install all`, and explicit REST then WebEngine startup. Any old local runtime data may be discarded by the operator; no automatic deletion of volumes, databases, configuration or unrelated files on boot. Repository source, locked contracts, access/validation boundaries and one-way source backup obligations remain protected. NO_AUTONOMOUS_TESTING remains in force.

## Native & storage route — CP cutover (2026-12-28)

- [x] Selected CP definition libraries now mount bare `&` directly on existing LIB RW `library/routines` (.cs). The exact & root owns native keys without an extra colon; longest explicit mount wins. Root/prefix inventory projects native references; declared-but-unbound & fails, never falls back to basic SQLite. Other HC compositions without this declaration retain their existing contract.
- [x] Existing CS operations and TER run-once read/write the native route through STATE; INSTALL writes selected routine targets there using unchanged authority/validation. Existing RO/RW and bounded atomic LIB file access retained. Local acceptance fixture verifies physical bytes, root/prefix enumeration, run and delete; not executed.
- [ ] Remaining: convert tracked System/MetaModule routine definitions to native .cs and canonical &MM.<module>. identities, update all runner/BOT/editor bindings, remove remaining #R JSON sources/authoring mechanism and redundant package copies. Existing & target names remain temporarily unchanged in tracked packages, not aliases. Do not retain runtime compatibility or migration paths. Use a fresh provisioned development instance; old configuration missing the new & binding is not compatible. No automated runtime deletion or tests.

## Native routine namespace cutover (2026-12-29)
- [x] CP & RW and &system RO both use native LIB .cs; removed #R JSON mounts and corresponding editor/BOT selection branches. Converted retained system routine arrays to .cs, removed duplicate Coder JSON routine sources, switched selected Coder routines to package-native files and updated the system library manifest.
- [x] INSTALL requires exact &MM.<module>.<routine> targets; reusable &system sources are referenced by a normal run line, never copied. Updated Coder, Jeeves and Expose plans, routine editor target, source fixtures. Fresh installation only; no migration or runtime tests.
- [ ] Remaining: entity-scoped Studio inventory and automatically generated names, admitted runner source editing/reload, remaining direct REST callbacks. Existing independent system routine examples still require command-head review before admission.

## Editable installed routines and chat entity scope (2026-12-29)
- [x] Ordinary selected CP BASIC set/add/cp/state.copy & publication validates registered CS heads through TER. Installed changes use the existing TER atomic reload with detached admitted snapshots; failure restores the previous native file. Reinstall retains already-installed edited bodies instead of replacing them. Empty unreferenced arrays remain authorable. Selected BOT parent admission reuses the final-Q check; deletion protects explicit installed/BOT/subroutine references and native RO mount authority.
- [x] Removed temporary routine-validation STATE drafts from web/TUI editors and the installed-read-only UI branch. Generic Symbol Editor uses the same CS publication. Chat Routine Editor lists the selected &MM.<identity>. scope and explicitly bound external parent (read only); new names use the entity prefix, other entity writes rejected. Entity names outside native symbol alphabet cannot create a named routine through this panel. Chat settings routine selection uses the same filtered inventory.
- [x] Source regression fixtures cover editing, existing runner snapshot versus new admission, no overwrite on reinstall, invalid edit, referenced deletion and foreign entity refusal. Not executed.
- [ ] Studio-wide entity selector and semantic nested routine-node projection, remaining declarative REST cutover still open. No MetaModule source package changed in this slice.

## Q/QC-only source closure (2026-12-29)
- [x] Active source family selection, command registration, queue, worker dispatch and native test catalog contain no separate tool-inference command implementation, alias/remapping, configuration owner, fallback or runtime contract loader. Existing Q/QC share ToolTask/ToolDispatch. The active queue header cites only the scoped Q/QC delta; its locked historical provenance remains in the contract's historical_sources.
- [x] Checked tracked Python, JS, JSON, CW, CS, role, template and other textual source paths at 5ff8034c5d1ce9dd235c69fd998b7491239676be. Only negative regression assertions and historical provenance mentioned the retired family in executable source. One historical audit document could not be fetched in full; no runtime source was unavailable. Negative registry fixtures now require CS_UNKNOWN and an untouched queue for all tested variants, and queue ingress fixtures reject default/named variants explicitly.
- [ ] Owner runs existing Q/QC and shared-tool acceptance tests locally. No autonomous test execution, locked source changes, fallback or new dependencies. Prior dated audit/checkpoint statements about the former family being active or pending removal are superseded; remaining Q/QC tool acceptance and REST/Studio tasks are separate.


## 2026-12-29 — Structural composition / historical CS audit

- Historical reference supplied by owner: `new(4).zip` (not a runtime dependency or SSOT). Archive listing verified `new/system/cs/commands/` Python sources for add, cp, get, set, cycle, eval, loop, map_files, map_structure, math, import/export, emit, on and other commands; adapters include registry, mem, sqlite, psql, osc. Archive listing is not semantic verification. Do not restore legacy commands mechanically.
- Current branch command-directory inventory is incomplete as a runtime inventory: trace registration, parser, dispatcher, mechanism owner and effects across all modules. Compare historical semantics against current equivalents; classify STRUCTURE, COMPOSITION, MECHANISM GAP, REDUNDANT. Prioritize eval/loop/cycle/map_structure/map_files and data transformations. No new dependency or parallel mechanism.
- Current Studio workbench template already composes layout/routine/prompt views via includes. Routine and tool templates share editor element with mode-specific behavior; chat editor uses same element, alias editor uses provider_alias. Candidate: common symbol/array projection plus declared operation bindings rather than application mode dispatch.
- `system/library/expose/site_projection.py`: `_select`, `read`, `write`, collection and mutation helpers contain application-specific routing. Candidate migration: common read projection and trusted REST operation map -> EXP/TER -> existing mechanism. Preserve authorization, validation, routine trace, and effect restrictions; no deletion until equivalence verified. Compare `definition_projection.py` with STATE and SITE projection responsibilities.
- Open gate: inspect historical command bodies and current registration/effects; build complete action-to-mechanism matrix and regression dependency inventory. No implementation readiness claim. No source changes or tests executed in this audit round.


## 2026-12-29 — Implementation execution worklist (supersedes earlier pending sequencing)

Owner direction: record remaining work and move to implementation; target manual acceptance before year end. This is a staged implementation authorization, not evidence that outstanding audits are complete. Resolve remaining source checks immediately before changing their respective owners; do not repeat completed audits. Evidence: SESSION_HANDOVER_2026-12-29.md, CS_CRITICAL_PRIMITIVES_AUDIT.md through f9cadf4f1c484ed1762e140bc2171dace9dc2ef3, existing composition contracts. SSOT AIGMos-1.9/coderunner.

- [ ] P0.1 MountRegistry/STATE: implement one reversible canonical resolver and inverse navigation for dotted instance namespaces, colon paths, bare &, nested mounts and literal LIB filenames/members. Preserve longest declared mount, unbound fail-closed, selected profiles, full identity and DWH/AC gates. Resolve physical aliases (especially SQLite same DB/key) before resource reservation or bulk mutation. Verify locked contracts and all affected call sites before edit; no global dot substitution.
- [ ] P0.2 STATE/adapters: common typed branch/leaf navigation, exact presence including null, deterministic ordering, shared map projection. MEM/SQLite already atomic replace_tree but reject empty rows and delete root; FILE/LIB atomic document only, PSQL per-operation transactions. Define exact root/empty/subtree semantics and selected capability admission; no generic fallback. Audit actual need for conditional create, rename and subtree deletion before adding capability. Cross-store move semantics unresolved; do not claim atomic cp/delete. DWH/AC must authorize complete affected set including hidden descendants under mutation boundary, not just visible list or root. Reject unavailable capability.
- [ ] P0.3 CS/EXP: typed operand binding, arithmetic/aggregation, explicit result publication and bounded invocation-local scratch if needed; retain restricted read/compute/result ceiling, no arbitrary side effects, second parser, raw substitution or heavy table pipeline. Preserve typed false/zero/null and explicit presence. Compare remaining historical export.*, import.table/file and table conversion source against selected current registrations; classify pure conversion vs mechanism gap, enforce selected bounded file authority, no implicit filesystem fallback. Keep map.structure/map.files as projections of common navigation. Reuse existing CS operations wherever equivalent.
- [ ] P0.4 TER: CP once/all selection per A19-067, MP once-only. Implement cycle one round then WAIT, loop repeats within existing fair scheduler, explicit lifecycle and immutable admitted snapshots. Verify selected FILE definition schema and binding/trigger/event registration before editing; no duplicate worker or queue. Historical # cycle row path broken; do not port. Resolve typed expansion and exact public command mapping. Shared resource reservation before input write/event, 409 conflict across bindings; protect shared input slot, carry reservation through event/runner/active/deferred work, release only terminal/discard or acknowledged cancellation. Preserve retained stop/reload queues, flush semantics, actor authorization. Resolve round scope and trusted resource declaration; no unapproved hierarchical overlap or dynamic command inference.
- [ ] P0.5 INSTALL/REST: one trusted operation map, operation names to one admitted CS line, normally routine reference; same map for registration and dispatch. GET restricted EXP, POST TER. Remove native/override compiler and application dispatch only after equivalent admitted paths. INSTALL definition-only, explicit REST then WebEngine startup. Complete all 14 package template action-to-owner inventory, identify missing mechanisms vs composition; ten view-only packages need routine-defined behavior under MCB-009. No redundant wrappers merely for native commands.
- [ ] P0.6 WebEngine/WebGUI: shared symbol/array read projection and admitted mutation operations; # tree, $ named list, & indexed array, RO viewer. LTP latest committed STATE, common refresh, dirty edit preservation and stale response fencing; no per-device sync store. Remove site_projection application-specific callbacks after equivalence, preserve trace and routine editing. Studio composes editor MetaModules, actual native routine closure and nested references; no duplicate routine representation.
- [ ] P0.7 Source closure: convert remaining tracked definitions, manifests, system routines, BOT/TER bindings and fixtures together; audit full selected command registration, transitive dependency inventory, locked CW/contracts and Links, QT applicability. Remove superseded paths, no legacy/migration/dual storage. Update README and handover. Back up complete changed MetaModule packages one-way to AIGMos-metamodules with exact source commit/blob provenance; backup not runtime dependency.
- [ ] P0.8 Owner acceptance: fresh development instance, provision selected SITE/Q/EXP/native LIB, install all, explicit REST then WebEngine. Owner runs test all and focused regression/GUI tests; verify canonical address roundtrip, nested mount/AC denial, hidden descendant protection, atomic failure, native routine edit/reload, BUSY conflict before write, distinct resource independence, stop/flush/reload/deferred outcomes, cycle/loop, typed compute, shared editor/LTP and Jeeves MCP composition. Report failures for source correction. No autonomous testing or automatic destructive boot.

Execution policy: implement in owner order, inspect unresolved source at each gate, commit coherent slices, record actual changes and remaining blockers. Preserve locked contracts, no new dependencies, no parallel mechanisms, no compatibility fallback. PRESERVE_USER_DATA = FALSE for development cutover only. No claim of completed export/table/binding/trigger or full dependency audit. No runtime source changes or tests in this documentation commit. IMPLEMENTATION_NEXT = P0.1; ONESHOT_READY = FALSE until remaining gates are closed; owner-directed staged implementation may begin.

### 2026-12-29 — Implementation P0.1a: shared entity mount routing

- Implemented in MountRegistry/STATE: declared #BOT and #MM accept one-/two-component dotted instance heads, preserving colon paths, bare & and unrelated literal dots. Physical dotted keys retain their leading dot; a colon key starting with a dot receives one extra dot. The inverse rejects shadowed/invalid physical keys. Ordinary keys remain unchanged. No global dot substitution or per-instance mount creation.
- STATE root navigation projects dotted instance heads at bare #, colon children under #BOT/#MM, and list_references uses the inverse. Shared namespace root replacement is denied pending P0.2 scope/atomicity semantics; instance subtree replacement remains selected-capability-only. This deliberately does not convert the existing BOT application bindings yet.
- CP local explicit configuration and chat setup now admit one #MM SQLite binding; its path participates in the existing duplicate path/inode and protected-path checks. Other adapter/composition alias cases remain open. No new external dependency or locked contract changes.
- Added owner-run HC.STATE.entity_namespaces cases (MEM/SQLite, reversible split, colon/dotted isolation, navigation, unbound mount, subtree isolation). No tests executed.
- P0.1 remains in progress: audit/convert BOT consumers and definitions (including direct AIGMos.py identity checks), DWH/AC child construction/authorization, actual LIB/native paths, non-local physical alias policy, full selected mount and regression closure. Existing colon-addressed consumers remain unchanged in this slice, not a second routing implementation. Before fresh cutover remove superseded BOT paths; no data migration or fallback introduced. P0.2–P0.8 remain open. ONESHOT_READY = FALSE.

### 2026-12-29 — Implementation P0.1b: local BOT address cutover and owner selection

- Local CP BOT declarations, inventory, history, Q/QC destinations, prompt selectors, selected tool scope, private BOT CS scope, DefinitionProjection and SiteProjection now use #BOT.<id>. Shared #BOT:SM stays separate. Local CP identity remains unqualified; Chat and the resolver accept IAM-qualified logical roots, but authenticated BOT process grant/selection is not implemented here.
- BASIC uses the existing SYMBOL_SYNTAX owner selection for dotted #BOT/#MM; no bypass of owner publication. DWH/AC and STATE share logical child construction. Existing mount resolver remains the single physical address owner. Protected BOT declarations, history and system prompt writes are not admitted by BOT-origin CS/QC; generic editor excludes BOT definitions.
- Removed local $Q:<identity> selector compatibility and stopped-runtime --migrate-chat-storage pipeline, #CHAT binding admission and local migration markers. Fresh development cutover only; never wipe user data on BOOT. The separate explicitly selected low-level Q Chat fixture using $Q remains pending contract/selected profile closure, not a local fallback. Older unselected Coder draft/routine references remain P0.7 closure work.
- Updated source package definitions/routines, system prompt and unlocked BOT decision examples, owner-run regressions including restart rather than migration. No tests run. Exact BOT T/MCP symbolic binding implementation, actual authenticated local/remote AC closure, physical alias policy outside local CP and native LIB path closure remain open. No new external dependency or locked contract changes.
- P0.1 partially implemented; P0.2–P0.8 remain. Backup complete changed Coder/Jeeves Chat directories one-way after this commit (with source provenance); backup status must be verified separately. ONESHOT_READY = FALSE. Do not instruct full release test until remaining ordered gates are closed.

### 2026-12-29 — Implementation P0.2a and backup status

- Fixed BASIC literal assignment's explicit present-null distinction: only present=False is missing. Existing STATE adapter, owner publication and CS grammar retained; added owner-run EXP/result fixture coverage for present-null and missing assignment preserving destination. No tests run.
- P0.1b source commit 36f5d320a45a84202377a82aa14e39be0944084d published and verified. Separate MetaModule backup inventory: Coder and Jeeves complete directories contain 34 tracked source blobs; destination inventory at 0dd24877b3cf0ac2c51ec0b91ff47d145ea3e877 has 29 equal and 5 changed. Backup write rejected by repository cross-destination approval review; no backup update performed, no workaround. Explicit destination authorization required. SSOT unaffected.
- Remaining next: close persistent adapter alias admission and typed branch/leaf navigation, exact root/empty/subtree and protected full affected-set semantics; do not broaden mutation capability prematurely. ONESHOT_READY = FALSE.

### 2026-12-29 — Implementation P0.1c/P0.2b: physical binding admission and navigation visibility

- AdapterRegistry accepts an explicitly selected side-effect-free factory binding-key callback; BOOT passes it via existing factory selection. MountRegistry checks all selected ownership keys before opening any factory. Native SQLite owner supplies canonical path plus existing device/inode keys, including root-bound factory selection. Both shipped CP compositions and SQLite BOOT/STATE fixtures select this callback. Local offline configuration reuses the same key derivation; duplicate paths, hardlinks and symlink aliases fail before opening, unrelated native stores remain independent. No new adapter service, external dependency, implicit path inference in MountRegistry or runtime fallback. Stable trusted deployment paths are assumed; concurrent external file replacement and physical aliases of FILE/LIB/PSQL remain open. No claims for external factory registrations with no selected key callback.
- Build closure repair: BASIC and MOUNT_REGISTRY source-header SYMBOL_SYNTAX edges reflected in explicit local build interface allowlist and BASIC manifest. SQLite metadata documents pre-open binding selection; no locked contract changes.
- STATE direct child navigation now excludes rows shadowed by declared unbound mounts, consistent with longest-match storage and wildcard routes. DWH/AC keep their own authorization filters. Typed branch/leaf, virtual prefix navigation, atomic empty/root/subtree semantics and protected full affected-set mutation remain open; no new bulk operation admitted.
- Added owner-run regressions HC.STATE.sqlite_mount_aliases (missing target same path, hard/symlink, distinct stores) and shadowed unbound navigation. No tests run.
- Backup retry: both repositories have same owner and public visibility, but explicit cross-repository transfer authorization remained insufficient in auto-review. No backup changes, no workaround. Obtain explicit Coder/Jeeves source-to-destination permission before another attempt. SSOT unaffected. ONESHOT_READY = FALSE.


### 2026-12-29 — Implementation P0.2c: typed structured navigation

- STATE exposes immediate structured child metadata through the existing navigation and logical address inventory, not value-type inspection. Exact leaf presence and branch presence are independent; present null, empty map/list and mixed leaf-plus-descendants are preserved. No new storage or persistent index. Local undeclared ancestors of selected mounts are navigable without granting storage; declared unbound mounts remain unavailable. Virtual ancestor admission under DWH/AC still requires an explicitly resolvable canonical resource and is not synthesized here.
- Existing BASIC ls accepts explicit `ls <#symbol> --typed` and returns rows with name, leaf and branch. Existing untyped ls and wildcard syntax remain unchanged. Typed navigation requires selected storage enumeration; no adapter fallback. BASIC interface metadata updated. DWH and AC each filter navigation at their own boundary and redact both type flags to null when exact storage read is not admitted (branch=false alone could imply exact presence). No new direct value-read command or write permission added; native LIB's existing list_symbols internally checks entries. Inventory is a live multi-read view, not a transactional snapshot.
- Added owner-run HC.STATE.typed_navigation and DWH/AC integration assertions for nullable/empty/mixed values, virtual roots, unavailable mounts, protected shape and hidden names. No tests run. Typed navigation is not yet wired to Symbol Editor; atomic empty/root/subtree semantics, protected full affected-set mutation, native LIB directory edge cases and protected virtual-ancestor navigation remain open. No locked contract changes, no new dependencies. ONESHOT_READY = FALSE.


### 2026-12-29 — Implementation P0.2d: atomic replacement shape and complete admission

- Extended existing selected atomic_tree / State.replace_tree only: empty relative map explicitly clears the exact addressed entry and colon descendants; singleton empty relative key ({"": value}) replaces the scope with one exact value (including null and empty containers). Logical mount roots cannot hold exact values; nested declared mounts and shared #BOT/#MM roots remain barred. Existing nonempty relative-file-tree collision rejection remains; mixed leaf-plus-descendant bulk publication is not selected. The import.code collector still rejects empty input before invoking this owner. No new public command, automatic delete, or cross-store rename.
- MEM and SQLite replace_tree now require the trusted admission callback as part of the selected internal adapter ABI. Candidate values are validated before mutation; complete removed/written key sets are computed at the adapter owner, and STATE inverts and verifies each key against the same logical mount/scope. Replacement of an existing key requires write; actual removal requires delete. SQLite BEGIN IMMEDIATE precedes affected-set enumeration and mutations, with rollback on denial/failure. MEM uses the existing synchronous single-owner dictionary swap. Callbacks are trusted synchronous non-mutating declarations/authorization; no assertion of distributed atomicity.
- DWH checks navigation admission at the addressed scope, then exact declaration and storage action for every affected leaf; AC checks existing navigation and write grants, retains active delete denial, and rejects restricted mutation. Neither consumes a filtered visible list for mutation admission. No new grants; no per-entry fallback. Protected virtual ancestors still require canonical root admission. Native FILE/LIB/PSQL remain unsupported for atomic multi-entry changes; no new dependencies or locked-contract edits.
- Added owner-run HC.STATE.atomic_tree_shapes (MEM/SQLite, denied deletion preserves prior tree, exact null/empty, clear, sibling and mount boundary) and DWH.tree_admission (undeclared hidden descendant, DWH deletion grant, active AC denial and admitted write). Test-only selected command is not published by production composition. No tests run. Next: reconcile mixed-tree/conditional-create/rename with actual UI requirements; P0.3 shared typed computation/publication and map projection; P0.4 TER lifecycle and resource reservation. No generic public bulk publication through BASIC validators yet; selected higher-level owner composition must preserve their validation. ONESHOT_READY = FALSE.


### 2026-12-29 — Implementation P0.3a: typed EXP result publication through BASIC

- Extracted the existing get owner exact typed read into read_value; get/cat, cp and symbolic literal assignment reuse it. Present null is returned, missing is an error, and an unselected ? explicitly fails without falling through to STATE. No expression syntax added to literal assignment.
- Existing write-effect `cp ?expression $/#/&target` now evaluates the selected EXP source using its existing restricted executor, then publishes the typed result through the same BASIC validator/owner dispatcher as ordinary cp/set. No implicit destination, result scratch, second evaluator, flattening or new CS command. Exact target semantics (not subtree replacement) are retained; destination owner and adapter decide allowed target type. EXP failure prevents publication; restricted EXP cannot itself execute cp. The selected scope and AC continue to govern both evaluation and publication.
- Closed private local BOT nested-execution admission at the selected EXP authorization callback: the existing BOT capability explicitly excludes nested execution, so its get/cp ? sources are denied before definition lookup. Ordinary admitted human/TER callers still use the existing selected authorization. No additional policy grant.
- Updated BASIC binding metadata and added owner-run EXP.publication, CHAT.local_bot_expression_admission cases (typed false/zero/null/string/empty values, missing, recursion, restricted write, unselected, separate source/destination authorization and BOT scope restoration). No tests executed. Arithmetic/aggregation, typed argument binding, parameterized definition ABI, map projection and TER remain open; historical math.<op> output syntax is not restored by this change. ONESHOT_READY = FALSE.


### 2026-12-29 — Owner boot report: BOOT_DEPENDENCY diagnostic correction

- Owner reported ERROR BOOT_DEPENDENCY: Composition dependency check failed. Source trace at 6e4aff1: Boot._initialize checks the selected local composition before opening adapters; AIGMos.build.dependencies and _local_dependencies collapse configuration, Expose, library, selected mounts and physical alias rejections to one boolean. Not a CS/EXP execution error or proof of a source dependency graph failure. Retired #CHAT configuration (removed in 36f5d32) is a strong candidate on an existing instance, not confirmed without owner config. Missing #BOT for a selected package, incomplete libraries, invalid Expose selection and aliased/protected paths are other possibilities.
- Refactored the same local gate to return safe fixed failure reasons and kept the existing boolean wrapper for provisioning. Trusted BOOT composition can raise DependencyRejected; BOOT retains existing BOOT_DEPENDENCY code, fail-closed admission, original ErrorSystem and pre-adapter timing. Explicit setup uses the same reason. No raw config values emitted, no automatic migration, deletion, mount admission broadening or new dependency. Retired #CHAT remains rejected; fresh development cutover only.
- Updated owner-run BUILD local runtime and alias assertions for precise EXP, retired-mount and alias messages. No tests run; owner must retry and provide resulting detail if still blocked. ONESHOT_READY = FALSE.


### 2026-12-29 — Owner-confirmed correction: #R library versus active & array

- Actual owner mount list confirmed the BOOT_DEPENDENCY cause: #R and #R:system. Owner explicitly clarified #R is a native .cs library, & is a separate executable STATE array loaded using existing cp. The earlier & / &system LIB mount change conflated two roles; this correction supersedes that decision, not a compatibility alias. Updated unlocked routine contract and handover.
- Canonical local LIB mounts #R (RW, library/routines, suffix .cs) and #R:system (RO, system/library/routines, suffix .cs). Removed the incorrect & LIB binding from local provisioning; & uses selected ordinary basic STATE. No automatic rewriting of existing config or data. Existing #R configs with old JSON suffix must be explicitly updated to exact canonical .cs bindings; no legacy reader. Existing installed records from old runtime need fresh acceptance, not silent migration.
- Existing cp loads a typed library array and uses active & publication. INSTALL library source selection #R:system copies actual commands into the owned &MM array rather than emitting a wrapper that runs a library reference. Package native .cs sources still install into their active arrays. CS run rejects direct #R execution. Active installed / entity-owned routines keep TER validation/snapshot refresh; ordinary & arrays are not all treated as CS. Library writes use the selected TER validation plus LIB RO/RW boundary. No new CS commands or mechanisms.
- Routine editor local document uses #R; shared authoring inventory distinguishes active & from #R library and System RO, longest selected entity prefix in existing UI. SITE entity views retain active scoped routine selection, not implicit cross-entity runtime execution. Updated owner-run BUILD fixtures for copy, independent deletion, native file preservation, System RO, direct run denial and explicit QC stage load. No tests run. Full package/action closure, stale runtime records and remote composition still open. ONESHOT_READY = FALSE.


### 2026-12-29 — Fresh owner instance: seven failing regressions and WebEngine endpoint

- Owner ran native tests on a clean checkout of 66f100fa2c5f36aa9f16387e11ecbd7bb0e3c836. Reported METAMODULE.chat_composition (Q_EXECUTION), SITE.local (SITE_DEFINITION), EXPOSE.share_session (invalid REST mapping), METAMODULE.rest_bindings (dispatch override did not execute), BUILD.manifest_real_minimal (BASIC bindings incomplete), BUILD.manifest_real_test (SQLite fixtures failed), SQLITE.atomic_tree_rollback (missing admit argument). No assistant tests run.
- Source-proven Q defect: AIGMos selected-system-prompt scanner only admitted undotted symbol heads, so the existing exact BOT-owned interpolation predicate never received #BOT.setup_fixture:mcp_result. Provider fixture explicitly requires the MCP result in the parent system prompt. Extended the existing text tokenizer for dotted heads while retaining exact own-root/SM checks, protected history/system exclusion and nonrecursive data interpolation. No grants added. Added assertions that sibling data and protected history remain unexpanded. Q_EXECUTION is generic, so whether this is the only Q failure remains owner-verification-required.
- SITE.local: current draft owner validates on set; the fixture incorrectly required saving duplicate/malformed drafts before publication. Assert both early rejection and explicit source publication rejection, prior draft and published source unchanged. EXPOSE.share_session uses actual selected read-only REST mapping rather than object() invalid mapping. BASIC manifest and registration declare exactly 15 selected commands; the obsolete fixed count of 16 is corrected, registry correspondence assertions retained. SQLite rollback fixture supplies the required trusted admission callback and verifies complete affected sets; BUILD.manifest_real_test executes these same SQLite fixtures, no separate mechanism.
- REST override fixture's fixed 12 scheduler ticks do not guarantee all three installed TER runners get a turn, since Scheduler.step advances one phase, not one full round. Advance a bounded four complete rounds using the actual selected phase count; retain assertions for actual dispatched payload, native effects and zero Error steps. No REST semantics changed or failure masked; verify locally.
- Owner screenshot: >static and >webengine are STOPPED on the selected 192.168.0.18:80. WebEngine reported WEBENGINE_BIND but swallowed OS classification. Existing WebEngine owner now reports explicit endpoint and safe OS error number and description; preserved code, selected endpoint and hard fail. Added occupied-port assertion. No port migration, auto-selection or extra listener. Actual local cause (permission vs occupied or unavailable address) remains to confirm.
- Owner explicitly clarified Jeeves must run THROUGH >webengine, not its own Expose. Audit finding: AIGMos.setup_local_chat currently publishes an extra >jeeves_chat entry via chat_expose_entry; that per-package listener ownership contradicts the shared WebEngine decision. Correct the existing WebEngine SITE selection/composition and setup ownership before calling this complete. Determine how one existing endpoint presents selected named SITE roots (Jeeves, Studio and others) without losing identity, authoring/AC or protected projection boundaries. Do not introduce a second listener, special application endpoint, implicit routing exception or fallback. Existing --setup-chat listener registration remains a known defect pending this composition correction; no new endpoint instructed. ONESHOT_READY = FALSE.

### 2026-12-29 — Source validation correction

- Owner reported unresolved import `errno` at fcaae3c. The explicit local build platform selection excludes errno; it already admits os, and REST_HTTP uses os.strerror(error.errno). WebEngine now uses that same selected standard-library operation for its endpoint diagnostic. No allowlist expansion or dependency added. Occupied-port fixture checks the actual platform error number/description, not a Linux constant. No tests run; owner rechecks source validation and BOOT. Shared WebEngine SITE composition remains open.


### 2026-12-29 — Expose console: explicit port owner editing

- Owner requested port changes directly in the existing Expose pane. Added E Edit port for the selected STOPPED instance, existing console text editing, Enter save and Esc cancel. The trusted local BOOT host selects an owner callback for this view; no generalized config-write CS, HTTP action, listener-specific editor, additional provider or user-data rewrite. Persist only the selected canonical config/exposes.json instances entry's port, preserving type, bind, SITE, sharing and boot_order. Validate 1–65535 and the existing full Expose/local composition before replacement; reject changed owner documents or running service. Use existing protected owner reader and atomic temp-file publication at configuration owner. No dynamic port probing or auto-assignment; bind remains authoritative.
- BOOT's admitted binding remains unchanged for its lifetime. Pane projects saved pending port separately and prevents its own start/restart/invitation actions on the stale endpoint; owner explicitly restarts AIGMos to apply. Other stopped endpoints remain editable. No automatic reboot or deletion. Direct CS still operates on the existing admitted BOOT selection until restart. This is intentionally not a live socket reconfiguration or a second lifecycle mechanism.
- Expanded existing EXPOSE.local_expose owner-run fixture for selected STOPPED/running, invalid/cancel, persisted exact config, stale owner rejection, pending UI and next BOOT selection. No tests run. Shared Jeeves/Studio WebEngine SITE composition remains a separate unresolved P0 item.


### 2026-12-29 — Standalone Symbol Editor composition

- Removed the implicit Q selection by interactive WebEngine SITE; the existing explicit Q owner config selects Q. A non-Q interactive SITE reuses the same selected SITE projector and its REST transport with no chat capabilities. A chat panel without admitted chat still fails projection. No implicit Q/BOT provisioning.
- Added installable `symbol_editor` package (tree #, flat $, ordered arrays &) using the existing generic symbol panel, no new command, service, dependency or storage. Whole namespace panels are loopback/local-only; route admission repeats that visibility restriction. Existing owner-controlled symbol families remain read-only in this generic surface; native CS admission remains authoritative. Dedicated definitions and installed routine editing remain with their current owners. The browser uses the existing definition editor for all three views.
- Owner must explicitly select an interactive WebEngine SITE `#SITE:symbol_editor` and provision the existing #SITE/install mounts, then `install metamodule symbol_editor`. No endpoint is added automatically. Source fixture covers root scope, read-only entries, cross-namespace rejection, native set and array publication. No tests run.
- OPEN: dynamic target admission and migration of current selected SITE action routes to the sealed REST operation map; Studio alias/composition of Symbol Editor, explicit local exposure selection UX, manual clean-instance verification. Do not mark the shared WebEngine listener architecture or Studio complete. No duplicate package-specific backend or artificial routine wrapping a native command was added.


### 2026-12-29 — Routine Editor foundation and deferred node projection

- Owner clarified: Routine Editor is an independent MetaModule consumed by Chat, Studio and other modules; editing consists of CS rows in ordinary & arrays, using shared Symbol Editor mutations and existing routine validation/publication. #R remains independent library. Node Editor, foldable execution view, dispatch fan-out and interactive debugger are deferred until base mechanisms work.
- Static source re-audit at bb3519c4f0b567212aaf92464be98f7148256402: indexed array operations, owner publication, literal nested routine projection, TER runner index/pending and Outcome exist. User step control, hierarchical typed receipts, actual one-to-many dispatch and full authorized executable inventory do not yet exist. dispatch currently selects exactly one CS line by a string key; do not claim fan-out or invent new dispatcher. Current SITE routine editor still depends on chat scope. See [ROUTINE_EDITOR_FOUNDATION_AUDIT_2026-12-29.md](ROUTINE_EDITOR_FOUNDATION_AUDIT_2026-12-29.md).
- Next P0: dynamic target admission and resource/owner/effect/AC scope for shared REST operations; common symbol mutation via native CS, then independent routine editor -> Chat -> Studio. No graph/runtime/extra backend. Preserve locked contracts and existing fixed target semantics. Source audit only; no tests. ONESHOT_READY = FALSE.


### 2026-12-29 — Shared canonical STATE mutation admission implemented (owner verification pending)

- BOOT binds TER's single reservation owner to underlying STATE; set/delete, INPUT and actual atomic tree affected keys use the same canonical check. Independent held-key writes fail before adapter mutation; unlisted writes under an active lease fail. Native own/nested execution and pending poll/cancel/drain re-enter the exact same lease. Existing AC and owner validation preserved. No new dependencies/commands/parallel mechanisms.
- BOOT rejects unsupported reserved write/control effects using existing selected CS registry/source identity; native run/dispatch re-enter TER and actual native mutations use STATE. No independent event emission or unadmitted Q/Expose effects inside held lease. This is a conservative development admission boundary, not a new dispatcher or global restriction on ordinary commands.
- Source fixture changes cover shared exact conflicts, tree and INPUT writes, nested deferred completion, unlisted mutations, AC authorization and release. Tests not run. See [audit](ROUTINE_EDITOR_FOUNDATION_AUDIT_2026-12-29.md).
- Next P0: resolve dynamic target selection via sealed operation map and trusted scope/input; retain explicit fail-closed effect admission until separate asynchronous owners are composed. Audit selected direct mounted adapter writers; hierarchical overlap remains unapproved. Common Symbol/Routine Editor, Chat/Studio consolidation remain open. ONESHOT_READY = FALSE.


### 2026-12-30 — Scoped native REST mutation composition

- Implemented named dynamic resource selection at existing INSTALL/REST ownership boundary. `rest_resources[operation] = {"scope":"$module:data"}` selects exact or colon child (#/$) or exact/dot child (&); no bare roots, wildcard or arbitrary CS. Only `save`/`replace` mapped to `cp --selected #REST:<module>:<operation>` and `delete` mapped to `delete --selected #REST:<module>:delete` are admitted with this declaration. Fixed-target lists and owned routine declarations retain their existing contract, not a fallback. INSTALL validates scope navigation and selected exact input.
- The common CS parser validates a typed `{"target":symbol,"value":JSON}` or delete `{"target":symbol}` request. Ordered arrays require an array value. Native cp/delete read it from the exact selected input symbol and reuse the existing publication/delete owner, not a second mutation handler or interpreter. REST admission uses the same decoder and selected scope, rejects malformed or outside target before input write (400), then existing BOOT canonical resolution and TER reservation hold input plus the exact selected target. A shared input remains BUSY even for distinct targets; separate inputs/targets can proceed independently. REST 204 remains admission, not terminal result. Direct human CS retains ordinary authority; the scoped map policy applies to the selected REST admission, not an additional access-control grant.
- No new commands, modules, dependencies, storage, fallback or scheduler. Native command argument/binding documentation updated. Existing local package REST source fixture extended for invalid scope, sibling escape, injection, BUSY, different resources, native save/delete, lease release and persisted map restore. No tests run.
- OPEN: broad namespace editor admission (must respect protected owners), scoped GET + stale-draft/present/expected and terminal result projection, authenticated production map selection (active AC delete remains unavailable), non-storage/async owners and exact hierarchical policy. Do not remove current editor projection before equivalent owner-admitted functionality. Node Editor still deferred. ONESHOT_READY = FALSE.

### 2026-12-30 — Snapshot-checked selected mutation

- Exact read via native `get <symbol> --snapshot` produces `{present, expected}`, distinguishing missing from stored null. Existing read authority applies. No new command or second storage.
- Selected cp/delete requests now require the explicit snapshot (no old shape accepted); delete requires present=true. Typed recursive comparison distinguishes nested true/1 and does not depend on object member order. The same comparison is reused by the existing local Symbol Editor. Ordinary fixed-target REST/CS mutations are unchanged.
- BOOT checks the selected snapshot under the existing TER lease using the command STATE facade, before writing the input or admitting an event. Stale yields 409 STATE_CHANGED and releases the lease. Native selected cp/delete recheck at actual execution; no double storage or automatic retries. 204 is still admission only. AC read authority remains independent from write authority.
- Updated source fixture for malformed snapshot, absent/null, stale admission and no input, lease release, nested typed comparison and direct stale CS. No tests run. Scoped GET registration and terminal result projection still required before full Symbol Editor cutover; broad namespace protection remains unchanged. ONESHOT_READY = FALSE.

### 2026-12-30 — Common named-scope snapshot read projection

- Native `ls <named $/#/& scope> --snapshot` uses existing STATE navigation and exact get snapshot read, returns rows `{target,present,expected}`. The shared SYMBOL_SYNTAX named-scope predicate is also used by INSTALL dynamic target selection; siblings sharing a string prefix do not leak. Bare roots are not admitted for this full-value projection. No new read backend, storage or route registry.
- A package can map `list: "ls $module:data --snapshot"` in the same operations map and use fixed GET `/rest/<module>/list`, preserving A19-032/033/037 `?REST` -> restricted EXP and selected read authority. No GET payload or browser-selected CS. This is a whole named-scope projection, not parameterized single-target GET, pagination or a terminal job receipt.
- Existing native local fixture now maps that GET, checks sibling exclusion, unregistered path rejection, and refreshed committed values following scoped TER save/delete. No tests run. Next: compose existing WebGUI editor with admitted package operations and terminal refresh, while preserving protected broad ROOT owners and local read-only display. ONESHOT_READY = FALSE.

### 2026-12-30 — Shared WebGUI scoped REST symbol projection

- **Boot/source blocker:** at HEAD 5223658 `system/library/expose/webengine.py` had a broken JavaScript namespace literal and an orphan duplicate of its tail (560 identical lines plus a fragment of the old symbol projector) after the first complete WebEngineBinding. Removed the duplicate and restored the literal. No separate source copy remains.
- Existing REST SITE projection now accepts the same `symboleditor` and `symbolviewer` panel kinds with explicit named `symbol` and `read` route; editor additionally selects `save` and `delete`. At binding startup, the selected installed expression must be exactly `ls <symbol> --snapshot`; both mutations must resolve to that exact named scope and their expected operation type. An admitted route alone is insufficient. No request-time CS, additional dispatcher, external dependency or arbitrary endpoint. Existing local root/viewer action surface remains distinct and is not a fallback for REST-bound panels.
- One `mountSymbolProjection` constructs the existing common Definition Editor for both explicitly selected bindings. REST list rows supply captured typed values; POST uses exact target/present/expected/value. Common draft captures presence at open instead of deriving it from the changing inventory; missing arrays use expected=null. Live refresh does not replace dirty, new or admitted drafts. REST 204 is reported as admission, not "Saved" or "Deleted"; explicit Refresh reopens committed STATE. No automatic retry or inferred terminal completion.
- Updated source fixture to publish a named-scope REST SITE with both projections and actual installed map, reject unadmitted bindings, check source duplicate/literal and retained scoped REST admission. No tests run. Broad namespace mutation policy, terminal receipt and actual Symbol Editor/Routine Editor package migration remain open. No production package files changed; no package backup needed. ONESHOT_READY = FALSE.

### 2026-12-30 — Actual reserved TER completion receipts

- Selected mutation schema now requires an opaque `receipt` of 32 lowercase hexadecimal characters alongside target/present/expected/value (delete omits value). No previous shape accepted, no retry path. Native selected CS consumes the same structured request; receipt correlation only registers for admitted scoped TER POST. Ordinary fixed-target and direct-event POST still return their existing 204 admission. Rejected scope, stale snapshot, BUSY or failed input publication creates no receipt; duplicate retained id returns 409 TER_RECEIPT_EXISTS.
- The existing lease carries correlation into event, queued runner, active runner and deferred drain. TER owns the minimal detached receipt projection: {id,runner,status,code}. Pending is not terminal; normal routine completion -> ok; actual error/handoff failure -> error with the existing error code; confirmed discard/flush -> cancelled. Cancellation fences retain pending and held resources until underlying work drains. Terminal history is bounded by the existing event + runner capacities; live receipts are never evicted. No new queue, persisted storage, dependency, grant or separate executor. Receipt scope uses existing per-runner read authority; no raw target/data/command/credential exposed.
- Existing native `ls %<module> --receipts` is read-only and selects exact or colon-child runner scope. Installed `refresh: "ls %<module> --receipts"` yields fixed `GET /rest/<module>/refresh` via existing restricted EXP. Named REST SITE editor explicitly selects this receipt route at startup and must use same-module native save/delete declarations. Common Definition Editor submits random client correlation and polls that route; only TER ok displays completion. Error/cancel retain draft; uncertainty or evicted/missing receipt never generates a retry, success or inferred completion. Browser may explicitly leave/reload current STATE. 204 remains admission only.
- Added source fixture for correlation shape, duplicate receipt, no receipt on rejected admission, actual pending/ok via existing REST+EXP, failed runner, cancellation drain vs flush, exact scope/read authority and bounded terminal retention. No tests run. Authenticated production composition and per-invocation step outputs remain open. Next: broad symbol namespace owner policy, actual Symbol Editor/Routine Editor package migration. ONESHOT_READY = FALSE.

### 2026-12-30 — Actual Symbol Editor package, root owner policy and selected exact reads

- Centralized the generic editor's existing protected-owner selection in SYMBOL_SYNTAX: shared bounded editor reference, root/named scope membership and generic_data_target. Existing local generic projection and new REST scoped admission consume this same predicate; protected configuration/installer/BOT/library/owned routine namespaces remain read-only in broad generic editing. Actual native publication, AC and canonical STATE/TER lease still decide effects. Bare roots are allowed only as explicit scope declarations; root + redundant named scope in same family is rejected. Named owner-specific selections retain their own native publication paths. Generic selected mutation retains canonical 256-character CS grammar; other readable legacy library names are read-only.
- Scoped declarations now use a single explicit `{"scopes":[...]}` list, including one named scope. Old singular shape is not accepted. INSTALL admits only native scoped save/replace/delete and the explicit selected `open: "get --snapshot"` read declaration (with scoped resources). For selected open the base expression is a fixed selector, not independently executable: exact canonical item token yields the actual `get <reference> --snapshot` line only after scope and stored EXP integrity check. REST admits just that one additional item component for selected map read, preserving deterministic `?REST:<path>` and restricted EXP/CS. No query/body-selected CS or dynamic route registrar. No bare-root bulk snapshot.
- `ls --editor` uses existing STATE navigation to return names and generic read-only flags for #/$/&; values are loaded one at a time through the selected exact open operation. Existing common editor filters the same inventory per root and uses captured snapshot + TER completion. All three actual Symbol Editor package templates now bind the same 5 installed operations and scope list. Old standalone local interactive projection is replaced in that package, not a fallback. Other existing specialized/local consumers remain to migrate. Package is loopback REST SITE, not public WebEngine; operator still explicitly selects Expose and starts generated save/delete runners. README gives configuration. No new dependencies/queues/storage.
- Extended existing regression source to install the actual package in its own local REST SITE, check root pages, root inventory flags (no bulk values), exact snapshot, malformed item rejection, protected owner denial before input publication, and actual admitted generic write. No tests run. Package backup required after source commit. Routine Editor/Studio/Chat and authenticated production map selection remain open; ONESHOT_READY = FALSE.

### 2026-12-30 — Independent Routine Editor command-array projection

- [x] Actual routine_editor MetaModule owns a standalone local REST SITE and selected list/browse/open/save/delete/refresh map. Active `&MM` inventory is named, exact, and uses existing selected STATE facade; `#R` library is a separate read-only projection. Selected reads bind the existing get snapshot primitive. Commands are raw text rows in the existing ordered array widget; the save value is the actual ordered array, not a document/string copy.
- [x] INSTALL remains actual publication/validation owner; shared routine_operation_targets identifies generated operation routines for inventory flags and the existing publication guard. Native selected cp/delete, TER queue/receipts and existing installed routine snapshot reload retained. No new runtime, dependency, runner type, or storage. Named inventory extends the existing ls --editor operation, not a new command.
- [x] Production package installation and local REST source fixture extended for exact routine/library reads, owner flags, library write denial and actual active-array mutation. Existing View fixture selects required EXP/#MM/#REST explicitly. No tests run.
- [ ] Owner-run test and clean installation. Separate standalone local SITE requires operator-selected REST expose and runner startup. Retained local TUI/Studio and chat-specific projection are not yet cut over; migrate consumers to the same installed map, then remove replaced WebEngine-specific operation surfaces. General non-MM runnable inventory and selected library-to-active cp UI, run/step/output controls, Studio composition of both editors, REST dependency startup, and authenticated production admission remain open. Node editor postponed. ONESHOT_READY = FALSE.
