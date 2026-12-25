# Studio shared structure and contract audit — 2026-12-25

Status: **UNLOCKED audit / implementation evidence, not a canonical contract.**
Repository: `Th3Hypn0tist/AIGMos-1.9`, branch `coderunner`.
Audited HEAD: `85aac00b0a756e042be3f5ee6c2569ff10f136e4`.
Source-of-decision precedence: `STUDIO_COMPOSITION.md` > latest owner instructions > earlier UNLOCKED development notes. Locked/version-pinned canonical contracts retain their authority.

## Method and verification boundary

Reviewed the eight requested files in `development/coderunner/`, current selected implementation (View, SITE, CS/TER, install, Q/QC/Chat/Tool, Expose/REST/security), common module-manifest evidence, library sources and imported WebEngine contracts, plus supplied CCF 2.4.2 (locked), CW NodeTypes 1.15.1 and Dependency Rules 3.11.0. Repository contents were inspected through GitHub; **no source execution or tests were performed**. Last owner-reported result: `TOTAL 320 | OK 320 | ERROR 0 | 10202.331 ms`, for an earlier implementation baseline; this is not new validation of the audit or current runtime.

Classification: **IMPLEMENTED** means identifiable source exists, not necessarily selected in the normal instance or locally verified. **SPECIFIED** means an owner decision/contract without a completed selected runtime closure. **GAP** is an unresolved operational/contract dependency. **DUPLICATE RISK** means a tempting second authority/engine to avoid.

## 1. Reusable mechanisms already implemented

| Capability | Exact evidence | Verified scope and limitation |
|---|---|---|
| Recursive `.tmpl` parser, includes and shared layout geometry | `system/view/engine.py`: `parse_layout`, `resolve_template`, `project_site_layout`, `project_web_layout`, `ViewEngine`; `system/view/layout_edit.py` | Selected source mapping, bounds, cycle/duplicate checks, nested rows/cells. Reuses one layout model. Inclusion and `index.tmpl` hierarchy convention still provisional. |
| TUI Layout Editor candidate | `system/view/studio_host.py`; `system/lib/panel/catalog.py`; `library/metamodules/studio/site/studio.tmpl` | Structural edits, preview and local publication exist. Limited registered pane inventory; not a generally installed standalone MetaModule nor protected Web UI. |
| SITE definition and publication | `system/library/commands/site/{module.json,bindings.json,register.py,tree.py,preview.py,edit.py,open.py,save.py,publish.py,support.py,authoring.py}` | Six real local CS commands; `StudioActions` already narrows open/edit/save/publish. `#SITE` selected SQLite tree, `$studio:draft` single slot. Guarded complete-tree validation exists; generic authenticated host is not selected. |
| Read-only WebEngine SITE snapshot | `system/library/expose/webengine.py`; `system/library/WebLayoutMONO/WebEngine/core/{composition.js,panel-layout.js}` | Normal Expose static GET/HEAD; navigation and pane geometry from selected published `.tmpl`. Pane slots **unbound**. No public POST, TLS or editor session on the WebEngine transport. JS rendering is allowed but not an authorization source. |
| Native CS and TER OneShot | `system/library/commands/basic/{module.json,bindings.json}`; `system/hc/ter/engine.py`; `system/library/commands/run/{start,stop,validate}.py` | Real registered commands and ordered immutable TER routine snapshots; pending asynchronous CS results gate following steps. `run.validate` checks command heads, not full argument/provider/AC/transitive contract closure. A general nested routine call or retry/branch primitive was **not established** by the inspected command inventory. |
| Definitions and explicit module install | `system/lib/onboarding.py`; `system/library/adapters/lib.py`; `system/library/commands/install.py`; `library/metamodules/coder/install.json` | System `#R:system`/`#P:system` R, user `#R`/`#P` RW; JSON document-member adapter; `install coder` can install two save arrays, refs, events and runners. Import is provisioning, install is separate, neither grants privileges nor starts runners. Install handles only routines/prompts/events/runners, **not complete MetaModule components**. |
| Common source/module manifest | `Model/CTRCT/MODULES/COMMON_MANIFEST.cw`; `developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json` + v0.1.2; `system/lib/build/module_manifest.py`; module `module.json`/`bindings.json` | Exact owner/implementation/CS-interface/dependency metadata and static selected source checks exist. A `module.json` implementation manifest is **not** by itself a declarative MetaModule assembly or `install.json`. |
| Q/QC/Chat primitives | `system/cm/q/{composition.py,profiles.py,roles.py,chat.py,service.py,worker.py,tool_task.py}` | Explicit alias/model digest/role bindings, QC result validation, STATE-backed per-chat complete-turn history, selected bot-facing bounded tool loop. These sources are not integrated in the current ordinary `AIGMos.py#build`. Tool-streaming chat is currently rejected. |
| Bot-facing Tool V1 read-only | `system/lib/tools.py`; `system/library/tool_dispatch.py` | Strict inert `#T:` tool registry, selected exact schema, read-only command dispatch with live AC; no generic Python-tool sandbox, creation editor or normal model-callable FS-MCP selection. CS does not require TOOL. |
| Auth/transport components | `system/library/expose/{rest.py,rest_http_cp.py}`; `system/library/security/composition.py`; `system/cm/iam/engine.py`; `development/coderunner/expose.py` | Explicit authenticated TLS REST+IAM/AC composition and session-token **development fixture** exist. Normal `AIGMos.py` selects `ac.enabled:false`, no protected general Studio ingress. Fixture's bearer token is not demonstrated to be the requested single-use-password login/session lifecycle. |

## 2. Editor-by-editor status (one independent MetaModule per editor)

| Component | Implemented and reusable | Specified / not completed for normal Studio |
|---|---|---|
| **Layout Editor** | Shared recursive `.tmpl` edit/preview/publish and TUI; candidate `library/metamodules/studio/web/renderers/layout.js` | Independent module package/install, selectable panel/MetaModule binder catalog, protected interactive web host, System RO seed and user override/instance selection, `.tmpl`-only export admission, nested MetaModule bindings. |
| **Routine Editor** | `#R` libraries, two Coder save routines, TER, `run.validate`, `library/metamodules/coder/views/routine.tmpl` | General live editor pane, full registered command and argument/effect closure, ordered nested execution, role/TOOL/QC bindings, authoring-vs-install distinction, immutable execution from edited routine, human-admitted run. Existing `<editor>` pane is **not registered**. |
| **Prompt Editor** | `#P:system` text RO and `#P` text RW, Coder save, prompt template | Independent editor component/panel, list/create/edit/validate, prompt role/bot binding, explicit version/install selection. |
| **Role Editor** | Inert pinned physical `.role` loader in `system/cm/q/roles.py`; System role seed files | User-owned definition editing, exact singular extensionless `#ROLE` migration from actual `#ROLES:...role`; admit/pin lifecycle and binding without implicit grants. |
| **Tool Editor** | `#T` descriptor/schema and read-only `ToolDispatch`; tool-facing Q loop | Canonical `#TOOL` vs `#T` vs `#TOOLS` reconciliation; actual Tool CRUD, Python reference body, optional sandbox UserModule, explicit manual test and approval. No executable snippets through inert V1 dispatch. |
| **MCP Editor** | Historical fixture `#MCP:filesystem:FS` FILE/REST selection evidence; generic file adapter | No selected normal MCP client/transport/protocol/discovery/invoke/AC scope or editor established. Do not equate fixture JSON or `#MCP` mount with connected MCP tools. |
| **Project / Symbolic Memory** | Generic STATE/DWH storage mechanisms; independent Q Chat history class | Project composition identity, project-owned shared symbolic memory namespace, typed operations/ownership/isolation, explicit bindings to chats and resources, persistent project lifecycle. No separate KE dependency. |
| **Chat Editor** | `Chat`/Q worker persists completed turns to one selected `$Q...:ch`, Q/QC tool selection infrastructure; historical isolated multi-chat fixture | Normal selected Q/QC/Tool/MCP and role integration; Chat UI and independent chat per project; project memory context-selection/truncation; streamed tools (unsupported presently), selection/configuration and per-chat reset/summarize. Must follow Tool/MCP. |
| **Bot Configuration** | `Profiles` supports model digest, context, max tokens, timeout and flags; selected roles | Editable bot profile and bindings, sampling/weights contract, presence_penalty=0 enforcement, combined streaming/tool compatibility, System/User address reconciliation, separate human approval. |
| **Studio composition** | Layout/View/Panel mounting, selected ordinary installer pieces, WebEngine catalog *consumer* | No authoritative installed composition manifest binding these independent MetaModules into Studio; no complete runtime module selection/dependency/CS+AC closure. Studio must not become editor parent or execution owner. |

**Key interpretation:** The fact that `#METAMODULE:CATALOG` is *consumed* by `system/library/WebLayoutMONO/WebEngine/core/metamodule-catalog.js` does not provide an authoritative editable MetaModule registry. Creating another catalog would be a duplicate authority.

## 3. Contract gaps — complete before code, leave UNLOCKED

**G1 — MetaModule assembly semantics (highest impact).** Distinguish the existing common `module.json` (provider implementation contract), the limited user `install.json` (routine/event publication), and `.tmpl` (view/binder). Establish a minimal **versioned, explicit selected assembly/installation reference contract** for independent editor resources, module dependencies, selected panels, CS commands, roles, QC, tools, MCP and mounts, *reusing existing manifests and install path*. No runtime, package registry, implicit mounts or broad dynamic loader.

**G2 — #SITE/#WEB authoritative producer reconciliation.** Imported `08-site-tree-contract.json` says DWH-derived `#SITE` from `#WEB` nanoCMS; imported `10-composition-contract.json` uses DWH/placements authority. Owner's latest `#SITE` is primary `.tmpl` definition. Current Python derives `#SITE` navigation from layout IDs, and a geometry-only `#WEB` shape; it does not produce actual projector binding/placement parity. Define *one* authoritative source and version-aware compatibility projections/identical Page IDs. Do not silently overwrite imported versioned contracts or store a second Page/placement hierarchy. Root `id` and directory `index.tmpl` are current **UNLOCKED** conventions, not locked canonical rules.

**G3 — System Library bootstrap and immutable originals.** Latest owner wants all initial `.tmpl`/routines/prompts in protected `system/library`. Current Studio seed is user package `library/metamodules/studio/site/studio.tmpl` and loaded explicitly from that path in `AIGMos.py`; `#SITE` is SQLite, unlike `#R/#P` library. Define explicit System seed import and editable selected deployment without competing authority; add seed to existing System file selection `manifest.json`, use *the same* import/install mechanism. No automated destructive migration or System writes.

**G4 — Namespace migration.** Live `#T:` (tool), `#ROLES:...role` (role), current `#R:system`/`#P:system`, historical `&R`, `#MCP` fixture and owner targets `#TOOL`/`#ROLE`/`#BOT` must resolve exact one chosen symbol/typed reference each. No shadow aliases, guessed fallback, namespace-by-filename semantics or modification to locked CW specs. Mark proposed names UNLOCKED until ratified.

**G5 — Command and nested-routine closure.** For every proposed `SYSTEM_ROUTINES.md` operation, identify actual selected CS command *and* owner/provider/arguments/effect/mount/AC; those listed names are not registered commands. TER currently accepts ordered strings and supports pending completion, but not declared invocation of another named routine nor a conditional three-attempt loop. `run.start` is runner start, `event.emit` event submission: neither proves synchronous nested routine call, structured QC result/error transfer, conditional branching or bounded retry. Audit exact existing capabilities first; any missing operation belongs to its actual provider and is not papered over by a fake Studio workflow language.

**G6 — AI layout generation closure.** Existing QC one-shot writes validated output to STATE, `ToolTask` loops bounded model tool *calls*, and SITE validates/publishes. None of these yet forms the required one-summary/three-generation-attempt complete-result+exact-error correction loop. Need selected linter descriptor, exact payload transport and error class preservation, coherent snapshot/stale proposal check and a deterministic bounded orchestrator *composed from existing commands*. If that exact graph cannot be formed, report missing primitive/provider instead of inventing a runner. Publish stays outside bot routine after preview and user action.

**G7 — Auth and AC boundary.** Static #SITE HTTP is deliberately anonymous/RO; actual StudioActions is not mounted into normal TLS ingress. Existing `AuthenticatedRESTBinding` needs trusted identity/security context and per-operation enforcement; historic fixture token has no proved one-time-login exchange. Define OTP consumption, session creation/revocation on Expose.stop, TLS identity, allowed LAN origin, exact fixed commands/projector actions. Temporary trusted local operator selection cannot become unqualified universal permission; maintain fail-closed write/inference gate until constrained selected action authorization exists. Final IAM/AC mappings documented below, not silently granted.

**G8 — Multi-editor state and mutation semantics.** Single `$studio:draft` and last-writer-wins updates need per-editor/per-chat selected draft scope or explicit single-editor admission; use STATE, no new store. Distinguish read/validate/draft from install/run/publish and preserve exact candidate/version identity across approval. Installation recovery is not crash-atomic for multiple writes, and authoring must not implicitly start/reload actions.

**G9 — Project/Chat state isolation.** Project Symbolic Memory is not an implemented owner-specific module; chat history is independently stored under `$Q`. Define exact project/chat keys, memory read/write/summarize/reset semantics, selection of memory items into context, quotas/retention, no cross-project history, no history operations modifying project memory. Project bootstrap must be usable without KE.

**G10 — Q profile/tool protocol mismatch.** Existing Q profiles have no sampling/presence penalty field and `SelectedQ` rejects streaming with tool calls. Do not claim user-selected sampling, streaming tools and `presence_penalty=0` are supported. Scope optional additions to existing Q/provider/Tool contracts and verify compatibility; no new Q engine.

**G11 — Shared panel and action interface.** Existing selected panel catalog includes only `monitor`, `label`, `cs`, `studio`. `<editor>` is a declaration with no selected panel handler. Need explicit producer-provided capability/parameter schemas and binding/projection contract so TUI and WebGUI represent the same MetaModule while Style is free. Browser panel JS may run, but cannot load arbitrary authority or mutate through public SITE.

**G12 — Verification/acceptance evidence.** The 320/320 owner test result belongs to a prior revision. Current code/manifest closure must be locally tested after integration: no tests run here, no new pass claims. Canonical contract readiness (CCF) is separate from runtime implementation correspondence.

## 4. Duplicate mechanisms to reject

- New Studio-specific CS dispatcher, routine interpreter, scheduling loop or chat Q worker instead of CS/TER/Q.
- An editor-specific HTTP app/server, public POST to WebEngine or separate IAM, AC or policy gate.
- Separate UI model/JSON layout/navigation tree alongside `.tmpl` and `#SITE`, or autonomous `#WEB` Page store.
- Second installed tool namespace (`#TOOL/#TOOLS/#T`) via implicit aliases/precedence; CS-through-TOOL indirection.
- Copying per-chat history into project shared memory, or using KE as memory runtime.
- Treating User MetaModule composition as a System/HardCore dependency, granting permissions by mounting a definition, or equating a generic file/mount with MCP client.

## 5. Minimal integrated delivery plan

1. **Finalize G1–G4 and G7** as explicit UNLOCKED schema/decisions with source-backed mapping; reuse module manifests and existing install command. Build a single dependency matrix for every editor MetaModule and its selected CS/action interface; no new universal core.
2. **Reuse SITE ViewEngine/LayoutDraft + common panel catalog**; move protected original seed to System Library, explicitly install and select editable instances. Reconcile `#SITE/#WEB` compatibility and choose one normal protected Expose/action host.
3. **Implement shared draft CRUD/validate/admit as owner-specific CS operations**, map existing providers first, then independent Layout/Routine/Prompt/Role/Bot/Tool/MCP editor definitions and bindings using the *same* reusable pane/editor, without new presentation runtimes. Tool and MCP must work before Chat.
4. **Wire Project Symbolic Memory + Chats** using existing STATE/Q and exact per-project/per-chat ownership; close sampling/context/tool-streaming gaps only in their actual owners. No KE.
5. **Compose Studio from installed independent editor MetaModules**; use Layout Editor only to author `.tmpl` binding layout, not to instantiate a second registry.
6. **AI-assisted layout proposal** after exact routine/loop/tool/QC/payload closure and human-separated publication. Fail closed if unable to prove closure.
7. **User local verification only**, then update evidence, handover and acceptance; only after this proceed to Knowledge Engine.

All editors belong to **one coherent deliverable**, despite the internal dependency order. Do not mark the suite complete if any required selected command, manifest, scope, UI binding or resource lifecycle is unresolved.

## 6. Required AC operation evidence (future integration)

For each selected operation record: actor/session, actual command identity, module/owner, resource symbol and ownership, effect, allowed scope, live check point, side effect, audit event, and deny/failure outcome. Minimum matrix:

| Operation family | Resource / effect / required authority boundary |
|---|---|
| SITE read/preview/edit | Explicit selected page/template and draft, read/compute; private edit projection must not leak other templates. |
| SITE save/publish | Exact draft vs published `#SITE` page, write; human confirmation separately, full-tree validation, no model publication. |
| Routine/prompt/role/bot/tool/MCP create/update/delete | Target **User** library member RW, validated ownership; System library RO; never infer grant from editor or installed composition. |
| Routine install/admit/start/stop/status | Specific module `install.json`, `&` runner/event and command effect; provider and argument validation plus live execution authority. |
| Q/QC infer/chat/history | Model digest, role and selected project/chat history resource, explicit infer/read/write; check before/after provider work; no cross-chat read. |
| TOOL and MCP discovery/invoke | Selected exact descriptor, resolved provider and data/file/network scope; separate read vs write/execute; no implicit Python/shell. |
| Project memory read/write/clear | Exact project resource, separate from chat history; scope and audit for every mutation. |
| Backup/restore | Explicit local operator and selected System data/provenance, no secrets or unapproved third-party content, separate restore capability. |

An OTP-authenticated session alone is not an AccessCore grant. A static WebEngine panel visibility/route is not proof of operation rights. Admission must be checked at actual CS/owner boundary.

## 7. Immediate audit outcome

**No canonical locked contract changed. No source code changed.** Existing core reuse is substantial, but full MetaModule composition installer contract, #SITE/#WEB producer alignment, protected WebEngine interaction, tool/MCP normal selection, memory isolation and bounded AI retry semantics are material UNLOCKED blockers. Do **not** begin the all-editor coding increment until an exact provider/binding/ownership matrix closes these gaps. This document records the findings; it is not itself implementation admission.
