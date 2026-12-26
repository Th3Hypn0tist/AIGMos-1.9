# OneShot implementation worklist — final integrated source audit
Date: 2026-12-26 | branch: coderunner | audited HEAD: 057c7605a67063bc66b2655932c62632ed90a599

**ONESHOT_READY = TRUE (bounded implementation scope below). IMPLEMENTATION = NOT_STARTED. CANONICAL_VALIDATION = NOT_EXECUTED. RUNTIME_TESTING = OWNER_ONLY / NOT_EXECUTED.**
This is the controlling executable worklist; supersedes older incomplete checkpoints and restart fallback proposals. Owner decisions in SYSTEM_GUI_AGREEMENTS.md remain authoritative. New storage/transport choices below are proposed implementation details derived from existing adapters, not new locked contracts. No runtime source was changed in this audit. Preserve all working features and current local state. No new dependencies, second parser, second queue, shadow registry, auto-run tests, automatic push from user's machine, or changes to locked artifacts. Commit coherent source changes to coderunner; AIGMos-1.9 remains SSOT. No main merge or force-push.

## 1 — Runtime admission / exact owner and mount mapping

Evidence: AIGMos.py local_chat_selection/attach_local_q/build/restore/make_site_projection; onboarding.py library_bindings; HC STATE, MountRegistry and DWHState. Current local profile selects MEM, SQLite and LIB only. $Q:<module>:ch is existing completed history, $<module>:input/model/prompt existing selection keys; no #CHAT or #ROLE mount currently. Q selects chats from interactive Expose configuration and pins role by #ROLES:system:jeeves.role; this couples runtime to BOOT incorrectly. STATE does not grant semantic ownership: DWHState separately checks selected resource structure and operation, and AC applies where enabled. Mount declarations are sealed at boot (A19-058). Runtime instantiation must create records within already selected roots, never change the mount table.

Target implementation mapping (unlocked, explicit choices; no invented primitive/adapter):
| Resource | Storage / selected adapter | Ownership and operation |
|---|---|---|
| #CHAT:<instance-id> | existing SQLite structured adapter in explicitly provisioned optional #CHAT mount (distinct chat.sqlite, subject to existing root path and samefile protections) | Q/chat owner validates one bounded declaration. Create/edit by selected owner operation via CS; list/read via scoped CS. Instance id is stable and distinct from alias and package. No generic raw set bypass of validation: use existing owner write gate/validator; if underlying generic write remains possible, treat stored input as untrusted and fail closed at every admission. |
| $Q:<id>:ch | existing basic SQLite STATE fallback (or already selected legitimate binding) | Q completed history via existing Chat history validator, publish once through CS; create only if absent. Never clear or copy by implication. Explicitly shared history selection must be admitted by owner and authorization; otherwise separate. |
| $<id>:input/model/prompt | existing basic STATE, exact selected keys | input/selection only; keep legacy values, optional defaults not overwrites. Per-job literal input must not use a mutable shared scratch slot. |
| #ROLE:system:<name>, #ROLE:<name> | selected LIB R / RW, existing JSON document storage | user-approved singular extensionless symbol. Migrate selected system role definitions from legacy .role JSON files to LIB-compatible .json definitions using owner validation, not a second registry. Legacy #ROLES:... .role accepted only through one explicit compatibility normalization to same role identity; reject collision. Keep legacy fixtures readable and no duplicate authoritative copies. RW user root separate; role validation and role digest remain Q-owned. |
| #P:system / #R:system / #T:system | existing LIB R | immutable regardless of AC. Prompt text; routine ordered array; tools structured. |
| #P / #R / #T / #MCP | existing LIB RW | bounded exact package scope (not broad #T/#MCP); user definition library. & installed runtime list remains separate. |
| #SITE:<site>:<template> | existing SQLite site.sqlite | Site owner, authored .tmpl only; existing selected tree/publication; #WEB is separate static path. |
| project scope | only exact existing declared #project:<id> mount and grants, if selected | no implicit local #project mount, no wildcard write or "all project" grant. If missing, hide/unavailable rather than fabricate. |

#CHAT SQLite and #ROLE LIB bindings are one-time selected-build provisioning/migration, not per-chat restart. Update AIGMos.py _local_config/_local_dependencies/setup_local_editors/setup_local_chat/Boot allowed mount selection and system/lib/onboarding.py library_bindings/provision_user_libraries in same increment. Keep old base and extended configurations bootable, Q-free profile free of Q-exclusive mounts/validation/imports, optional roles/chat mounts selected deliberately. Library roots must be selected safe paths, not symlinks. No live changes to config.json or provider catalog. If existing config lacks new roots, explicit administrator provisioning + boot once; every subsequent chat creation/edit in the running process is live. Maintain existing Q default requirement whenever Q selected, even without any chats (CLEAN-006). No forced startup for Q-free builds.

Runtime declaration: preserve existing chat.json field semantics (alias, root, input, role, prompt_scope, model_selection, tool_scope, mcp_scope), bind stable instance identity by selected #CHAT key, retain prompt_selection derivation and explicitly permitted history reference. New instances derive own default root/input/selection/scope from id; a different history is allowed only as explicit admitted reference, never by client-selected path. Package chat.json is an install template, not live truth. Require valid existing provider/queue profile, validated role/prompt and exact owner-selected scopes, valid history schema, no system namespace claims. All definitions/resources must be admitted at create/edit and revalidated at actual execution start. Build full candidate before publish via existing STATE/CS (one document replaces one document); reject invalid candidate with unchanged previous record/history. No new registry; use selected stored definitions and owner's detached resolution. If no schema authority supports further fields, don't invent them. Explicit import old installed chat.json plus existing selection symbols into missing #CHAT record only; compare existing records, do not overwrite, no lost history, idempotent retry. Reject partial/ambiguous migration, preserve source. Do not copy model/provider secret data to public projections.

## 2 — Q live rebind (implementation files and sequence)

1. AIGMos.py: decouple Q selection/profiles from selected_chat_modules. Provider/profile config and queue service initialized once; owner selection of installed chats instead of unique alias-to-chat dict. Restore/migrate existing records and initialize missing history only; install/Chat Editor routes use same admission. Model/prompt changes are new declaration/selection for subsequent jobs, not pending-job blockers. Do not automatically start new network exposes. Install must work without interactive BOOT catalog entry.
2. system/cm/q/chat.py, roles.py, composition.py, profiles.py: reuse role/schema validation, provider capability preflight, exact prompt and grants; acquire one detached immutable execution snapshot of instance identity, binding revision/role content+pin, actual resolved prompt text, exact selected references/scopes, target/history snapshot, model/provider profile (digest/context/weights), actor, and tool/MCP definitions when selected. Snapshot at actual execution start, not enqueue. Do not store mutable nested refs (encode/decode or existing detached values). Role update doesn't invalidate an already acquired role snapshot; live authorization remains independent. Preserve role output/tool constraints and current provider capabilities. Do not create new tool loop; unavailable capabilities remain unavailable.
3. system/cm/q/service.py, queue.py, local.py: register existing q and q.<alias> command families based on selected profiles/owner, not current instance count. q <role> <prompt> retains existing unambiguous compatibility; explicit selected instance route/target uses stable id, duplicate roles must not accidentally pick first; fail ambiguous role, not infer. Keep queue alias as routing identity, job retains stable instance+actor and exact request payload. Existing queue capacity, earliest waiting q then FIFO, active slot, cancellation and pending request id unchanged. Queue alias is fixed for that admitted request; if a live edit changes its queue alias before execution, fail stale admission safely rather than secretly move across queues or execute on wrong alias; new requests use new alias. Other changed bindings resolve at start, including already waiting requests. Remove enqueue-time model pin for chat only, preserve ordered QC current semantics. LocalQContext structural privilege must be exact per job (no union of all chats); do not broaden get/set, role/prompt scopes or model resource. Active AC uses actual actor and current command/resource grants at execution, tool action, projection and publication. Invalid/deleted/revoked binding -> existing ERROR/PendingOutcome completion and release; no provider call or fallback. No mutable scratch prompt shared across waiting turns; capture literal input separate from explicit symbol ref (ref read at execution).
4. system/cm/q/worker.py, concurrent.py: resolve job snapshot and actual provider group once under scheduler owner before reservation/provider work; if capacity unavailable do not take/lose request, ensure reserved group matches acquired profile. Preserve existing per-alias capacity and local group=local, one active slot, cancellation fence until provider future drains, no claim of provider cancellation. Keep Q_CHAT_CHANGED concurrent-history write guard, provider pin/correlation and completion reauthorization; publish only to captured history via CS, even if instance now re-bound (unless authorization revoked). No history write on denied/cancelled/invalid/late result. Metrics keyed by instance+request/profile revision and true prompt_eval_count/eval_count + active context; stale on model change, not fake counts/extra inference.
5. Existing q/qc paths and build pruning: qc.<alias> <out> <prompt1> ... uses ordered text refs and existing publication/validation; no new qt or task runner. Keep old selected structured QC, cancellation, live status and task features unchanged. Audit local_profile.py owner groups and CodeMarkup dependency declarations for any changed/new source; select explicit owner interfaces, no undeclared deps.

## 3 — CS / adapters / selected operation matrix

Legend R=exact read; N=owner navigation; W=exact set/delete with permissions; T=explicit atomic tree replace only. Capability is not permission. All exposed CS use common parser, owners and existing Outcome/CSo; optional AC check in dispatcher on actual action and structural restrictions even when AC disabled.

| adapter | R / N / W / T | limit |
|---|---|---|
| MEM | yes / yes / yes / selected atomic_tree | volatile, $ or explicitly bound #; & ordered list only |
| SQLite | yes / yes / yes / selected atomic_tree | persisted JSON; exact key and immediate children; no sharing same DB file between independently selected mounts in local profile |
| FILE | yes / selected navigation / writable explicit bound documents / no | only explicitly declared document path; never general filesystem or recursive write |
| LIB R | yes / yes / no / no | .json documents, colon directories, dot member paths, optional text-only; system roots read-only |
| LIB RW | yes / yes / exact validated write/delete / no | selected user directory only, no tree replacement, no arbitrary path |
| PSQL | yes / bounded flat inventory / only writable configured flag / no | flat mount item, no colon subhierarchy semantics; not selected in current ordinary local launcher |
| PSQL_CW | specialized revision/entity/property/list/apply only | no generic storage/CRUD claim; preserve KE boundaries, not local OneShot dependency |
| provider/auth | specialized owner operations | no generic STATE interface inferred |

STATE._route longest colon-boundary mount, # requires selected structured mount, $/& basic fallback only where no declaration, nested unbound never silently falls back. DWH read/write/delete declarations distinct; filter navigation children separately. DWH project scope exact root and same mount (reject nested mount), no selection means deny. replace_tree only selected atomic_tree profile and reject nested mounts. No adapter method existence as authorization. STATE is not public; installer internals use established owner boundary, new UI only uses CS. File-level: system/hc/state/engine.py, system/cm/dwh/state.py, system/lib/{mount_registry,adapter_registry,symbol_syntax}.py, system/library/adapters/{mem,sqlite,file,lib,psql,psql_cw}.py preserve routing; change only verified defects. system/library/commands/basic.py and basic/bindings.json plus existing ls/cat/cp/add/set/delete/run handlers: ls root includes selected > inventory where available; ls #/$/&/typed reference immediate children; prefix* explicit owner enumeration; cat exact typed read; cp exact authorized source read and destination write, state.copy compatibility delegates cp; add existing numeric-key dict/list semantics, never recursive rm; delete exact only; run &routine once and existing nested CS validation; event.emit through TER. ! @ % > via owning TER/Expose; | only where existing View owner selected, no invented layout CS. Fix help/binding declarations if inconsistent; never mechanically restore all 1.8 commands. Error hard fail once, no fabricated success or alternate result envelope. Maintain protected config and system libraries.

## 4 — Studio / MetaModule / GUI boundaries

Source-confirmed defects: SiteProjection gets static alias-indexed chats filtered by root at construction; _submit_cs rejects pending, model_select and prompt edit reject pending, jobs/metrics only alias keyed. project() creates some routes before exposure/selection checks so route existence is not proof of admitted projector; _select operation prefixes are broader than actual read/write dispatch; _cs_response and discovery response single slots must not cross actor/request. DefinitionProjection has fixed mode/target and private local authoring; alias/role/chat modes not admitted; its web.json validation demands existing panel and does not authorize merely by DOM. Installer _view_selection already checks explicit installed closure/cycles/size; install <module> site restricts migration to additive views with identical non-view fields and refuses changed components, true local edits; no crash-atomic claim. WebEngine public_assets accepts explicit route bytes, not file path, reserves /lib/ and /style/; no package override loader today.

6. system/library/commands/install.py + bindings/module manifest and AIGMos.py make_definition_projection: extend existing explicit selected installer migration, not separate installer. Install alias_editor, role_editor, chat_editor as standalone components; new manifests v2, .tmpl, selected web.json/action routines following existing schema. Studio install.json includes existing 6 + alias, role, chat = 9 components; install components before composing. Stage candidate records, validate full _view_selection, resolver/includes/TER, permissions, known previous package snapshots, migration old+new published paths and destination conflicts. Require explicit migration for component/route changes (extend current owner migration mode; not ordinary reinstall). Preserve local edited views, definitions, histories and runtime settings; if user-modified template conflicts, fail and leave prior intact, report manual merge. Add only owned missing data. Existing rollback for ordinary errors, no claim of transaction across adapter writes/crash. No route deletion until replacement admitted; retain compatibility for old Jeeves installs during transition. Restore installed closure on next boot.
7. library/metamodules/{studio,layout_editor,routine_editor,prompt_editor,tool_editor,mcp_editor,alias_editor,symbolic_memory,role_editor,chat_editor,jeeves_chat}/: separate responsibility. Reuse shared definition_editor.js existing commands/routine parsing and argument widgets. Layout Editor only .tmpl export, selected site tree / lint / preview existing flow; Routine Editor one CS per line .cs, system RO and user RW; Prompt Editor text; Tool Editor #T schema and explicit manual review, existing tool.save; MCP Editor #MCP selected definition and existing discover/save; Role Editor #ROLE role schema and grants; Alias Editor existing selected profiles/model selection/ModelFile inventory; Symbolic Memory exact selected scopes only; Chat Editor instance definition and explicit references to other resources, no duplicate editor or persistence. Studio composes independent editor views; no copied implementations. Add web.json for alias where required; role/chat definitions use actual owner validators, not raw arbitrary set. MetaModule routines remain visible via selected Routine Editor; use existing CS operations (cp/run/etc.), add narrowly scoped owner command only where no existing semantic admission operation is available, declare in selected registry rather than client arbitrary command heads. No new general action framework. Keep Jeeves index as selected chat + SymbolViewer and compact context/settings/actions, structural editing moves to Studio when replacement functional. Default Studio in System Library, protected removal.
8. system/library/expose/site_projection.py, definition_projection.py, webengine.py, rest.py/rest_http_cp.py and AIGMos.py: project current admitted instance definitions per selected SITE, not frozen alias dict; stable instance identity and request IDs for pending/history/status/metrics; remove pending rejection for enqueue and validated edits, reflect queue capacity and genuine errors. Don't create dynamic arbitrary REST routes: reuse fixed selected panel operations and existing CS/owner dispatch. Register route only after all selection/visibility/panel checks pass, exact allowed read/write operation per kind and selected resource. Stale route identity must fail, not silently point to a different instance; bind route to site/panel/instance (generation or immutable stable identity, no arbitrary path). For already open viewers, refresh authorized symbol/selection on current projection when needed without Expose restart; validate request's selected scope and current actor at every actual action/read, UI state is not authority. Arbitrary CS only deliberately selected trusted operator CS panel boundary, never ordinary public chat or editor route. Preserve LAN/HTTPS sharing and request safety; no secret/identity caching or global response slots crossing actors. No new AC implementation: AC-enabled host must use real existing boundary, AC-free local operator restrictions remain, public/remote mutation denied where no selected authentication+authorization path exists.
9. WebEngine owns .tmpl/SiteTree/navigation, projector selection and binding of user intent to owner action; DWH defines data/action references; actual executor CS/domain enforces. WebGUI only concept-free DOM/primitives/lifecycle with one public webgui.js; no chat/Q/Studio state, action semantics or authorization. Style only semantic tokens, default dark/light, shared .wg-* and .we-* presentation. Review actual WebLayoutMONO contracts 00/01/02/03 and WebEngine 07/12/14/15. Clean default in Style/{tokens/base.css,themes/dark.css,themes/light.css,webgui.css,webengine.css}, no branded hardcoding. Single breadcrumb, immediate children only, no redundant sidebar on leaf, composer-adjacent actions, meaningful compact controls, accessible focus and long text overflow, responsive collapse based on layout (not arbitrary domain cells). Context meter actual counters and per-instance data, auto refresh completed symbol, no hidden duplicate state. Layout geometry from .tmpl/view engine (system/view/engine.py), not CSS semantics.
10. Optional style override (implementation choice): trusted installed package may select one bounded local CSS asset, e.g. package style/style.css -> explicit /module-style/<module>.css route in existing public_assets map (not /style/ shared root, not client path). Validate installed package ownership, regular non-symlink file incl parents, bounded bytes, fixed MIME, no path traversal; use existing validate_public_assets and collision checks. Only load in the selected SITE document; composed components use host-owned wrapper scope, not global selector overrides. For untrusted/editor-supplied customization, permit only typed semantic token values scoped to wrapper; don't process arbitrary CSS as safe by regex. Optional missing override falls back to default; no shared stylesheet mutation, no CSS/JS behavior/access authority, no secrets. Trusted CSS ships as package asset, no arbitrary external imports or URLs; if isolation cannot be guaranteed in composed page, reject override rather than apply globally. Keep static #WEB flow separate. Reuse existing Style theme contract (per-instance link lifecycle) where applicable.

## 5 — Canonical cross-check (source evidence, not formal validation)

Actual Model/model.cw: AIGMOS19_CW_MODEL v0.6.10, format_version 2.1, UNLOCKED; immutable ref git-blob:Th3Hypn0tist/CW/spec_sets/CW_CORE_v1.6.0.json@3b712798e8a21a15c4981119188f340a335334b7. Fetched exact pin and its three git blobs:
- CCF 2.6.0 e6bc90a1d06542862296ff46ec3c8dc4dacb6fa0
- NodeTypes 1.19.0 773db9e7bb1cfb2a9cadfe02741d077b18817e38
- Dependency Rules 4.4.0 70524fa9c7e3c23fd0650dd0a5a317208b7e06a6
Bundle is immutable but UNLOCKED opt-in candidate; not automatically current/latest. CCF pinned 2.6.0 declares version compatibility must be verified, no precedence guessing; NodeTypes 1.19.0 and DR 4.4.0 have changed authority/structure and target-agnostic CodeMarkup, not simple substitutes for older files. Repository Model/README.md explicitly says older project files do not replace pin. Session files independently reviewed for relevant version/identity/provenance/readiness/ownership rules:
- CCF 2.4.2 SHA256 4fa11d24f7908deca63041cc8e69cfde57430f602f35d120218c0afc2e48a897
- NT 1.15.1 SHA256 7ec8d337674f01b41fe3534d008904c8842e55bf8e0912e4c8933a1a44c84696
- DR 3.11.0 SHA256 6a8ccd8fc1a1272f864f6e6503feff6f1adde61e9a80401dca39f433a90fb6ec
Relevant common principles: one active identity, explicit semantic property+link endpoints and distinct required links, pinned interpretation/provenance, do not infer from layout/file/prose, unresolved vs invalid separate, READY not implementation correspondence. Do not repin, mix version authorities or lock artifacts. No claim that format 2.1 compatibility or full dependency closure/readiness is validated.

| Existing Model/CTRCT shard (UNLOCKED source-traced requirement evidence) | Implementation consequence |
|---|---|
| Q/OPTIONAL_Q_BOOT CLEAN-006 | configured default and Q owner validation at BOOT whenever Q included; absent Q build no Q config/code |
| STORAGE/MOUNT_BINDINGS A19-058 | selected static mounts, no restart per record; explicit one-time provisioning only |
| SYSTEM/DATA_OWNER_ISOLATION CLEAN-002 | Q semantic owner of profiles/queue/tasks/history, STATE storage; GUI not owner |
| HARDCORE/STATE_ACCESS A19-007 | CS general STATE I/O; no direct UI/API adapter access |
| SECURITY/AC_CS_CHOKEPOINT A19-012/072 | optional compiled AC, independent restrictions, same CS authority |
| REST/REST_SECURITY_AND_SELECTION A19-037/038 | deterministic selected mapping, no arbitrary body command selector, optional structured profile |
| CS/CSO_TRANSPORT CSO-06 | status preserved in transport; common Outcome |
| TER/RELOAD_ATOMICITY A19-059/060 | precedent for acquired snapshot and reject invalid candidate; TER reload itself unchanged, no Q file watching |
| WebEngine 07/12/14/15 and WebGUI/Style contracts | DWH action/identity declaration, domain authorization, presentation-only, immutable public projections, no invented fallback |
Only source-level requirement comparison; full canonical correspondence and validator pass are a later explicit owner verification, not a prerequisite to code within these constraints. No changes to Model/model.cw, its shards, CW specs, KE integration or historical pinned bundles. If source change demands new canonical semantics beyond approved runtime admission, stop that specific part; record gap instead of silently inventing/locking it.

## 6 — Acceptance, recovery, delivery
Author/update tests using existing test modules only; DO NOT RUN tests, app, linter execution, provider inference, browser, or live harness autonomously. Owner runs locally. Extend tests/system/test_{q_composition,q_profiles,q_queue,qc_service,chat,concurrent,cancel,cs,adapters,sqlite,dwh,boot,security_composition,rest,auth_expose,panel,system1,build}.py where appropriate (inspect existing tests before edits), existing WebEngine tests/site-tree*.test.js, WebGUI tests/theme.test.js. No weakening old assertions; fixtures may migrate legacy role spelling through explicit compat. Manual acceptance:
- Q selected without chat/expose; valid default required; Q-free build no Q dependency. Existing instance migration preserves $Q:jeeves_chat:ch and model/prompt selection; repeated install safe. Create jeeves2 while job A active; visible new viewer without restart, explicit shared symbol displays A on completion while isolated symbol never does; send B same alias while A active -> queued, one provider active; repeated multiline inputs retain exact text; capacity failure clean. Modify role/prompt/model during A, B starts with latest valid snapshot, A uses old and publishes captured target. Queue alias rebind while waiting rejects stale request rather than wrong queue; new submission uses new alias. Revoke active authorization/control, delete candidate, invalid scope/profile, model digest mismatch, stale route, cancellation, late response, conflicting history write -> no unauthorized publication, no wrong slot release. Distinct status/metrics per instance/job; context meter stale then fresh; no reset on model swap.
- Adapter R/RW, root/list/prefix/colons, exact cat/cp/add/delete, no traversal/symlink/unselected child or system mutation, no cross-scope tool/project access, same CS error semantics. No broadening of selected route/actor, no direct filesystem from client. Ordinary install rollback upon invalid component/locally edited source, explicit Studio closure 9 components with each editor standalone and replacement before pruning; historical native routines + nested run + event emit unchanged.
- UI: Jeeves simple chat + SymbolViewer, multi-instance queue and real context values; Studio role/chat/alias binding edits, all editors share same mechanisms, .tmpl export and navigation, style scoped to SITE/component not unrelated sites, selected assets only. Preserve local-only/LAN/private safeguards and no unauthorized remote CS. No new deps. Source build metadata consistent, protected configs and KE unchanged.
- Completion: inspect git diff stat and changed source ownership, update HANDOVER/ONESHOT_IMPLEMENTATION with exact implementation commit, unresolved items/manual test commands and truthful NOT_EXECUTED status. Commit to coderunner, not main. One-way backup only changed complete MetaModule directories incl exact source commit/blob identity to Th3Hypn0tist/AIGMos-metamodules; never use backup at runtime. Owner manual validation remains required before claiming fully verified. Stop only for genuine unresolved structural conflict, continue independent work. Prior owner 320 OK is historical and not current verification.

---

## Historical protocol (superseded where conflicting)

# AIGMos — Final OneShot Implementation Protocol

## Source of truth
REPOSITORY = Th3Hypn0tist/AIGMos-1.9
BRANCH = coderunner
LAST_KNOWN_IMPLEMENTATION_COMMIT = 2ae8efd049581c78377112fe7a8a28b1afb4a6dd
BACKUP_REPOSITORY = Th3Hypn0tist/AIGMos-metamodules

Read current HEAD, HANDOVER.md, WORKLIST.md, ONESHOT_IMPLEMENTATION.md, GUI_ARCHITECTURE.md, ROUTINE_COMPOSITION.md, STUDIO_COMPOSITION.md in development/coderunner and root AGENTS.md. Latest explicit owner decisions override historical documentation. Inspect implementation; documentation is not proof.

## Execution
MODE = ONESHOT
PRIMARY_TASK = IMPLEMENTATION
ARCHITECTURE_REDESIGN = FORBIDDEN
NEW_DEPENDENCIES = FORBIDDEN
AUTONOMOUS_TEST_EXECUTION = FORBIDDEN
INTERMEDIATE_REPORTS = DISABLED
COMMIT = AUTHORIZED
FORCE_PUSH = FORBIDDEN
MAIN_MERGE = FORBIDDEN

Use remaining budget for implementation, not repeated planning. Batch source reads and related modifications. Prefer coherent atomic commits. Stop for clarification only for genuine structural blockers; continue independent work. Preserve working implementations.

## Invariants
CS is the common execution interface. Commands delegate to resource owners. CLI/TUI/WebEngine share parser semantics. Routines compose existing CS, one command per .cs line, including subroutines. .tmpl defines presentation/composition. #SITE interactive site, #WEB static, $ KV, # hierarchical symbols, & routines. MetaModules compose capabilities. Editors and projectors do not own independent persistence. System Library RO. No new editor authorization layer; never bypass active AccessCore. Secure by limitations.

## Priority 0 — Preserve current implementation
Inspect shared browser definition editor, ordered command bindings, native routine CRUD, typed navigation, project-scoped memory tools, shared chat submission, generic SITE navigation, Studio composition. Correct concrete defects. Manifest existence is not completion.

## Priority 1 — Canonical navigation
All editors use shared ls/cat:
- ls: primitive inventory
- ls # / $ / &: respective inventories
- ls #P: immediate children
- ls $foo*: prefix selection
- ls ! / @ / % / > / |: trigger/event/runner/expose/layout inventories through owners
- cat <resource>: typed inspection through owner
Colon hierarchy, dot-separated names. Stored JSON documents are not directories. No editor-specific directory walkers. Consult 1.8 reference for exact legacy semantics; do not invent missing behavior. Complete #T hierarchy using existing tool ownership.

## Priority 2 — Declarative editor operations
Enumerate via ls, inspect via cat, display editable representation, store input through existing state, invoke operation routine, validate through resource owner, display outcome, refresh projection. Move resource semantics, validation, persistence and execution out of browser-specific code into existing CS/routines and .tmpl composition. Generic browser presentation only. Editor action routines visible in Routine Editor subject to ownership/mutability. Use run, cp, ls, cat and existing resource operations. No second action framework.

## Priority 3 — Routine Editor
Actual inventory: native, installed MetaModule, System Library, editor action routines and nested compositions. Show ownership/RO and full ordered CS sequence. Preserve dotted names. User-owned CRUD through existing CS. Immutable system routines remain RO.

## Priority 4 — Prompt Editor and QC
Edit #P only; no parallel registry or orchestration. qc.<alias> <output> <prompt1> ... <promptN>. First argument output, all subsequent arguments ordered prompt composition regardless of #/$.
Example: qc.coder #project:output #P:system:command:module-def $tasks:make_command $task:command-def
Use existing Q/QC backend; no invented argument categories.

## Priority 5 — Tool and MCP Editors
Shared definition editor: hierarchical #T selection, existing command selection, ordered argument definitions, dynamic argument count, bindings, generated CS preview, existing input/output and resource scope contracts, CS validation/persistence. Tools bind existing capabilities. MCP uses existing adapter and definitions; discovery explicit; no implicit grants, automatic execution or authority expansion.

## Priority 6 — Project-scoped symbolic memory
Integrate existing project-relative ls/cat tools into normal local Q. Trusted runtime selects root, e.g. #project:coder. Tool ls -> ls #project:coder; ls tasks -> ls #project:coder:tasks; cat tasks:current -> cat #project:coder:tasks:current.
Model cannot supply/change root or escape via absolute references. Read-only, existing ToolDispatch admission, structural scope independent of AC activation, active AC enforced. No parallel memory store or commands. If project/chat binding is undefined, report blocker rather than invent registry; continue independent work.

## Priority 7 — Chat, ChatRole, Alias
Chat owns ChatRole/history. #CHAT owner-directed address subject to existing contracts; no speculative migration. Role Editor edits ChatRole, Alias Editor edits model bindings, SymbolViewer displays bound history, CS Panel submits commands. Default input q <role> <prompt>; explicit run <command> follows existing CS semantics. No chat-specific parser. Alias changes preserve history. Provider and profile separate. Context meter uses actual provider token accounting, no extra inference or character estimates.

## Priority 8 — Studio
Composed MetaModule; independent Layout, Routine, Prompt, Alias, Tool, MCP, Symbolic Memory, Role editors, chat composition controls, SymbolViewer, CS Panel. No duplicate implementations. Layout Editor exports .tmpl only. Existing install/publication; no silent overwrite of installed user definitions.

## Priority 9 — Jeeves
Normal composition, no special runtime. LEFT projects/chats; CENTER Context Meter, SymbolViewer, CS Panel; RIGHT active chat model settings. Independently collapsible sides; center expands. Independent history scrolling, compact input, readable model selection, context/output limits, shared history, generic breadcrumb and immediate-child SITE navigation. Fix generic geometry at owner, not Jeeves-specific CSS.

## Tests
Test.owner = Contract.owner
Test.requirement ∈ Contract.requirements
Test.fixture ∈ SupportedInstances
Jeeves/Studio are fixtures, not personalized generic requirements. Correct invalid ownership, obsolete assertions, masking, implementation coupling. Add regression coverage in existing framework. Never weaken valid assertions. Owner executes runtime tests locally; do not run suite.

## Exclusions
External AIGMos MCP server, Unsloth delegation/#UNSLOTH, OSC trace, new AC architecture, persistence engines, parsers, editor frameworks, dependencies, unrelated refactoring.

## Completion
Inspect complete diff; static syntax/definition consistency, manifests/bindings vs implementation, duplicates, authority expansion, locked contracts. Update WORKLIST.md and HANDOVER.md with actual status: IMPLEMENTED / PARTIAL / BLOCKED / NOT_STARTED / OWNER_VERIFICATION_REQUIRED. No runtime verified claim without owner verification. Commit to coderunner using current HEAD as expected parent; no force. If MetaModule definitions change, synchronize complete changed package directories to backup repository with exact source commit/blob provenance. AIGMos-1.9 remains SSOT; backup not runtime dependency.

## Final report
Commit SHA, implemented functionality, incomplete functionality, blockers, decisions without explicit owner guidance, backup status, owner verification instructions. No new plan instead of code. No claims of uncommitted work.

START IMPLEMENTATION IMMEDIATELY.
