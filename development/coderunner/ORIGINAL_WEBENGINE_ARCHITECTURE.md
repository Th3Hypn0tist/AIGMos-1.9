# Original WebEngine / Panel / REST architecture — owner reaffirmation (2026-12-28)

Status: owner-confirmed development architecture; not a new CW lock and not evidence of implementation compliance. AIGMos-1.9 is SSOT. This clarification supersedes conflicting development implementation notes, not locked canonical contracts. Audit baseline: coderunner 16550594452027525caef377ead1a515d05b09e0.

## Ownership and dependencies

- **WebEngine = #SITE + STATE projection.** #SITE is essentially a complete declarative .tmpl: layout, panel selection, placement and symbolic bindings to actions. It cannot itself execute business logic. WebEngine hosts and renders the selected composition and projects state, not application-specific backend behavior.
- **Panel = frontend component hosted by WebEngine.** Panels use WebGUI for reusable UI primitives and Style for presentation. Panels know the common REST protocol and their declared bindings. A panel may implement sophisticated local interaction/rendering, including a node editor, graph interaction, drag/rewire, zoom, layout and validation. Neither WebEngine nor WebGUI knows individual MetaModule semantics.
- **REST = existing canonical Expose.** Same REST logic for every panel, including the node editor. No panel-specific HTTP backend, alternate action dispatcher, arbitrary CS proxy or new endpoint framework. HC.EXPOSE owns transport lifecycle. REST is a selectable Expose implementation, not the owner of generic HTTP infrastructure.
- **Expose management = MetaModule.** Own routines, bindings and panels using existing expose.start/stop/status and setup primitives. Distinguish the Expose management composition from HC.EXPOSE and REST transport.
- **MetaModules = application compositions.** Each owns its declared routines, expressions, event/runner bindings, prompts and other definitions. Studio composes reusable editor MetaModules; Jeeves uses the same components. Shared definitions belong in System Library. INSTALL uses existing owners and validation; no second runtime or registry.
- **STATE, CS, EXP and TER** retain existing authority, effect, persistence and execution contracts. UI bindings never confer authority. Everything application-specific terminates in existing routines and expressions; do not implement a parallel application backend in JavaScript or Python handlers.

## Canonical communication

Panel → REST Expose → existing CS/STATE/EXP/TER boundaries.

GET /rest/<path> maps to ?REST:<path> and evaluates the existing restricted expression mechanism. POST in # mode writes validated JSON to #REST:<path>; an explicitly trusted configured event may be emitted after write, then an optional response expression evaluated. $ mode is GET-only. Follow REST_GET A19-032/033, REST_MODES A19-034/035/036, REST_SECURITY_AND_SELECTION A19-037/038 and REST Direct Event Delta REST-DIRECT-001..003. No payload-selected command/event, arbitrary parser proxy or implicit grants. Preserve authentication and admission boundaries. HTTP success refers to write/event admission, not routine completion.

EXP is restricted read/compute/result; current implementation accepts one CS line with required payload. Do not extend its permitted effects without contract review. Routine is ordered CS OneShot with existing nested calls and dispatch. A new panel must not require changes in REST, WebEngine or Hardcore merely to support its application semantics. Use existing symbolic operations rather than inventing new CS commands.

## Shared GUI and symbol projection

- # hierarchical tree; $ flat named list; & zero-based unnamed array with native removal/reindexing. RO Viewer and RW Editor are the same projection with different admitted capabilities. Navigation left, clickable breadcrumbs top, selected content right. SVG folder and DNA-infinity symbol icons.
- Common projection is not a data owner. Systemprompt, Routine, Alias, MCP, Tool and other specialized editors are compositions of shared mechanism. Keep validation and authority boundaries.
- One reusable modular WebGUI popup mechanism; panel/#SITE bindings declare which content/action is selected, while backend routines implement actions. No navigation away from the chat when opening settings or editors. CS prompter has direct action buttons, no idle Context button. System prompts select a symbol list via # tree or $ named list.
- Shared error reporting collects backend and browser/JS errors; preserve redaction and provide copy/save action through shared popup.
- Chat owns stream preferences in #BOT chat settings. Real QC stream and actual TER CS trace are separate from model history. Display actual thinking, tool requests/calls/results and command streams, with configurable live display and auto-collapse; manual expand/collapse. User message appears immediately on send. Keep diagnostic material outside inference history; keep history compact: timestamp, >Q< prompt, >A< answer, role as separate prompt component. Preserve stored user data.

## Routine Editor / FlowChart

One reusable Routine Editor using previously agreed FlowChart nodes and shared graph interaction mechanism; audit earlier specifications, existing implementation and canonical rulesets before adding anything. Nodes and links project actual CS, routine calls, symbolic bindings and deterministic dispatch; no separate executable graph format or graph runtime. Preserve canonical node/link semantics and ownership. Visual metadata storage and exact round-trip mapping must be verified, not invented.

Earlier design vocabulary to locate and verify: General/Flow/State families, Terminal/Process/Decision, FloatingNode, typed IO anchors, Link and stable anchor/link identity; State emitter, explicit decision route; shared resolver with cardinality, capacity, direction, relationship and bind points; EditorAddMenu (0=no operation, 1=automatic, 2+=menu). These are discussion-derived audit leads, not independently verified implementation contracts. EXP uses the same editing mechanism subject to existing restricted effects.

When opening Jeeves' own editor, start at the actual active BOT routine binding, not a generic library list. Recursively expose reachable routines/subroutines, command order, declared dispatch branches, symbol/prompt/tool/MCP bindings and ownership. Distinguish dynamic/unresolved bindings and possible branches from actual execution; RO definitions only view. Map actual TER trace/errors to corresponding invocation/node; never infer execution from model text. Same component for Expose, Studio and other MetaModules with different root contexts. Opening the editor must not execute routines.

## Correction worklist — pending, one-shot integration

- [ ] Inventory canonical contracts, source dependencies, installed definitions and package manifests; compare actual behavior, not filenames alone.
- [ ] Restore normal selectable REST Expose through existing configuration/build selection. Audit public HTTP consolidation rest_http_cp.py at 1655059; REST must not become owner of unrelated public transport infrastructure.
- [ ] Map every SITE/definition projection read/write/action to existing CS/EXP/STATE/TER and package-owned definitions. Remove replaced handlers/routes and redundant mechanisms completely. Preserve validation, AC and user data. No arbitrary command payload proxy.
- [ ] Audit Expose management packaging, INSTALL expression support and all view-only MetaModules; identify missing routine/event/runner bindings vs empty manifests.
- [ ] Audit BOOT: canonical boot.cs (not init.cs; A19-066), existing test all, Expose activation order, local result presentation including one-time invitation password. Do not persist/publish secrets; preserve hard-fail and AC boundaries. AC startup authority changes require explicit review. Source findings: Boot _initialize executes CS script before Expose.start(), while start_service requires active; successful CSo is lost, ConsoleSession created after boot.start; existing expose.start >jeeves_chat lan returns OTP + expires_seconds 600. Normal Expose selection currently accepts static/webengine only. EXP library implemented Expressions, local register must select it; verify. User may explicitly place test all in boot.cs; not autonomous testing.
- [ ] Audit Jeeves active routine closure, persisted legacy references and owner-authorized deletion. Never recreate missing legacy helper symbols or delete by suffix. Audit MCP and #T separately using their own routine stages. Resolve Systemprompt symbols through existing mechanism before inference for both Q/QC. NO_RUNTIME_TOOLS model response is not root-cause evidence; use actual request tool list, invocations and trace.
- [ ] Verify shared symbol projection and FlowChart implementation, dependency closure, regression fixtures and build pruning. No autonomous testing; owner runs acceptance. Back up changed complete MetaModule packages one-way in AIGMos-metamodules with exact source commit/blob provenance; backup not a runtime dependency.

## Source findings and unresolved evidence

REST core and CS primitives exist; normal standalone REST selection and boot output/order need correction. SITE custom callback dispatch diverges: site_projection.py _select read/write, definition_projection.py similar; execute route raw HTTP CS body needs removal or replacement through existing authenticated CS Expose without widening authority. Expose management is distributed across system/hc/expose, system/library/expose, system/library/commands/expose_control, system/library/views/expose, library/setups/menupanel/expose and AIGMos.py; no Expose package in observed library/metamodules inventory. INSTALL _plan version 2 fields routines,prompts,events,runners,views,components,optional site; no expressions/REST/event binding field; _definitions returns empty trigger map. Several editor manifests have empty routine/event/runner maps. Full dependency and contract comparison, user's local persisted state and existing FlowChart implementation remain unverified. These notes do not assert implementation completion.

## Invariants

NO_LEGACY = TRUE; NO_FALLBACK = TRUE; NO_PARALLEL_MECHANISMS = TRUE; NO_NEW_DEPENDENCIES = TRUE; NO_AUTONOMOUS_TESTING = TRUE; PRESERVE_LOCKED_CONTRACTS = TRUE; PRESERVE_USER_DATA = TRUE; KISS = TRUE.

Remove superseded implementations entirely, but not necessary admission/validation boundaries. Derive every implementation from existing source and contracts. AIGMos-1.9 is the SSOT.
