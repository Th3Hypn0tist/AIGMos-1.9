# Current session entry — 2026-12-29

Continue AIGMos 1.9, repository Th3Hypn0tist/AIGMos-1.9, branch coderunner. Verify actual HEAD. Read development/coderunner/SESSION_HANDOVER_2026-12-29.md first, then its linked/read-first documents and current source. Continue remaining source audit in the stated order, resolve implementation blockers at their mechanism owners, record evidence in repo. Do not repeat already verified audits without a reason. No autonomous tests, legacy, fallback, parallel mechanisms or new dependencies. Fresh development instance cutover approved; preserve locked contracts and authority. Implement only once gates are closed; owner runs tests locally. Commit on coderunner with head-aware update, no force. Report actual changes and remaining blockers.

Continue AIGMos 1.9 on coderunner: https://github.com/Th3Hypn0tist/AIGMos-1.9/tree/coderunner.

Read ACTIVE HANDOVER at the top of development/coderunner/HANDOVER.md,
CURRENT_ARCHITECTURE.md, GUI_ARCHITECTURE.md (latest SITE navigation decision)
and WORKLIST.md (current priority) first. Verify actual branch HEAD; last
implementation baseline 2689fe890a53ef29c6117dd63de9d7e9d58261bb. The handover commit records decisions
only. Latest backup 1f29f5ca640efa6ffb84da913bb30224a8dc5589, 96/96 package definition blobs verified.

Start with generic SITE navigation: the selected #SITE directory/page
hierarchy alone generates a root-to-current breadcrumb (colon separators)
immediately above page content, and left navigation shows only the current
page's immediate children, omitted at leaves. Center = current .tmpl content;
right pane optional by layout. Reuse existing projectBreadcrumbs and
projectLocalNavigation, shared WebEngine composition and Style. Replace
duplicate/special chat navigation without losing existing chat/model/editor
actions; do not introduce a menu registry, new hierarchy, app or authority.

Then continue WORKLIST.md and JEEVES_NEXT_WORK_PACKAGE.md; read
STUDIO_COMPOSITION.md, ROUTINE_COMPOSITION.md and pinned contracts before
touching runtime. #WEB static, #SITE WebEngine; q.alias provider, model
independent per chat. Live model selector, context usage and owned Prompt/Tool/MCP
controls exist in Jeeves. Preserve history and existing authority. No new
dependencies, duplicate mechanisms, copied Unsloth code or locked contract
edits. Web first, normal Expose/WebEngine; every completed editor capability
also composed into Jeeves, complete changed MetaModule definitions backed up
with provenance. No autonomous runtime tests or cloud code execution; owner
tests locally. Commit only with explicit owner authorization, no force/main
merge. Report concrete implementation status and verification, not assumptions.
Historical instructions below remain for context only.

---

# Historical session instructions (superseded where conflicting)

Continue AIGMos 1.9 on https://github.com/Th3Hypn0tist/AIGMos-1.9/tree/coderunner.
Read development/coderunner/HANDOVER.md (latest owner decisions supersede older notes), CODER_IMPLEMENTATION.json, GUI_ARCHITECTURE.md, WORKLIST.md, SYSTEM_ROUTINES.md and pinned contracts. Verify actual HEAD and inspect existing implementation before changes.
Normal python3 AIGMos.py, normal Expose, LAN with existing OTP/session mechanism and TLS. Final IAM/AC integration deferred; document operation requirements, preserve boundaries, no arbitrary public CS writes. Finish Studio browser path using existing CS and shared recursive .tmpl tables. Then Routine, Prompt, Tool, MCP, project Symbolic Memory and Chat Editor. Tool and MCP MUST precede Chat. Each chat owns its History Context; project owns shared Symbolic Memory. KE follows owner verification of all five editors and project memory. Thorough planning, minimal code, no parallel mechanisms. No autonomous runtime tests or cloud code execution; owner tests locally. Head-aware commits on coderunner only; no force/main merge. Report blockers and actual verification status.

Latest owner correction: WebEngine is a static display of the #SITE .tmpl hierarchy. Current opt-in published snapshot renders derived navigation and geometry; unbound slots remain placeholders. Interactive panels require selected generic projection bindings and a separate protected OTP/TLS action ingress, not a Studio HTTP service. See Studio README for local smoke steps. Do not expose private content on the plain HTTP preview.


## Latest owner clarification — 2026-12-25

Read [ROUTINE_COMPOSITION.md](ROUTINE_COMPOSITION.md) for the authoritative current development decisions (supersedes conflicting earlier planning). Routine = ordered CS OneShot list; nested routines allowed; no user wait. Studio original .tmpl is System Library RO; WebEngine static projection permits JS interaction. Studio exports only .tmpl; AI proposal uses one linter, three total attempts, exact previous result + error, preview then separate user acceptance. Owner baseline 320/320 passed. Planning/audit only before further implementation.


## Latest owner decisions — Studio composition

Read [STUDIO_COMPOSITION.md](STUDIO_COMPOSITION.md) first for the updated MetaModule hierarchy, bootstrap, TOOL clarification and unified delivery. It supersedes conflicting earlier Studio/Coder naming and delivery order.


Next step: use STUDIO_STRUCTURE_AUDIT.md to close the explicit existing-CS-provider / MetaModule assembly / System library / SITE-WEB / protected Expose contract matrix BEFORE implementing editors. This is one integrated suite delivery, with owner local test only. Do not invent missing nested-routine, retry, Tool/MCP or memory implementations.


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

## Next session — 2026-12-26 latest owner direction
Read SYSTEM_GUI_AGREEMENTS.md and latest WORKLIST section first, then CURRENT_ARCHITECTURE, STUDIO_COMPOSITION, GUI_ARCHITECTURE, ROUTINE_COMPOSITION and SYSTEM_ROUTINES. Runtime baseline 30e6127; backup 0a542f0. Chat actions/export implemented but not runtime-accepted. Owner reported INSTALL_DEFINITION on ordinary install; explicit site migration is existing path, exact local rejection unconfirmed. Next implement Studio Chat Editor, simplify Jeeves projection, shared minimal polished Style with isolated overrides, then generic chat capabilities. No autonomous runtime tests. This handover is documentation only; canonical locked contracts unchanged.
