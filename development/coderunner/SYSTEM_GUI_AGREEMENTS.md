## Final audit notes — implementation choices, not new locked contracts (2026-12-26)

Four preparation gates completed at source level, see [FINAL_ONESHOT.md](FINAL_ONESHOT.md) for precise file mapping and acceptance. Audited HEAD 057c7605a67063bc66b2655932c62632ed90a599. The current local launcher has no #CHAT/#ROLE mount; it uses $Q:<module>:ch and #ROLES:system:*.role. Proposed migration provisions optional #CHAT via existing SQLite and #ROLE via existing LIB (separate R/RW roots), preserving existing history/selection and normalizing old references through one owner. A one-time administrator configuration migration is distinct from live instance creation: mount/adapter selection stays BOOT-only; chat definitions are mutable runtime records inside selected roots. Queue alias is routing for a request; changed alias while waiting must reject stale routing, never silently move queues, whereas other bindings resolve at execution start. Literal request text must not be overwritten by shared scratch symbols. No new queue, registry, adapter, parser or authorization layer.

SiteProjection currently rejects pending chat sends/model edits and captures static chats by alias; some routes are created before actual visibility checks. Fix in existing selected projection and owner admission; per-instance+request identity and live auth are mandatory. Existing install migration rejects changed component sets; explicit staged migration through installer with rollback and local-edit refusal is required. Scoped package style asset uses existing public asset byte-map (proposed /module-style/<module>.css), selected trusted source only; default remains shared, no untrusted CSS/global overrides. Exact canonical pin CW_CORE 1.6.0 resolved, session older specs checked independently, no repin or locked contract changes. Formal validation and runtime tests not executed.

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

---

# System and GUI composition agreements — 2026-12-26
Status: owner-directed development agreements; not locked CCF amendments or proof of implementation.
## System definition
AIGMos is contract-driven, symbolic, declarative and composition-first. One capability/owner/canonical operation. CCF, CW node types and dependency rules govern implementation; conflicts require explicit resolution. UP foundational, UB universal primitives, UM domain compositions. Symbols are typed owner-resolved references, not physical paths. $ STATE; # library/mount; & executable routine; ! trigger; @ event; % runner; | layout; > expose. Verify exact grammar and operation matrix against source/contracts. #R routine definitions, #P prompts, #T tools, #MCP integration definitions, #ROLE roles, #SITE structured .tmpl, #WEB static; #R.system read-only. #CHAT ownership/mapping remains to verify. No invented namespaces.
CS is shared typed dispatch, not OS shell. Use cp src dst, run command as-is, run &routine once, event.emit; audit ls/cat/get/set/add/delete and lifecycle operations by symbol and owner. No duplicate parser, state.copy or generic CRUD assumptions. Native .cs one command per line, ordered, nested routines, one-shot; library definition distinct from admitted executable. Trigger → Event → Runner → Routine → CS; runner owns lifecycle, repeated execution through explicit bindings, no autonomous routine loops. Verify TER exact semantics. STATE data ownership/persistence explicit; DWH exact admission and navigation separate from IAM identity and AC authorization. Local Q AC-free only where supported; AC active means normal authorization. No frontend or prompt authority.
Q conversational; QC compositional, ordered prompt parts and explicit output (verify exact command grammar); provider/model/profile/alias distinct; model switch preserves history. Role/prompt/tool/MCP/memory bindings explicit and independently scoped. Tool discovery/authoring does not grant execution. TOOL bot-facing, CS works directly. No duplicate inference, storage, event bus or runner. MetaModule owns declarative definitions, uses existing runtime; installation explicit, local changes protected, migration explicit. System Library originals protected. Expose target/mode explicit, no automatic network sharing.
## Chat and Studio
Chat capabilities belong to generic chat instances, not Jeeves or Studio. Chat Editor is independent MetaModule composed by Studio; binds identity/history, role, model alias/profile, prompts, tools, MCP, routines/events/runners, memory and optional operator capabilities. Reuse existing editors, do not duplicate ownership. Jeeves is a selected chat projection plus generic SymbolViewer for history; existing CS composer, navigation, context and runtime controls are reusable selected components, not separate chat runtime. Remove structural editor routes from Jeeves only after Studio replacements work. Layout Editor owns .tmpl composition; Chat Editor owns binding authoring, not layout. Preserve history and existing role. Unsloth parity backlog applies to every chat, not Jeeves-specific code.
## GUI definition
STRUCTURE=SITE/.tmpl; COMPOSITION=MetaModule; COMPONENTS=WebGUI; PRESENTATION=Style; RENDERING=WebEngine; BEHAVIOUR=AIGMos.
Default style required, extremely minimal, neutral, complete and polished. System fonts, consistent spacing (4/8/12/16/24/32), restrained borders, clear hierarchy, compact controls, accessible focus and contrast. Reference palette #111318/#181B21/#20242C/#2D323C/#E6E8EC/#969DA8/#7DA2CE; reference only, not immutable. Body 14–15px, code 13px, long text line height 1.5–1.65. Optional MetaModule style override, isolated to instance, fallback default; colors, typography, spacing, appearance, responsive presentation and effects allowed; no behaviour, authority, semantic binding or global side effects. Exact format/loading mechanism requires source audit. No duplicate renderer/component or external dependencies.
Fix shared overflow, wrapping, responsive layout, duplicate navigation, pane collapse, menu and control states. Chat reference: compact header with model/context/status, navigation, centered history (760–900px reference), CS composer with bound actions, optional runtime settings. No fake controls or measured-looking estimates. Reference widths 1920/1440/1024/768/390; operator visual acceptance required. Layout reference not mandatory for all chats.
## Development and acceptance
Reuse primitive → binding → routine → TER → MetaModule → extend correct owner → approved new primitive. KISS, no locked contract changes, no new dependencies, no authorization bypass. Source/syntax/contract validation distinct from runtime tests; operator runs runtime tests locally. Tests by contract owner, preserve valid assertions. Report actual failures and gaps. SSOT AIGMos-1.9; one-way complete changed package backup with exact commit/blob identities, not runtime dependency.
