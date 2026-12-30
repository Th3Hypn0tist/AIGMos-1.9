# Latest owner decisions — 2026-12-30

Read [INSTANCE_SELF_REST_COMPOSITION_2026-12-30.md](INSTANCE_SELF_REST_COMPOSITION_2026-12-30.md) first for the instance-owned #SELF STATE, #REST instance registration, empty bindings, generic .tmpl sender/action/data protocol, editor composition and cross-instance write lock requirements. Supersedes conflicting development plans; locked contract reconciliation and implementation audit pending. No tests executed.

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

## REST/EXP and boot.cs implementation — 2026-12-28

The first correction layer is implemented in source; owner-run acceptance is pending. Ordinary CP now selects existing EXP and cooperative local REST transport. No alternate command parser or HTTP dispatch framework was added. Static/WebEngine detached public HTTP moved intact into the independent PUBLIC_HTTP library; REST_HTTP is independent of WEB_AUTHORING.

Explicit owner configuration (merge into existing documents; do not overwrite existing configuration/data):

- config/config.json: `"exp": {"source":"lib","path":"library/expressions"}`. Create the local `library/expressions/REST` directory. For example `library/expressions/REST/value.json` contains the JSON string `"get $example:value"`. The existing LIB adapter reads exact definitions; the existing EXP evaluator executes restricted CS. The configured definition directory is read-only to EXP and not a new symbol store or HTTP route registry.
- config/exposes.json instances: `">rest": {"type":"rest","mode":"$","bind_ip":"127.0.0.1","port":8887}`. Explicit boot_order required; use [] to start manually. GET /rest/value evaluates ?REST:value. For # mode select `"mode":"#"`, configure state.structured=true and an explicit #REST SQLite binding with its own file, e.g. `"#REST":{"adapter":"sqlite","config":{"path":"rest.sqlite"}}`. POST writes route-derived #REST address; optional `post_events` maps exact /rest/... paths to owner-selected TER events. No LAN/public binding or credential fallback added.
- boot.cs may contain `test all`, `expose.start >rest` or `expose.start >jeeves_chat lan` in explicit order. The owner-controlled boot script runs once after Expose control activation and before configured autostart, with no scheduler polling until boot succeeds. An explicit start and boot_order for the same service do not reopen it; if the script stops a configured autostart service, boot_order subsequently starts it. For fully script-controlled lifecycle use boot_order:[]. AC scripts remain rejected; hard fail and cleanup preserved.
- Successful CSo results appear in the interactive console buffer; ephemeral invitation data is not printed to redirected stdout or written into STATE or logs by this projection. Non-interactive boot has no invitation display.
- Owner regression fixtures: BUILD.real_closure and EXPOSE.local_rest_boot_script; existing REST/EXP/BOOT/Expose fixtures remain. No tests run by agent.
- Still open: migrate existing SITE and Definition authoring custom mappings in one coherent MetaModule/INSTALL change; pending exact expression/event/routine package ownership, FlowChart and Jeeves routine graph, tool vertical. Standalone REST plumbing does not itself fix Jeeves custom action handlers or MCP.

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

Start with JIT_IMPLEMENTATION_WORKLIST.md, then referenced decisions/audits. Proceed to source implementation rather than another general planning round. Preserve explicit gates and owner-run tests.

## 2026-12-28 — remaining dependency audit

Read JIT_REMAINING_DEPENDENCY_AUDIT.md after JIT_DEPENDENCY_AUDIT.md. Local implementation may begin; no runtime changes/tests yet. Provider streaming incompatibility and AC/local distinction documented; remaining gates explicit.

## 2026-12-28 — dependency audit

Read JIT_DEPENDENCY_AUDIT.md. Actual source and two locked queue blobs compared; dispatch ready for implementation, Q/QC core dependency path identified, remaining exhaustive checks explicitly listed. No runtime changes/tests.

## 2026-12-28 — CS dispatch

Read CS_DISPATCH.md. Owner confirmed one CS command for symbolic value/action binding: ordinary # JSON mapping of selection values to CS command strings, including `run &routine`. Existing Runner executes selected command unchanged. No new port, adapter or execution mechanism. Documentation only; implementation pending. JIT Q/QC work remains open.

## 2026-12-28 — latest owner decision: JIT Symbolic Memory

Read JIT_SYMBOLIC_MEMORY.md and the first P0 section of WORKLIST.md. QC takes explicit output and #MCP/#T scopes plus prompt; Q resolves scopes in its dynamic systemprompt every invocation. Shared typed payload composition; no auxiliary BOT/chat or copied definitions. Source findings S-013–015 confirmed; implementation and contract audit pending. Older scope/list and automatic stage plans are superseded. No tests run.

## 2026-12-28 — explicit parent routine ingress

Selected BOT routine field now delegates q.send to existing TER. Parent must end in selected Q input; nested independent native and MCP QC stages get the immutable original prompt without changing shared input STATE. Current local implementation serializes composed turn against other Q/QC ingress. Existing owner validation and clear/cancel preserved. See TOOL_ROUTINE_COMPOSITION.md. Jeeves package backup verified 14 exact blobs at destination f3eb090af8c5b665f7fa55974c201c65fe62fea0. No tests run; local acceptance required.

## 2026-12-28 — declarative SITE popup implementation

Jeeves now declares each popup button and independent Export target in .tmpl; existing installations must explicitly run `install jeeves_chat site` after update. Local edits remain protected. The old chat_actions mechanism is removed. Shared WebGUI bindPopup can attach to any trigger; WebEngine mounts the already admitted panel or existing whole-page layout without navigation. See SYMBOL_PROJECTION_CONSOLIDATION.md. No tests run. Package source backup must match current source commit and blobs.

## 2026-12-28 — selected general Symbol Editor / Viewer

Latest source-validation correction `3ff976933b6f98347c0785899b8ecc9588950a18`: optional Q import removed from Web Authoring. Selected SITE symboleditor and symbolviewer reuse one generic editor; restricted scope, stale snapshot, read-only and existing owner validation preserved. See SYMBOL_PROJECTION_CONSOLIDATION.md. No tests run; no changed MetaModule packages. Remaining parent ingress, universal popup wiring and legacy removal.

## 2026-12-28 — shared ordered-array projection

Studio/Jeeves routine editor uses shared WebGUI indexed array draft control; selected RO & viewer shares it. Existing routine validation and write path unchanged. See current HEAD. No autonomous runtime tests, no package changes. Generic RW symbol publication and automatic parent routine binding remain open.

## 2026-12-28 — prompt collection and resolver implementation

See current HEAD and SYMBOL_PROJECTION_CONSOLIDATION.md. BOT prompt_collection is a named explicitly selected #/$ text collection. Built-in prompt choices remain available. Custom selector binds exact source references; switching collection requires unbinding any excluded active reference. Q/QC use common bounded whole-symbol resolver and fail closed on missing selected sources. Remaining: automatic parent chat routine composition, native array mutation, generic SITE popup bindings and legacy removal. No tests run; no changed MetaModule packages.

## 2026-12-28 — implementation status (partial; owner acceptance pending)

- [x] Direct CS-composer actions, shared WebGUI dialog, no Context action: `a77e3f19203f62cbff4917b40d0f96cfdbc6e48d`.
- [x] Explicit BOT native/MCP capability bindings via existing owner writer, selected model streaming controls and actual q.live Thinking projection: `d353044ead1e94c6a3367064fd7a1c2b2bf08b2e`.
- [x] Shared WebGUI collection tree/list and breadcrumbs for definition editors and selected non-chat RO symbolviewer; restricted existing ls/cat: `cb5c67a7deca70035290cf536e975fd109193f49`.
- [x] Actual TER once-mode raw dispatch trace, selected human CS panel dialog. This commit.
- [ ] General declarative #SITE popup bindings and custom selectable #/$ prompt roots, keeping owner authorization. Shared native indexed & mutation and complete editor consolidation.
- [ ] Automatic parent q.send routine composition, independent MCP/#T stages, full tool vertical local acceptance, event-runner trace, and remaining legacy removal. Do not equate model response with runtime error root cause.
- [ ] Finish systemprompt resolution using existing authority-bound mechanism before Q/QC execution. Current local BOT Q/QC share selected prompt path and only expand admitted BOT memory references. Preserve the existing owner checks; do not broaden symbol reads implicitly.
- [ ] Operator tests locally; no autonomous execution. Review capability binding, true-stream UI, selected RO inventory, routine trace, and popup navigation. No new dependencies/locked contract edits or MetaModule package edits in these increments. Existing package backup remains as verified previously.

Continue implementation from current coderunner HEAD, not from a new audit cycle. See SYMBOL_PROJECTION_CONSOLIDATION.md for exact boundaries and open work. Do not call the whole OneShot complete yet.

## 2026-12-28 — package backup verified

Owner explicitly authorized the one-way package copy. Complete Jeeves Chat and Chat Editor package directories (16 files) from source commit `1fc92cdf3e1219b834a50d20497658b47ce12f1d` mirrored to Th3Hypn0tist/AIGMos-metamodules main commit `cd2b303554a240469bef1b1631769ae6f2dc2afe`. All 16 destination file paths and Git blob SHAs compared against source; exact match. Backup manifest includes source provenance. Earlier backup blocker is resolved. No runtime changes or tests executed.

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

# Current handover — BOT OneShot P0 audit (2026-12-26)

Controlling next work: WORKLIST.md top P0 audit checkpoints and Next OneShot P0–P8. Owner reported tests passing after f0c1031; GUI acceptance open. Latest owner decisions: #BOT:<id>:chat, shared #BOT:SM exposed as #, BOT-only own namespace/shared memory write restriction, Human Input Run human origin, cross-bot reads later AC, independent Chat Settings, compact composer selections, system/role/Coder prompt population. Audit confirms existing TER actor interface, SQLite, CS and Q mechanisms; local actor wiring, BOT schema/migration and canonical correspondence remain open. Runtime chat tools currently disabled by worker binding; Ollama chat text-only. MCP discovery is not invocation. No runtime tests or implementation in this audit. Preserve locked contracts, no new dependencies, no autonomous tests. Continue P0 remaining items in WORKLIST before affected implementation. Prior backup block remains open.

---

## Follow-up — shared editor collections and Style

Studio authoring now selects named definitions via the existing shared definition editor, not hardcoded example documents: routines (native & and #R, admitted/system rows read-only), prompts (#P), tools (#T, selected command inventory and inactive schema draft), MCP (#MCP and item-specific discovery), symbolic memory (selected $studio:memory scope only), role/chat collections and alias installed-model selection. Exact owner CS reads/writes/deletes; routine validation and inventory shared with the existing SITE editor. Alias Editor chooses an installed model pin through the Q-selected provider inventory, not external provider configuration. Studio adds a bindings.tmpl view while preserving existing view snapshots; component migration remains explicit/additive.

Style: shared semantic tokens drive compact default, authoring layout no private hardcoded palette, removed arbitrary three-cell collapse; default workspace controls and navigation styled via shared classes. Selected site package CSS remains bounded/isolated to that SITE; composed authoring pages optionally accept selected package style/tokens.json (allowlisted color/size token values only, wrapper-scoped, no arbitrary CSS or client-selected paths). Legacy role spelling is normalized to singular extensionless #ROLE for new published chat definitions, existing role source remains read-only. No locked contract/model change.

Remaining verification: runtime/manual native test and full GUI behavior, formal canonical correspondence, and explicit AC-enabled host runtime composition (existing AC static Q unchanged; ordinary local launcher intentionally rejects active AC). Project-level symbolic memory remains unavailable without its existing selected mount/grants. Do not equate source integration with tested implementation. No autonomous runtime tests run.

---

## Follow-up — install-time chat admission

The Q host now reads chat.json only for an explicitly selected package install or a previous installed legacy migration; new Q-selected builds no longer seed uninstalled chat packages at BOOT. The existing installer invokes a narrow host prepare/apply callback after plan validation. Creation within #CHAT initializes missing symbols only, records migration, preserves existing edited definitions/history, and returns ordinary-error rollback to the installer. Q-free installs of chat packages reject rather than creating unusable definitions. Old unmounted legacy installations remain compatible; #CHAT/role roots are provisioned once, then runtime creation/installation does not require BOOT. This closes the previously recorded install-time admission item. Source syntax parsed; runtime tests not executed.

---

## OneShot source increment — 2026-12-26

Implemented source changes in the first integrated pass (not runtime-tested):
- Q selected by owner config independently of interactive Expose. Existing alias queue carries stable chat identity and exact literal input; runtime declaration/profile/role acquired before first provider yield, local job-scoped read/write capability, fixed local backend group, stale alias rejection. Existing AC-enabled static Q paths retained, not converted to dynamic admission.
- Optional #CHAT SQLite mount and #ROLE LIB roots use existing adapters. Existing .role system files remain read-only via selected LIB suffix (no duplicate system files); user roles are JSON, legacy role spelling normalizes to one identity. Setup provisions roots once, existing histories retained; legacy migration seeds only into missing records and marks migration. New runtime definitions via owner-routed set #CHAT:<id>, no restart after provisioning.
- Runtime Q alias model overlay uses existing STATE and selected installed model pin. Chat scope/model/prompt rebinding deferred; ordered QC retains enqueue-time profile snapshot. Q literal entry q.send avoids shared scratch, queue capacity unchanged.
- Jeeves SITE polls selected admitted instance list and SymbolViewer, no pending send/edit blocker for runtime selection, stable selected routes, local/LAN boundary; current context from provider counters. Existing static compatibility retained.
- Studio independent Role, Chat and Alias authoring via shared definition editor, explicit install studio composition migration (additive, existing snapshots unchanged); existing six components retained. Bounded installed SITE style asset selection (site only, no untrusted CSS authoring). ls help includes >.
- Added native runtime chat admission scenario for owner execution (two identities, shared queue/history, role rebinding, multiline and literal symbol text). Python source syntax parsed only; no project code imported or executed, no tests/app/provider/linter run.

Owner local acceptance (after pulling): provision optional mounts once with existing --setup-chat flow when absent, restart once, install role_editor, chat_editor and alias_editor, then install studio composition for existing Studio or install studio for fresh. Set a new #CHAT:jeeves2 row with alias default, root $Q:jeeves2, input $jeeves2:input, role #ROLE:system:jeeves and explicit history $Q:jeeves_chat:ch for shared view; omit history for independent. Send while prior job runs; verify live list and history. Run existing native tests manually. Do not claim runtime validation before results.

Remaining: Full protected AC-enabled runtime instance admission (existing protected static paths preserved), selected install-time chat declaration admission independent of Expose seed migration, complete generic routine/tool/prompt/memory editor collection migration, rich Alias Editor installed-model selection widget, composed component-style isolation, full browser/UI verification and canonical correspondence remain open. No source model or locked contract changes. Do not claim entire OneShot complete. Source-only increment, owner acceptance pending.

---

## Final pre-implementation handover — 2026-12-26

Start the next session on branch coderunner at current HEAD. Read [FINAL_ONESHOT.md](FINAL_ONESHOT.md) first: one controlling ordered file-level implementation worklist covering runtime admission, Q, CS, symbols, MetaModules, Studio, WebEngine, WebGUI, Style and canonical constraints. Then read SYSTEM_GUI_AGREEMENTS.md, WORKLIST.md and the existing related source as needed. Do not spend another session repeating the same audit. Read older documents for context only where not superseded. No source was changed in this audit; no package backup is needed yet.

ONESHOT_READY = TRUE (bounded scope); IMPLEMENTATION = NOT_STARTED; CANONICAL_VALIDATION = NOT_EXECUTED; RUNTIME_TESTING = OWNER_ONLY / NOT_EXECUTED. Root owner decisions take precedence. Existing project constraints: no autonomous test runs, no new dependencies, no locked spec changes, no KE changes, preserve local edits and histories, no main merge/force push. The implementation session is authorized to implement the worklist; if an implementation detail conflicts with an actual contract, isolate that item and continue independent work. Full canonical conformance cannot be certified before implementation and formal validation.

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

# Latest owner decision — runtime chat lifecycle

Read the new owner decision in SYSTEM_GUI_AGREEMENTS.md and priority implementation delta in WORKLIST.md. Chat creation/edit is runtime, binding resolution at execution start, existing queue shared by alias; no restart fallback. Source changes and owner tests pending. Remaining GUI/canonical/admission gates still open.

---

# Latest preparation handover — 2026-12-26

Read the new OneShot preparation checkpoint at the top of WORKLIST.md. Audit evidence and file-level implementation order are preserved there. Readiness remains FALSE pending the explicit gates. No implementation or runtime tests performed; no changed MetaModule packages to back up. Verify live HEAD before continuing.

---

# Latest OneShot implementation checkpoint — 2026-12-26

Read [ONESHOT_IMPLEMENTATION.md](ONESHOT_IMPLEMENTATION.md) first.
The test corrections and WebEngine/editor increment are committed separately.
Existing installations require explicit `install jeeves_chat site`; local
published edits are protected. No runtime tests executed here. The exact
#CHAT/project/role schema, full CS recovery, KV model aliases and full Studio
composition are still open. Verify branch HEAD before continuing.

---

# ACTIVE HANDOVER — 2026-12-26 (supersedes historical status below)

Repository: https://github.com/Th3Hypn0tist/AIGMos-1.9
Branch: `coderunner`
Last implementation baseline at handover: `2689fe890a53ef29c6117dd63de9d7e9d58261bb`.
The next commit is documentation only; verify live HEAD before editing.
MetaModule backup: https://github.com/Th3Hypn0tist/AIGMos-metamodules/tree/main
Last backup: `1f29f5ca640efa6ffb84da913bb30224a8dc5589` (96/96 source-definition blob identities verified
against the implementation baseline; no private data/runtime code in backup).

## Immediate next task

Implement the owner-approved **generic SITE navigation shell** recorded in
[GUI_ARCHITECTURE.md](GUI_ARCHITECTURE.md) and
[CURRENT_ARCHITECTURE.md](CURRENT_ARCHITECTURE.md). Read the top of
[WORKLIST.md](WORKLIST.md) for acceptance and priorities. This decision is not
yet implemented. One breadcrumb above content (root : ... : current page),
left sidebar only current page's direct children, hidden on leaves. Current
page .tmpl owns content; optional right panel by layout. No separate menus,
no duplicate SITE hierarchy, no special Jeeves navigation. Keep actual
package actions working while moving navigation into the shared shell.

## What exists now (inspect source; not a claim of full acceptance)

- Normal AIGMos.py, named Expose/WebEngine reads selected #SITE; independent
  StaticHTML #WEB. Local Jeeves MetaModule selects the shared portable role,
  owns its chat history, prompt/model settings and native .cs routine/TER
  bindings. Local Q without AC works in selected configuration; active AC
  still requires normal authorization, and this interactive projection is
  not a substitute for AC-authorized ingress.
- `5f8a5b2` live per-chat model selection; `b11277e` provider alias separation:
  q.alias is provider, model independent. Server resolves native installed
  digest and snapshots exact admitted profile, selection persisted in
  `$jeeves_chat:model`, history retained. Existing provider config is owner
  controlled, only selected loopback Ollama endpoints. Changing configured
  provider/model in chat is live; adding/editing endpoint remains offline
  owner action. Old q.json profiles remain supported. No new dependencies.
- `dbf8148` shared scoped Tool/MCP authoring through selected CS; manual
  discovery only (no tools/call, no implicit grants). Legacy installations
  may require explicit `--setup-editors` plus restart; inspect package and
  config versions. Scoped Prompt editor and System development prompt are
  available; general ordered prompt/role/tool bindings remain open.
- `76d33b0` shared three-area chat workbench and installed model picker:
  searchable names/family/parameter size/quantization, native size metadata
  when available, explicit context and output token settings; no downloads.
  Existing native token-usage telemetry uses prompt_eval_count + eval_count,
  correlated to exact request/provider/model/digest. Unknown when unavailable,
  invalidated on model switch; no tokenizer dependency.
- `2689fe8` removes redundant title/navigation for single-chat SITE, neutral
  chat composer and labels. Do not equate this patch with the new general
  SITE navigation decision.
- Owner screenshot after 76d33b0 demonstrated the chat layout, model
  profile-gpt-oss-20b:128k / ollama, conversation and a real context reading
  2566/8192 tokens (31.3%). This is browser evidence of that session, not a
  full test pass or proof of model switching, all editors, or current
  single-chat cleanup. Raw Markdown appeared in a response; rendering
  remains a UX task. No automated runtime tests executed by assistant.
- Standalone editor packages exist at library/metamodules; not all are live
  in WebEngine or composed into Studio. Symbolic Memory existing local
  editor is not general chat-memory integration. Sampling/load parameters,
  hardware monitor, true multi-chat management, tool invocation, general
  role/Bot/Chat editors and active-AC web admission remain pending.
  Earlier owner reports of errors must be verified, not assumed resolved.

## Constraints / priorities

AIGMos remains SSOT; complete changed MetaModule definitions only backed up to
AIGMos-metamodules with commit/blob provenance. Routines are .cs, one CS per
line; use cp, retain event.emit; no duplicate state.copy or execution engine.
Web first; TUI shares semantic hierarchy. Every completed editor capability
also selectable in Jeeves; keep Studio composition reusable. Study Unsloth
workflow and layout concepts only; original AIGMos theme, no copied code.
Do not invent commands, grants, capabilities or alter locked contracts.
No autonomous test/application execution or cloud execution; owner runs tests
locally. Work from actual HEAD and existing source; no force/main merge.
Commit only within explicit owner authorization. Report actual verification,
blockers and required operator actions.

---

# Historical handover (retained for evidence; superseded where conflicting)

# AIGMos 1.9 — Coder / Studio handover (current)
Date: 2026-12-25 | UNLOCKED development, owner decisions and implementation evidence
Repository: https://github.com/Th3Hypn0tist/AIGMos-1.9
Branch: `coderunner`
Code baseline at handover: `3c9064c59a890aebc28c122f56ba8c35e12cfa0b`.
This is the current entrypoint. Earlier handover at commit `a4ea210` and historical fixture instructions remain Git history, not startup instructions.
Read **GUI_ARCHITECTURE.md** first, then this file and the latest WORKLIST.md sections. Owner decisions here supersede older contradictory notes.

## Goal

AIGMos Coder (CodeRunner was a working name) is a User MetaModule in the ordinary AIGMos instance: a full vertical dogfooding test, not a standalone coding tool or OpenCode clone. Coder authors routines, prompts, roles, bot/model settings, tools, MCP and other bot-related definitions. Studio is initially a small layout editor, not a full MetaModule IDE: place existing panels in a page's .tmpl layout and #SITE hierarchy. Once Studio works, use it to compose the other editors. Reuse shared primitives and normal authority boundaries.

## Non-negotiable architecture

- One AIGMos instance, normal startup: `python3 AIGMos.py`. Do not reintroduce a Coder installation profile, separate root chooser, launch marker, extra web server or specialized BOOT. The earlier commit 396fb18 made that mistake; a4ea210 removed it.
- HardCore works on microcontrollers without optional CP libraries, installer, GUI, Q, DWH, IAM/AC etc. Build selection controls optional capabilities. Preserve minimal MP and HardCore closure; no changes to KE integration.
- GUI declaration: #SITE is .tmpl data, directories are hierarchy/main pages/submenus, per-view and reusable pane composition may nest .tmpl recursively. Per layout basic structure is shared by TUI/WebEngine. Style owns free visual presentation. WebGUI is the web component/rendering layer; no duplicate layout or business engine. See GUI_ARCHITECTURE.md for exact decisions and open contract reconciliation.
- Studio first on UI side (manually authored seed .tmpl), then use it to lay out Routine/Prompt editors, then Chat Editor. Routine and Prompt save backends already have a first install slice; those services need owner verification. Tool Editor and larger MetaModule composition follow. There is no Coder-specific HTML application in the target design.
- The owner may choose totally custom StaticHTML/WebGL/JS or headless CS/REST instead of WebEngine. Standardize structure, not the appearance. Never infer access from visibility, paths, layout or module identity.
- All actions must reach actual registered CS commands, existing TER routines/events, STATE/DWH and IAM/AC where selected. A command in a routine must exist in the chosen System or User Module. Do not invent command names, silently run drafts, duplicate runner/dispatcher/permissions, or bypass authority.
- REST may emit a fixed selected event directly after a successful validated POST (no trigger required). A plain STATE write or GET must not emit. HTTP success means admission, not completion; no automatic replay or implicit rollback.
- Normal Expose panel owns start/stop, actual binds, port inventory and ordered optional autostart. Both StaticHTML and WebEngine default 80, neither automatically running in fresh config. First successful endpoint bind wins; another Expose requires a different available port, explicitly configured and persisted. Never hardcode machine IP; read config/network settings. No root runtime simply for port 80. Do not use cleartext HTTP for credentials or expose arbitrary CS/state writes.
- User Module owns its install definition. System Library import provides definitions only. `#R:system` is read-only System routine definitions, `#R` User definitions, `#P:system` and `#P` corresponding prompt definitions; prompts are text, routines arrays. `&` arrays are installed routine state only after explicit module install. Installing is not starting runners or granting access. Use existing typed STATE boundaries. System R cannot be overridden by AC. `#ROLE` singular, extensionless symbolic address; `#BOT`, `#TOOLS`, `#MCP` naming must be reconciled with existing canonical contracts and actual implementation; do not create aliases or parallel registries.
- One shared editor chat behavior, tool set and role/profile as appropriate, separate persistent routine and prompt chat histories (historical fixture uses `$Q:coder:routine:ch`, `$Q:coder:prompt:ch`). Prompt draft text and routine draft array are editable, not automatically installed or executed. Local Ollama, pinned model identities; owner preferences: long timeout, context/model controls, presence penalty 0, streaming tool mode when actually implemented. Historical fixture's current provider is nonstreaming and tool scope empty; do not misrepresent these as done.

## Code inventory at baseline (read before changing)

| Path / commit | State |
|---|---|
| `AIGMos.py`, a4ea210 | Normal CP launcher, standard onboarding and Expose panel; optional selected LIB/INSTALL, no Coder profile. |
| `system/lib/onboarding.py`, `system/library/manifest.json`, `system/library/commands/setup/commit.py` | Onboarding prompts for bundled System Library import. On YES selects #R:system/#P:system R and #R/#P RW, provisions missing user dirs; no runner creation. Existing installed roots are not automatically migrated or overwritten. |
| `system/library/commands/install.py`, command manifest/bindings in `commands/install/` | Optional CP local non-AC `install <module>`, registered only if definition mounts selected. Module's own install.json is read and checked, including command closure, prompt refs, & ownership and explicit event/runner links. Creates installed arrays and STATE record, restores TER definitions on reboot, exact retries supported, does not start runners. Separate multi-write STATE publication not crash-atomic; no uninstall/update migration or protected AC install path yet. |
| `library/metamodules/coder/install.json` | Coder's own User MetaModule install plan, two save routines only. |
| `system/library/routines/coder.json` | Two real CS save arrays, #R:system:coder.routine.save and #R:system:coder.prompt.save; install to &coder:routine.save and &coder:prompt.save; state.copy from $coder:routine:draft / $coder:prompt:draft to #R:coder.draft / #P:coder.draft; status saved. |
| `system/library/prompts/coder_routine.json`, `coder_prompt.json` | Starter System prompt texts; not automatically bound as role instructions. |
| `library/metamodules/coder/views/routine.tmpl`, `prompt.tmpl` | Declarative editor layouts; generic editor panel not registered/rendered yet. Do not claim a working WebEngine editor. |
| `system/view/engine.py` | Existing recursive row/cell parser, panel instances and project_web_layout geometry. Inter-template references/#SITE integration still open. |
| `system/library/expose/webengine.py` and WebLayoutMONO | Normal public asset transport, WebEngine/WebGUI/Style integrated source. Authenticated normal editor ingress and actual #SITE composition not complete. |
| `development/coderunner/expose.py`, `web/`, `vertical.json`, `tests/coderunner_expose.py` | Historical protected isolated fixture evidence: BOOT/AC/IAM/Q/QC/TER/REST, seven workflows, separate chat histories, direct events. Reuse pieces, do not bring back its launcher or special routes. Older naming (&R.system, #ROLES etc.) is fixture-specific and must not silently become normal namespace. |
| `tests/system/test_build.py` | BUILD.onboarding_system_library, BUILD.module_install, real_closure and Expose native checks. Owner tests pending. Earlier reported BUILD.real_closure AssertionError must be checked against actual local output; not known fixed. |

## Owner-run smoke verification (not executed by the coding bot)

From an ordinary checkout on coderunner: `python3 AIGMos.py`. First-run normal onboarding, choose bundled System Library import YES. Existing provisioned config without the library mounts needs explicit owner migration; do NOT delete config or overwrite data. In normal CS, run `test build` and `test boot` locally. Provide exact failing case/message if any.

When install is available, use `library/metamodules/coder/README.md` steps. Minimal local check:
```text
install coder
run.start coder:routine.save
run.start coder:prompt.save
set $coder:routine:draft ["get $example"]
event.emit coder:routine.save
set $coder:prompt:draft "Prompt draft"
event.emit coder:prompt.save
```
Wait for both statuses saved; `get #R:coder.draft`, `get #P:coder.draft`, `run.validate #R:coder.draft`. This is a local service check, not a WebGUI acceptance test. Check reboot preserves installed definitions and drafts with no implicit runner start. Library import alone must not create & or register runners. No cloud code execution or autonomous testing.

## Updated work order (continue from here)

1. Review actual branch head, CW contracts, current view/panel, WebEngine/DWH SiteTree and module install code. Resolve existing build closure failures first and inspect latest local test results. Preserve existing source and owner data. Do not restart architecture from 1.8 or rewrite 1.9.
2. Model/reconcile #SITE as hierarchy/basic layout of .tmpl data with existing imported #SITE/#WEB DWH contracts. Derive exact recursive include and main-page semantics from existing .tmpl, rather than inventing a second format or assuming an illustrative naming convention is locked. Update notes/contracts with UNLOCKED decision status and validate with existing CCF/CW rule set. Keep one authority only.
3. Implement bounded recursive template resolver and navigation projection shared by TUI/WebEngine, preserving panel identities, events and symbols. Use existing parser/project_web_layout, existing panel types and WebGUI primitives; test same tree/geometry, path rejection, cycles, duplicate instances and missing references. No new layout engine.
4. Implement first minimal Studio layout editor (hand-authored own .tmpl) that selects, places, reorders, sizes, configures and saves pane compositions. Layout UI on WebEngine from normal Expose; TUI equivalent as feasible. Route all mutation through authorized existing CS/STATE boundaries; do not expose write operations through unauthenticated public asset binding. Preserve draft/publish and exact owner-selected source scope.
5. Verify the two Coder save routines and use Studio to compose Routine + Prompt views, common editor panel (array vs text). Verify end-to-end from normal instance through actual selected WebEngine, authenticated direct REST event, TER, STATE/library, response projections and persistence. No Q/chat dependency for Studio or saving.
6. Build Chat Editor using Studio, shared Chat component and tools (separate persistent histories for each editor). Connect normal Q/QC/role/profile/MCP binding explicitly, validate commands and permissions. Add common real FS-MCP scope without shell/git access; select installed local model from configuration/inventory. Keep generated content drafts.
7. Tool Editor: Python snippets and editable argument/schema definitions; operator manually tests before human acceptance as a tool. Sandbox fails closed. Bubblewrap is optional UserModule/MetaModule dependency under repo-root `metamodule-dependencies/`, never System Library/HardCore. Deliver complete pinned source + license/notices/provenance/build instructions/prereqs, no binary. During operator-authorized install, use compatible installed dependency else compile bundled source and install locally; no implicit network downloads/escalation, no unsafe fallback. Missing prerequisites disables capability, not AIGMos. This remains pending.
8. Native backup panel/tool and larger MetaModule authoring after first working UI. Check existing worklist / SYSTEM_ROUTINES.md for inventory, not claims of installed commands.

## System Library source and backup

AIGMos `system/library/` is SSOT. Backup flows AIGMos -> https://github.com/Th3Hypn0tist/AIGMos-1.9-System-Library (main) only, no normal boot dependency or reverse sync. Backup commit `bec6125c981903b8d0c7dc8102162369e57754d3` recorded code baseline `3c9064c59a890aebc28c122f56ba8c35e12cfa0b`, 296 selected files (system/library and library/setups) verified by exact Git blob identity. User MetaModule package is NOT System Library backup data. Native single/all backup routine and panel remain pending; preserve explicit mapping, operator authorization, credentials outside bot/browser state and rights/notices; no secrets or unapproved third-party content. Restore separately explicitly authorized. Check provenance/S3D rights before changing publication scope.

## Workflow for next session

- Read repository, actual head and existing canonical contracts (project source supplies Canonical Contract Format 2.4.2, NodeTypes 1.15.1, Dependency Rules 3.11.0; check pinned repo versions). Do not invent a fresh data model. Latest owner decisions take precedence over earlier UNLOCKED notes; flag conflicts with locked requirements and ask owner before foundational changes.
- Use GitHub repo tools for changes on coderunner with head-aware commits, no force push, no main merge; maintain handover/worklist. No local/cloud code execution or autonomous tests by bot; owner runs on Debian. Do not claim tests pass or UI works without evidence. Do not conflate historic fixture success and current ordinary runtime.
- Keep KISS; no autonomous shell, git or source execution by **Coder bots**. Development commits here are explicitly authorized collaboration, separate from bot capabilities. No source writes/exec by unapproved generated code.
- Deliver actual coherent implementation slices and the exact local verification steps, not progress-only replies. Be clear about missing capabilities and decisions not owner-approved.

## Resolver continuation (owner verification pending)

Branch continuation beyond the documented code baseline: shared selected-map
resolver and candidate DWH SiteTree projection now live in `system/view/engine.py`.
Read the appended increment in GUI_ARCHITECTURE.md and WORKLIST.md. The next
implementation must wire this to the actual selected #SITE/#WEB producer and
normal View/WebEngine composition; no separate GUI store or standalone server.
Build Studio's seed and actual existing panel bindings on this shared path,
with explicit operator-authorized draft save and publication. Do not claim a
working Studio yet. Run locally `PYTHONPATH=. python3 tests/test_web_layout_projection.py`,
then normal `test build` and `test boot`; report exact failures. No autonomous
execution was performed.

## Local selected SITE continuation

Owner reported the shared resolver tests passing. New candidate implementation
selects ordinary CP #SITE via explicit config mount and derives navigation /
geometry from its .tmpl text. Actual local commands: site.tree, site.preview,
site.publish. Draft remains $studio:draft; the ordinary terminal can open
published or draft source via /site, with /cs return. See
library/metamodules/studio/README.md and GUI_ARCHITECTURE.md. No browser
write endpoint or full DWH producer, visual Studio editor or Coder panel
registration yet. Fix for INSTALL's forbidden HC.STATE declaration included;
no autonomous tests. Owner test build/boot and exact output required.

## Studio terminal editor continuation

Owner reported TOTAL 318 | OK 318 | ERROR 0 on prior runtime increment.
Studio now has an actual local CP keyboard-operated recursive table editor
and self-describing seed `library/metamodules/studio/site/studio.tmpl`.
Open via `/studio [path.tmpl [draft]]` in normal CS with selected #SITE.
See README.md and latest GUI_ARCHITECTURE.md increment. Owner clarified:
tables nested inside tables, no free pixel canvas or separate layout model.
BUILD.studio_layout and manual local editor acceptance are pending; no
autonomous tests by coding bot. Include-containing source not yet directly
editable (open fragment separately), actual pane selection limited to
known console/Studio factories, authenticated web projection still open.

## Shared authoring projection and selected browser renderer

`site.edit <JSON>` is an ordinary local SITE CS command with read effect:
`{"raw":"<layout ...>..."}` inspects an explicit draft; optional `action`
applies one of insert/attribute/remove/reorder/move. The result contains
the raw draft, selected node path, inspector nodes, palette, and existing
#WEB geometry/ordered placement IDs. No STATE side effect. TUI and this
command share LayoutDraft and the selected catalog. Rejected edits do not
publish or persist. Browser renderer candidate:
`library/metamodules/studio/web/renderers/layout.js` uses the existing
mountPanelLayout for editor and preview; no browser-side .tmpl parser.
It requires selected authenticated capabilities and is NOT yet mounted in
the ordinary WebEngine, whose public transport remains static. Next wire
the protected projection/action ingress (IAM/AC selection; do not extend
public HTTP to arbitrary CS). Owner: `test build` then `test all`.
No autonomous tests performed.

## Guarded authoring continuation

Current branch adds the explicit SITE registrar, site.open, site.save and
exact-source site.publish. The terminal and browser projection share
site.open. A guarded complete-tree navigation variant prevents validating
only visible children. StudioActions is the narrowly selected trusted
adapter for existing authenticated BOOT ingresses; native fixture tests
exercise actual IAM/AC, not a fake browser grant. Local launcher remains
non-AC; the first real normal protected WebEngine composition requires
selection of the existing IAM provider, canonical AC resource/lineage
and structural checks, private security persistence, and TLS configuration.
No standalone server or alternate IAM was created. Ask the owner about
the intended normal security selection if the repository does not fix it.
Owner tests: `test build`, `test auth_expose`, `test ac`, or `test all`.
No autonomous tests performed.

## 2026-12-25 owner decisions — superseding earlier work order and security gating

Read CODER_IMPLEMENTATION.json as the current implementation plan. Normal WebEngine must be usable on the LAN using the existing one-time-password/session mechanism and TLS. Final IAM/AC integration is deferred; the dedicated IAM machine is not ready. Keep existing boundaries and document AC requirements per operation; no arbitrary public CS/state write endpoint, no alternate runtime or IAM. OTP is development ingress authentication, not operation-level authorization. Reuse existing mechanisms and expose only selected actions. No public exposure.

Studio is infrastructure: recursively nested tables, shared .tmpl definitions in #SITE. Build Routine, Prompt, Tool and MCP editors before Chat Editor. Tool and MCP preceding Chat is explicitly owner-confirmed. Project owns shared Symbolic Memory; each chat owns its independent History Context. No cross-chat history inheritance, no project-memory mutation by history reset/summary, no KE dependency. Chat consumes existing resources. All five editors plus project memory must work before KE development begins. Plan thoroughly; implement minimally. Preserve prior sandbox and library constraints. Exact new symbols and bindings remain unresolved; do not invent them or change locked contracts.

Baseline c0088c463ee6ca5803b3b17ae9860ccb3f383d25: site.open/edit/save/publish and terminal Studio exist; normal browser integration is not yet complete. Owner previously reported 318/318 tests on an earlier increment only. No tests run for this documentation update. Next: inspect actual normal Expose and historical OTP implementation, wire minimal selected Studio actions into ordinary LAN WebEngine, then follow dependency order in the JSON. Owner runs local verification.


## Latest owner clarification — static WebEngine / .tmpl SITE

WebEngine is a static display of #SITE, not an editor server. #SITE is
the .tmpl tree, not a second JSON source or independent WebEngine layout.
Normal explicitly selected WebEngine now snapshots the published tree
through restricted `site.tree published` on Expose.start, using the
shared resolver. Exact logical URLs serve one generic shell; existing
SiteTree navigation and panel-layout geometry render in the browser.
No source, draft, private binding or live CS endpoint is served. Slots
without selected projection bindings show their IDs only. No editor
logic is added to WebEngine. Snapshot refresh requires Expose stop/start.
The read-only LAN preview is opt-in (`site: true`, explicit local/LAN
bind); it has no authentication or TLS, so select only non-sensitive
published layout. Never expose this port to the internet. Existing
protected normal ingress with OTP/TLS remains required before remote
editor interaction; IAM/AC final integration remains deferred. Next:
select generic panel projections and separately authenticated action
ingress, not a Studio-specific HTTP service. Owner test build/boot and
manual steps in Studio README. No autonomous tests or runtime execution.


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

## Jeeves offline role

See `development/coderunner/JEEVES.md`. The opt-in `--jeeves` authenticated local Coder fixture has a separate role, chat history and TER event/runner. `--resume` reopens a matching standalone root. No tools; no normal Studio Q/Chat admission yet. Owner tests pending.

## Current handover — 2026-12-25 (supersedes conflicting historical notes)

Branch coderunner. Last known implementation commit 75d19f72cdab5e91aae1669c3f38363fc8203aa2; new owner decision c1583f64e7e94199ba1a51f2bec80c20b44ad2bb. Verify actual HEAD. MetaModule backup main af4537450dfb1ff711a1245310855c6f4054bc14 is the prior implementation snapshot, not this documentation revision.

Owner demonstrated normal browser Jeeves chat working before the latest implementation. Latest code adds scoped prompt CRUD and one active prompt, #P:system:development, native post-inference context telemetry and offline owner alias repin. Latest changes have not been runtime-tested here. Model selection currently requires restart; this is historical behavior, not the new target. Current prompt scope is limited; standalone provider Alias Editor and general multi-prompt composition remain open.

New owner decision: q.alias identifies provider, model is independent. Same provider can serve multiple chats with distinct models. Model switch must preserve chat identity/history and not require provider repin or runtime restart. Study Unsloth for workflows only, no copied code. See JEEVES_NEXT_WORK_PACKAGE.md and latest WORKLIST.md section for ordered acceptance.

Normal AIGMos.py and existing Expose/WebEngine, selected #SITE, complete declarative MetaModule packages; every new feature also available in Jeeves. System Library RO, explicit user ownership, no expanded authority. Local Q without AC allowed; when AC active normal authorization applies. No autonomous tests or cloud code execution; owner tests locally. No new dependencies, duplicate runtime, or locked contract changes without authorization. Preserve historical notes but follow newest owner decisions. Inspect current source before claiming any implementation status.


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


## Latest handover — CS navigation and project-scoped memory tools (2026-12-26)

Next active OneShot: see the final section of [WORKLIST.md](WORKLIST.md), “Active OneShot — CS navigation and project-scoped memory tools”. Restore ls/cat semantics from 1.8 new(3).zip before repairing editor inventory. Resource-type-directed delegation, single CS parser, no new AC integration. Add read-only #TOOL ls/cat scoped to the system-bound project symbolic root, never system-wide navigation. Scope enforced by execution mechanism, not prompt. Native routine save HTTP 500 remains unresolved; inventory structural drift confirmed, exact first failure unconfirmed. Verify live HEAD and reopen reference archive. Documentation only; no implementation or tests executed in this update. Earlier outstanding work remains open unless explicitly superseded. Owner runs tests locally.

### CS navigation implementation checkpoint
See latest WORKLIST section. BASIC cat, typed navigation roots and prefix, TER read projection, library document navigation and Routine Editor inventory corrected; owner test of the reported Native routine save HTTP 500 is pending. Project-scoped #T ls/cat definitions can be created by trusted project binding through the existing ToolDispatch, with a mandatory structural gate; normal local Q project selection and role grants remain unresolved. Do not enable tools globally or manufacture the project root. Legacy layout and computed-definition navigation are not yet restored. Static checks only, no autonomous test execution.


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

### Generic chat-instance capability expansion — next implementation backlog (2026-12-26)
Owner requested functional coverage of Unsloth-style chat capabilities in the existing AIGMos architecture. See WORKLIST.md, "Chat-instance capabilities — composition-first backlog", C0–C10: shared prerequisites, dynamic admitted action menu, saved/enhanced prompts, Tools/MCP/apps/search/browser, attachments/Library, file chat, symbolic memory/skills, character/assistant/compare chat, research/image composition, exports and acceptance/backup. Owner clarification: every feature is a selectable generic Chat-instance capability, applicable to any chat via the same Chat Editor/composition. Jeeves is only the first consumer; no Jeeves dependency for other instances. Instance-local capability selection and isolated histories/bindings are acceptance criteria. Native presentation, reusable MetaModules, explicit bindings and owner admission; no copied UI, additional runtime or invented contract. Prior outstanding OneShot gates remain open. No implementation or tests in this planning commit. Owner runs runtime verification locally.

### Chat-instance increment — selected actions and export (2026-12-26)
- C1 PARTIAL: shared opt-in `<chat_actions id="actions" alias="default" export="true">` projector works with any selected Chat instance. The action list comes only from actual admitted/selected SITE projections for the same chat, linking to existing panels (settings, prompt, tool, MCP, alias, routine and context); no inferred capabilities or new tool grants. Omitting `export` disables the history export route. Local/LAN only under the existing selected SITE exposure policy; public projection has no actions panel.
- C9 PARTIAL: explicit history export reads only the selected chat's existing completed history through the existing read path; browser-local JSONL, CSV (spreadsheet formula protection), Markdown literal message blocks and escaped non-executable HTML. No new storage or dependency. PDF export is not implemented; HTML can be printed using a browser's own PDF facility, not an AIGMos PDF generator.
- Jeeves is the first opt-in package composition; no Jeeves-specific runtime code. Other instances can declare the same panel with their own selected alias. Existing installed SITE views require the normal explicit protected `install jeeves_chat site` migration; it must not overwrite local edits.
- Regression assertions cover selected route exposure, two unrelated chat aliases with independent capability sets, export opt-in, public projection denial, no history write/tool execution authority, and exact exported history snapshot. Python AST and embedded JS syntax checked; no runtime tests executed. Owner runs source validation and `test all`, then browser download checks for all four formats.
- Remaining C0 and C2–C8/C10 and full C1/C9 remain open. No new dependency or locked contract changes.

## Next session — 2026-12-26 latest owner direction
Read SYSTEM_GUI_AGREEMENTS.md and latest WORKLIST section first, then CURRENT_ARCHITECTURE, STUDIO_COMPOSITION, GUI_ARCHITECTURE, ROUTINE_COMPOSITION and SYSTEM_ROUTINES. Runtime baseline 30e6127; backup 0a542f0. Chat actions/export implemented but not runtime-accepted. Owner reported INSTALL_DEFINITION on ordinary install; explicit site migration is existing path, exact local rejection unconfirmed. Next implement Studio Chat Editor, simplify Jeeves projection, shared minimal polished Style with isolated overrides, then generic chat capabilities. No autonomous runtime tests. This handover is documentation only; canonical locked contracts unchanged.


## Active handover — legacy removal OneShot — 2026-12-27
Branch coderunner. Runtime audit baseline 6650af505a2220fc92ce8dac299c87bd6ee83d03. Audit docs checkpoint ef13ed7527baecfa81e1330de231f285f5c8406c; read actual branch HEAD before edits. Read the latest WORKLIST section and [LEGACY_REMOVAL_ONESHOT.md](LEGACY_REMOVAL_ONESHOT.md), [REGRESSION_DEPENDENCY_AUDIT.md](REGRESSION_DEPENDENCY_AUDIT.md), [CLEAR_HISTORY_AUDIT.md](CLEAR_HISTORY_AUDIT.md).
Locked owner direction: #BOT SQLite only chat persistence, Q/QC share systemprompt/tool loop, remove active QT, historical locked contracts unchanged, no new dependencies/parallel mechanisms/fallbacks. User requests implementation once audit gates close. Do not autonomously execute tests.
Verified additional development/coderunner/expose.py legacy histories; all tracked native test source paths now identified (37 system Python incl catalog and seven other Python files); some source sections/fixtures still pending. Exact CW_CORE 1.6.0 immutable bundle and three pinned blobs fetched and compared in content against project JSON; model root 101 shard references unique and all paths present, relevant Entity/Link samples recorded. This is not a full shard semantic validation. /clear source-backed proposal includes canonical history identity (not latest UI job), all pending matching Q jobs, drain and synchronous owner write. Remaining A1–A3 gates listed in OneShot; QT supersession active registry still requires source verification. No runtime edits or tests executed this checkpoint. Continue in small source batches and commit findings immediately; do not mark audit done without evidence. Then implement B1–B8 as one coherent change.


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
