> **Owner reaffirmation — 2026-12-28:** Read [ORIGINAL_WEBENGINE_ARCHITECTURE.md](ORIGINAL_WEBENGINE_ARCHITECTURE.md) first. Original architecture restored as audit baseline: WebEngine = #SITE + STATE; panels use WebGUI and one canonical REST Expose; MetaModules own application routines, EXP and bindings. No application-specific WebEngine backend. Expose management is a MetaModule. Jeeves Routine Editor exposes the actual active routine closure and TER trace using the shared FlowChart mechanism. The correction worklist in that document takes precedence over conflicting older development notes, not canonical contracts. Implementation and owner acceptance pending.

> **2026-12-28 — common error diagnostics:** Managed WebEngine shell and Studio authoring load a single page-local diagnostics collector before the application modules. WebGUI owns the reusable Errors button/dialog using its existing popup mechanism. This is system chrome, independent of published SITE layout so an invalid SITE does not hide its own diagnostics. The local-only read-only REST projection reads the existing BOOT ErrorSystem snapshot; no browser can write to or clear it and shared LAN/public SITE does not expose it. JavaScript errors, rejected promises, resource/CSP failures, caught managed-projector exceptions and REST failures are collected in a bounded page-local buffer and can be copied or saved together with the latest bounded server-error snapshot. Omitted entries are counted; server records remain untouched. No request bodies, raw HTTP response bodies or credentials are collected by the REST diagnostic hook. Browser diagnostics are deliberately not persisted server-side, and reload/close ends the page-local buffer. Export is an explicit operator action. Existing #SITE action/popup contracts and WebGUI public ES exports remain unchanged. No autonomous runtime tests.

# AIGMos 1.9 — owner decisions: shared GUI structure
Date: 2026-12-25. Status: UNLOCKED development decisions; not a claim of a locked CW/CCF contract.
Supersedes earlier Coder-specific HTML, separate site/layout schemas, and "Coder before Studio UI" plans.

## Owner decision: SITE-derived navigation — 2026-12-26 (current)

**Status:** approved architectural direction, documentation only; implementation
and owner acceptance pending. This supersedes chat-specific/duplicated
navigation and prior shell presentation assumptions, not locked contracts.

- `#SITE` remains the sole declarative GUI hierarchy consumed by WebEngine.
  Directory/page structure determines navigation, and the selected page's
  `.tmpl` determines content and panel layout. `#WEB` remains StaticHTML.
  Different named SITE targets are independent. No menu file, second route
  hierarchy, navigation registry, or separate application.
- Immediately before page content, a single shared header shows the breadcrumb:
  selected SITE root : ancestor : ... : current page. Ancestors are links to
  their already-published page routes; current page is identified, not an
  additional duplicate heading. Use existing selected route/path validation.
  Do not manufacture routes for non-published filesystem nodes.
- The left navigation always lists **only the immediate children of the
  current page**, in the existing projected order. It is not a permanent
  global app menu, a recursive sitemap, a sibling list, or a chat-specific
  editor menu. Hide the navigation pane when the current page has no children.
  Navigate upward through breadcrumbs and downward through child links.
- Center renders only the selected page's declared layout; any right pane
  is optional and declared by that page's layout/panel composition. Chat
  controls are panel content, not SITE shell navigation.
- WebEngine derives this once from its existing validated selected SiteTree
  projection; WebGUI/Style provides presentation only. TUI uses the same
  hierarchy/meaning. No new traversal of host directories, duplicate STATE,
  privileges or independently writable representation. No new artificial UI
  depth cap; preserve existing validation and safety bounds.
- Example: `Studio : Editors` has direct children Routine, Prompt, Tool, MCP,
  Alias and Symbolic Memory where actually declared. Selecting Prompt leads to
  `Studio : Editors : Prompt`, with navigation now showing Prompt's children
  only. At a leaf the left navigation disappears. The example is illustrative,
  not a requirement to create unselected routes or rename existing packages.

Existing code: `system/library/WebLayoutMONO/WebEngine/core/site-tree-projections.js`
already implements `projectBreadcrumbs` (root-to-current lineage) and
`projectLocalNavigation` (current.children only). Reuse both through
`core/composition.js` and the selected SITE front in
`system/library/expose/webengine.py`. The current shell still places global
navigation in the header and breadcrumbs/local links in the page; the chat
projector has a separate action rail. The single-chat chrome suppression at
2689fe8 is a temporary presentation patch, not the general navigation
rule. Replace it with one shared shell without regressing existing chat actions
or exposing private definitions. Separate actual page links from panel-local
actions; preserve working editor controls until corresponding SITE pages are
explicitly composed. Do not silently rewrite installed SITE snapshots.

## Invariants

- AIGMos is one runtime; a GUI is optional, not part of HardCore or MP's required closure.
- `#SITE` is the declarative GUI definition: what is included and its basic layout/presentation. It is not a MetaModule registry, execution engine, authorization owner, or service routing inventory.
- `#SITE` consists of .tmpl data. Directories express main pages/submenus and hierarchy; templates express page/view/panel composition. Derive navigation from that same tree. Do not define a second navigation or site layout document alongside it.
- A .tmpl may compose reusable .tmpl fragments recursively. Each editor is defined by a .tmpl. The existing actual file format in the repo is .tmpl (the owner has also used ".tmbl" in conversation); no second format is implied.
- The basic pane hierarchy and relative layout are declarative; input/output, symbols and events remain shared bindings. Style may freely arrange/present the elements visually without changing their identity, bindings, authority or execution semantics.
- TUI and WebEngine consume the same declaration and resolve the same hierarchy. TUI serves as the practical minimum for basic panel primitives. WebGUI supplies the web rendering equivalents. Do not create a duplicate panel behavior implementation or Coder-specific HTML/JS pages.
- A static HTML/WebGL/JS application may use a completely independent frontend or consume the shared declarations: WebEngine is optional. StaticHTML remains an independent Expose type. GUI visibility, layout and routing do not grant any access.
- Reuse existing CS, TER, STATE/DWH, IAM/AC, View/Panel, WebEngine, WebGUI and Style. A familiar panel keeps the same CS operation, event and symbol semantics on each presentation target.

## Conceptual example (illustrative, not a new schema)

```text
#SITE
├── index.tmpl
├── studio/
│   └── index.tmpl
├── coder/
│   ├── index.tmpl
│   ├── routine.tmpl
│   └── prompt.tmpl
└── settings/
    └── index.tmpl
```

The example index.tmpl naming is an illustrative main-page convention, not a separately ratified mandatory filename. Reconcile exact main-page resolution with the existing View and SiteTree contracts. The directory/tree structure is the source of hierarchy, not an independently maintained menu. A physical source/import tree does not imply exposing arbitrary files over HTTP.

```text
#SITE (basic layout + hierarchy; .tmpl data)
  -> shared recursive .tmpl resolution
      -> panel definitions / bindings / placements
          -> TUI render
          -> WebEngine composition -> WebGUI render -> Style
  -> existing authorized CS / TER / STATE / DWH
```

WebEngine should assemble the nested templates into its WebLayout, not introduce its own authoring representation as source of truth. References must resolve in the selected declaration scope; detect cycles, missing references, duplicate/ambiguous identities, unsafe paths and bounded expansion. The exact include/reference syntax, scope rules and data representation remain to be derived from the existing format/contracts. No inline executable code or template-driven authority/imports.

## Studio first (latest owner decision)

Studio is a simple visual **layout editor** for placing existing panels in the whole page layout. It is NOT the panel implementation editor, a new runtime or a full IDE.

- Select available panel types or reusable panel templates from actual selected inventory.
- Place/reorder panels in the existing row/cell tree, adjust relative dimensions, configure only declared panel parameters and symbol/event bindings.
- Preview derived TUI/WebEngine geometry using the existing parser and renderers.
- Save the .tmpl composition and manage its place in #SITE; keep draft vs installation/admission explicit.
- Start with one manually authored Studio .tmpl. Studio is itself a composition in the same format, and can edit its own structure later under ordinary authority.
- Every editor has its own .tmpl: Routine Editor, Prompt Editor, Studio, later Chat Editor, Tool Editor etc. A shared chat panel can be placed in any editor layout without redefining its behavior. Reuse shared tools and chat behavior, but distinct histories for the routine and prompt editor.
- Existing routine/prompt save services are backend building blocks, not reasons to build their UI before Studio. Bootstrap Studio first on the UI side, use it to create the Routine/Prompt views, then create Chat Editor composition and later Tool Editor.

## Existing contracts to reconcile before coding

Read `system/view/engine.py` (parse_layout, project_web_layout, ViewEngine/PanelRegistry), current `system/library/views/*/view.tmpl`, View/Panel implementation and 1.8 fixtures.

The imported WebEngine contract `system/library/WebLayoutMONO/WebEngine/Contracts/08-site-tree-contract.json` already defines #SITE as a DWH SiteTree consumer projection. `10-composition-contract.json` derives #SITE/#WEB via nanoCMSStructure and existing Page identity. These imported contracts predate the current owner's clarification. Reconcile one structure authority and the new .tmpl-tree semantics explicitly; **do not create a second canonical hierarchy, duplicate #WEB store, or silently overwrite any locked contract**. Use derived compatibility projections where required; confirm exact schema against the current CW/CCF/NodeTypes/Dependency Rules.

The code already parses recursive row/cell topology inside a single .tmpl and derives web geometry. Recursive *inter-template* resolution, #SITE-backed navigation, shared panel projections, Studio layout editor and actual authenticated WebEngine editor binding remain implementation work. The .tmpl files currently in the Coder user package have not been composed into a registered live editor panel.

## Acceptance gates

1. Normal AIGMos starts by `python3 AIGMos.py`, no Coder profile, no separate install root or extra HTTP process.
2. #SITE tree produces the same navigation and logical pane hierarchy for TUI and WebEngine; nested templates resolve consistently, with deterministic validation/rejection.
3. Studio loads, edits, previews and saves a layout using declared pane inventory; a hand-written seed template is the only bootstrap UI required. No editor-specific layout engine.
4. Saved .tmpl changes can be rendered by both presentation targets without altering CS/TER/domain functions or adding a new Python/JS page per editor.
5. Studio can compose Routine and Prompt views and later the Chat view against their existing services. Editing layout never admits a routine, grants access or exposes credentials.
6. WebEngine is started via normal /expose, reads selected network configuration, and uses authorized operator/session boundaries for mutations. StaticHTML can still start and serve different content independently.
7. HardCore and MP build closure stays unchanged; selected CP-only functionality is optional. All tests are local owner-run; no claim of passing tests until results received.

## Shared resolver increment — owner verification pending

The existing `system/view/engine.py` is extended, not replaced. The selected
host/DWH supplies an in-memory mapping of approved root-relative .tmpl paths to
text. No filesystem walk, implicit source admission, HTTP endpoint or grant is
performed by the resolver. A composition may contain `<include src="parts/chat.tmpl">`
(the same leaf-tag notation as existing panels). The referenced complete layout
(or existing bare row form) contributes its rows at that position. References are
root-relative within the selected mapping; no absolute paths, dot segments,
backslashes, URLs or implicit fallback. Every expanded layout uses the existing
parser and node/size/depth constraints; recursion also has cumulative bytes,
visits and active-path cycle bounds. Composed panels need explicit unique IDs;
standalone legacy templates keep positional defaults. A fragment's title is not
a second page title. Repeating explicit IDs in one composed page fails closed;
instance namespacing and binding rewrite are not introduced.

`ViewEngine.compose_site(templates, path)` and
`project_site_layout(templates, path)` both use that resolver, then the existing
View / #WEB geometry projections. The latter strips panel types and private
attributes exactly as before.

Candidate DWH-side compatibility helper `project_site_tree(templates, page_ids)`
returns the existing SiteTree node shape (id, label, path, children). DWH supplies
explicit existing Page IDs; no identity is inferred from paths and no additional
hierarchy is stored. The provisional convention: directory `index.tmpl` is its
main page, other Page-bound .tmpl files are leaf pages; selected fragments with
no Page ID are not navigation entries. Logical paths derive from the directory
tree, labels from layout titles, siblings ordered by logical path. Duplicate IDs
or paths and missing directory indexes fail. The same Page identities must be
used in #WEB. This is an UNLOCKED candidate producer helper, not a second #SITE
store nor an override of imported nanoCMS contracts. It still needs explicit
DWH/template admission and normal TUI/WebEngine host wiring; the imported
contracts are unchanged. Path/ordering and include conventions are provisional
and subject to owner review.

Owner-run: `PYTHONPATH=. python3 tests/test_web_layout_projection.py` from the
repository root. Fixtures exercise common resolution and panel bindings, geometry,
derived hierarchy, missing/unsafe paths, duplicate identities/paths, cycles,
malformed fragments, depth and expansion budget. No code or tests run by bot.
Normal WebEngine remains public read-only transport; authenticated Studio
projection, panel inventory/parameter schema, layout editing, draft save and
publish are not implemented in this increment. Existing BUILD.real_closure
failure still needs the actual local owner error; no speculative build change.

## Normal local CP #SITE selection (owner execution pending)

The previous resolver fixture was owner-reported passing. A new optional
normal CP selection supports #SITE on an existing SQLite adapter bound by
the owner's config, not an additional hierarchy store or process. The
published entries are exactly UTF-8 .tmpl text at addresses such as
`#SITE:index.tmpl` and `#SITE:coder:routine.tmpl`. The transient selected
mapping is reconstructed through the existing STATE facade. A draft is
the existing single operator value `$studio:draft`; neither draft nor
preview changes the published tree. `site.publish <path.tmpl>` validates the
whole candidate before one STATE write. It publishes only layout data,
not execution, admission or access. General local owner CS can still
write STATE directly, so this is not structural/AC enforcement over all
possible writes. The active-AC composition does not select these commands.

A provisional explicit `id` on a .tmpl root layout supplies a Page identity
to the existing SiteTree compatibility helper (no path-derived canonical
ID). No id denotes a reusable fragment. Directory `index.tmpl`, title,
ordering and include conventions remain UNLOCKED. No separate #WEB store;
`site.preview` returns the derived navigation and existing shared geometry.
Normal local CP uses structured STATE without selecting full DWH; DWH
canonical Page/placement admission and actual WebEngine authenticated
composition are still open. Do not expose these new commands through the
public HTTP transport.

The normal terminal View host can open the same selected source using
`/site [path.tmpl [draft]]`, and `/cs` returns to the ordinary console.
Only existing ConsolePanel types and declared bindings are available in
that host at this point. The hand-authored Studio console seed is
`library/metamodules/studio/site/index.tmpl`; this is an operational
layout preview shell, not yet a graphical panel-placement editor.
See that package's README for explicit mount selection and bootstrap.
No owner config is modified automatically.

The install build dependency declaration is corrected: the existing
injected STATE facade is not a forbidden direct HC.STATE dependency.
INSTALL header, module manifest and provisional interface inventory agree.
No HardCore rule is weakened. Owner still must run `test build` and
`test boot`, including BUILD.real_closure and BUILD.site_local.

## Studio recursive table editor (owner verification pending)

Owner reported the previous `test all` result TOTAL 318 | OK 318 | ERROR 0.
Owner clarification: layouts are tables nested inside tables, not a free
pixel-placement canvas. The first Studio editor uses the actual normalized
recursive layout/row/cell tree from parse_layout in `system/view/layout_edit.py`.
Every edit serializes back to .tmpl and validates through that same parser;
stable IDs become explicit. Rows may be nested inside cells. Insert rows,
cells and panels, reorder siblings, move existing panels between cells,
resize relative h/w, edit declared fields, delete and undo. Invalid changes
do not modify the existing source. Included layouts are never silently
flattened: edit the reusable fragment file separately. Formatting is
normalized on edit; no second canonical layout schema.

`/studio [path.tmpl [draft]]` opens the ordinary CP terminal View host
with the Studio .tmpl seed. Its five reusable Studio parts (tree, preview,
inspector, status, help) are selected factories; geometry preview only uses
the existing shared plan_layout and placeholder measures, no target
panel execution. The current palette comes from actual selected ConsolePanel
bindings plus Studio parts. Panel identity, declared parameter values and
existing bindings are preserved. Other pane types and general symbol/event
binding behavior need actual selected providers before offering them.
Draft edits stay local until S, then existing $studio:draft and site.preview;
P twice explicitly uses existing site.publish. One source slot, not concurrent
editing or an automatic install. The published Studio seed may itself be
edited in the same editor. Existing configurations and source trees are
not silently migrated or seeded. No additional dependencies, no cloud tests.

See library/metamodules/studio/README.md for keys and limitations.
Owner runs test build (BUILD.studio_layout) and test boot, then manually
opens /studio on the selected #SITE mount. This is a working candidate
terminal editor pending owner runtime verification, not the browser editor.
Actual protected WebEngine composition and the general pane inventory/binder
remain next; public HTTP transport is unchanged.

## Shared editor operation projection

The selected local command `site.edit <JSON>` is a pure projection over
explicit source text. The request has exactly raw and optional action.
Action forms (path and target are arrays of zero-based child indices):
- insert: op, path, mode (row/cell/panel), kind (selected palette)
- attribute: op, path, key, value (string or null)
- remove: op, path
- reorder: op, path, delta (-1/+1)
- move: op, path (panel), target (cell)

The result contains raw, selection, nodes (path/kind/label/name/attrs/
allowed), palette, layout and placements. This is transient private
authoring data, not public #WEB or a new persistent layout format.
The candidate browser renderer mounts the same geometry for both the
Studio shell and the draft preview. Its selected host supplies projector
projection {path, editor, draft}, where editor is the Studio seed's
site.edit projection; draft is the selected target's site.edit projection.
Host context.studio must provide edit(request), save(path, raw),
publish(path, raw). These are narrowly selected capabilities, not a
generic CS transport: edit delegates to site.edit; save validates the
selected candidate and writes only $studio:draft; publish explicitly
validates/saves the exact candidate and calls site.publish. The host
must enforce IAM/AC/selection, sequencing, and the single draft slot.
This candidate renderer does not register routes, credentials, or
authority; protected host composition is still required. Public
WebEngine remains static.

## Selected Studio source and authenticated action boundary

Normal local CP now registers the same explicit SITE command composition
used by the selected authenticated test fixture. `site.open <path> [draft]`
returns the private projector payload (path, templates, saved, editor,
draft). It reads the published Studio seed from #SITE when selected, or
uses the unchanged packaged .tmpl seed. TUI opens via this same command.
Opening a new root uses the existing seed without an implicit STATE write.

`site.save {"path":"index.tmpl","raw":"..."}` validates the complete
candidate before writing the existing $studio:draft. `site.publish` keeps
the path-only saved-draft form and additionally accepts the exact path/raw
object. The latter publishes only that source and does not read or change
the shared draft slot. This avoids publishing an unrelated later draft
between confirmation and execution. There is no new store. Concurrent
edits to the same published page remain last-writer-wins; revision conflict
handling is not introduced.

The guarded STATE facade now offers list_entries_complete for trusted
whole-tree validators: every existing child must be readable, otherwise
deny without returning a partial inventory or hidden names. Ordinary ls
continues to filter. SITE's candidate validation must never use a filtered
tree, because hidden pages could otherwise evade duplicate-ID validation.
The actual write still goes through guarded STATE's existing resource
decision; no raw STATE or grants are captured.

`StudioActions` maps exactly open/edit/save/publish to fixed CS operations
through BOOT's injected restricted/unrestricted authenticated ingresses.
It does not accept a generic command, credential in payload, URL, or any
authority assertion. The actual live IAM/AC/CS path decides every action.
This adapter is a selected host capability, not a publicly reachable
HTTP/DWH endpoint. The standard checkout launcher still has no active AC
composition; selecting its real IAM/local-or-parent authority, canonical
resource providers, private security persistence and TLS configuration
is the next gate. Do not silently grant a master session or allow the
public WebEngine transport to mutate source. No REST semantics changed.


## Static published SITE display (latest owner decision)

The normal WebEngine is only the static browser display of .tmpl #SITE.
Explicit `site: true` selects published layout and navigation from the
normal selected mount. The restricted `site.tree published` producer
calls the same declared-page resolver and project_site_layout functions
as existing local SITE commands. At Expose.start the owning CS thread
detaches one read-only route snapshot. HTTP workers see only the static
asset table, never STATE, CS, source templates or panel binding attributes.
The browser uses existing createSiteTreeIndex/createWebEngineShell and
mountPanelLayout. Until actual selected panel projections exist, slots
are visibly unbound; no fabricated content or inferred renderer identity.
No static display implies public editor authority. The opt-in LAN preview
has no OTP/TLS; private content and all interactions must wait for the
separate protected ingress. No additional listeners, no new canonical
format, no editor-specific WebEngine logic. Restart the selected Expose
to refresh a newly published layout. The selected asset projection is
derived in memory, not persisted as a separate hierarchy.


## Latest owner clarification — 2026-12-25

Read [ROUTINE_COMPOSITION.md](ROUTINE_COMPOSITION.md) for the authoritative current development decisions (supersedes conflicting earlier planning). Routine = ordered CS OneShot list; nested routines allowed; no user wait. Studio original .tmpl is System Library RO; WebEngine static projection permits JS interaction. Studio exports only .tmpl; AI proposal uses one linter, three total attempts, exact previous result + error, preview then separate user acceptance. Owner baseline 320/320 passed. Planning/audit only before further implementation.


## Latest owner decisions — Studio composition

Read [STUDIO_COMPOSITION.md](STUDIO_COMPOSITION.md) first for the updated MetaModule hierarchy, bootstrap, TOOL clarification and unified delivery. It supersedes conflicting earlier Studio/Coder naming and delivery order.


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

## Latest style agreement

STRUCTURE=SITE/.tmpl; COMPOSITION=MetaModule; COMPONENTS=WebGUI; PRESENTATION=Style; RENDERING=WebEngine; BEHAVIOUR=AIGMos.
Default style required, extremely minimal, neutral, complete and polished. System fonts, consistent spacing (4/8/12/16/24/32), restrained borders, clear hierarchy, compact controls, accessible focus and contrast. Reference palette #111318/#181B21/#20242C/#2D323C/#E6E8EC/#969DA8/#7DA2CE; reference only, not immutable. Body 14–15px, code 13px, long text line height 1.5–1.65. Optional MetaModule style override, isolated to instance, fallback default; colors, typography, spacing, appearance, responsive presentation and effects allowed; no behaviour, authority, semantic binding or global side effects. Exact format/loading mechanism requires source audit. No duplicate renderer/component or external dependencies.
Fix shared overflow, wrapping, responsive layout, duplicate navigation, pane collapse, menu and control states. Chat reference: compact header with model/context/status, navigation, centered history (760–900px reference), CS composer with bound actions, optional runtime settings. No fake controls or measured-looking estimates. Reference widths 1920/1440/1024/768/390; operator visual acceptance required. Layout reference not mandatory for all chats.


## Jeeves pending turn and actual thinking stream — 2026-12-28
The existing Ollama adapter lacked the `stream_chat` operation required by the existing Q Live mailbox. Plain Q now uses bounded native /api/chat NDJSON over the same local HTTP transport and the same request/result validation as non-streaming Q. Thinking fragments are forwarded separately from response text; no inference on behalf of the UI, synthetic thinking, persisted thinking or second history. The existing model profile flags (stream, think, view_thinking) remain user-owned; enable them in Model settings for a thinking-capable model. Tool-bound Q and QC stages still use the existing non-streaming ToolTask path; no claim that thinking is available for those stages. The existing SITE live projection includes canonical completed history plus the currently admitted literal on the pending outcome, so the browser renders the prompt immediately on successful send, refreshes the same projection, and removes it when the authoritative completed history arrives. Thinking auto-opens at the first fragment and closes at response/completion; manual detail toggle remains available while the captured transient content is displayed. Existing RO/owner boundaries preserved. No MetaModule package edits, no autonomous tests. Regression source extended; local acceptance pending.


## Chat-owned stream presentation and compact BOT context — 2026-12-28
Owner clarification supersedes preceding transient-only debug decision. Actual Q thinking and QC routine thinking/output are captured by the same Q Live mailbox and existing bounded ToolTask/Ollama NDJSON transport, including native and MCP tool stages; ordered chat QC selects streaming regardless of the display mode. Exact single-call/tool schema and authority checks remain. No synthetic thinking or second tool loop. QC output is published only to the selected CS target; debug from completed parent stages and final Q thinking is additionally metadata of the existing completed `#BOT:<identity>:chat` turn, alongside the actual epoch-second timestamp. Q answer exists once in canonical history. No intermediate history write. Failed/cancelled turns retain only their existing current-receipt debug projection where available. Prior turns without a timestamp remain valid and are not given fabricated timestamps. Existing 1 MiB history bound and 32-stage debug bound remain; excess complete debug stages are explicitly counted as omitted, without deleting prior data or truncating text silently. 
- Model-facing BOT history is now one compact text projection: `timestamp >Q< prompt >A< response`, then current `>Q< prompt`; system/role prompt remains separate. Only historical timestamp, prompt and answer participate. No debug, JSON field names, done flags or tool trace are fed back as history. QC still reads only explicit CS inputs.
- Per-chat `stream_view` in the existing BOT declaration: response live/after; thinking and QC live/after/hidden; independent automatic close switches for thinking and QC. Settings are persisted via ordinary validated BOT publication; changing presentation does not alter tool admission. Model transport and think remain model settings. Q transports use selected model stream flag; QC in parent chat routines always selects native streaming. The live endpoint serves admitted prompt and stream projections independently of the canonical history endpoint; completed debug is rendered from the canonical JSON and not duplicated by terminal live receipts.
- No MetaModule package change, no new dependencies, no new CS commands, no locked contract changes, no autonomous tests executed. Regression source extended; local acceptance pending. Pull/restart; existing Model settings popup is the chat_settings panel and now includes Chat streams. Verify QC stages, direct Q thinking, storage metadata and actual inference payload separately.


### Diagnostics: authenticated LAN operator access

SITE diagnostics use the existing local/LAN operator boundary. LAN requests must pass the existing ShareSession HTTP gate; public SITE remains denied. Both shell capability advertisement and read-only ErrorSystem projection use the same visibility set. No new error store or authorization mechanism. Local acceptance: reproduce a CS error in authenticated LAN, open Errors, copy report, verify backend status available and original error record; verify unauthenticated and public access denied. Tests not executed.
