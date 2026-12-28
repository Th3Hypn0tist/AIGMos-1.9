# Symbol projection consolidation — 2026-12-28

Owner decision: Symbol Editor / Viewer is the fundamental projection of the existing data model, not a new data model or CRUD subsystem. No legacy runtime solutions, compatibility routes, duplicate writers, fallback readers or editor-specific persistence may remain after cutover. Preserve legitimate distinct authority and validation, existing data, and locked historical contracts. Explicit offline migration where necessary is not a runtime fallback.

## Target
- # hierarchical logical tree, expandable/collapsible folders, clickable breadcrumbs, folder contents in right viewer. Folder SVG and DNA-double-helix infinity symbol SVG. Preserve exact canonical addresses, not physical storage paths.
- $ one flat named list; no synthetic hierarchy.
- & one ordered zero-based array list, append without names, delete by index and native array compaction; no UI reindexing or stable identity inferred from index.
- Shared viewer/editor: RO view only, RW mutation via existing admitted CS operations; runtime authorization is authoritative. Reuse component for selected symbol/subtree and chat history. WebGUI owns presentation components/icons; Style owns appearance and optional MetaModule overrides. WebEngine projects; STATE and adapters retain existing ownership.
- Systemprompt and Routine Editor migrate first, then all other specialized editors (Tool #T, MCP #MCP, Chat #BOT, Alias, Symbolic Memory, Layout #SITE) as applicable. Specialization is content rendering, fields, and existing validation, not parallel data access. Studio composes editor MetaModules; Jeeves consumes shared chat/viewer components.
- Shared chat: actual provider thinking stream in collapsible Thinking section, auto-open during thinking, auto-close on completion, manual toggle; no invented thinking. Actual TER routine trace displays original unresolved CS commands, nested stages and status, never resolved secrets or unauthorized trace. Audit existing events before selecting projection.
- Systemprompt symbols: resolve at inference via existing authorized resolver shared by Q/QC; keep stored source symbolic, preserve bounded resolution and fail closed. Verify exact syntax, authority and existing contracts before implementation.
- Existing MCP failure remains open: operator observed NO_RUNTIME_TOOLS (model text, not proven runtime diagnostic). Trace selected #BOT -> q.send parent routine -> TER -> explicit #MCP selection -> discovery -> E4B bounded QC stage -> tools/call -> result -> parent response. Native #T has its own routine stage too. Reuse existing ToolTask/ToolDispatch; no implicit grants. Do not claim automatic parent binding works before verification.

## Ordered worklist (all open)
- [ ] Read current HEAD, AGENTS, WORKLIST, HANDOVER, TOOL_ROUTINE_COMPOSITION, LEGACY_REMOVAL_ONESHOT and applicable locked contracts. Reconcile actual source and operator status; preserve existing unfinished gates.
- [ ] Audit #/$/& CS enumeration, read/write/delete/append, types, permissions, mount boundaries and array semantics. Map WebEngine action dispatch, WebGUI, SITE, current editor routes, manifests, tests and consumers. Identify exact redundant paths and legitimate protected writers.
- [ ] Implement shared projection using existing mechanisms; verify RO/RW, denied enumeration, canonical paths, empty collections, array deletion/append and stale selection. No direct storage access or new dependencies.
- [ ] Migrate Systemprompt and Routine Editor, then remaining editors; update Studio/Jeeves compositions, install manifests and reusable viewer. Preserve .cs one command per line, .tmpl layout, existing cp and validation.
- [ ] Remove superseded routes, JS, handlers, writers, fallback branches, manifests and obsolete test fixtures in same coherent cutover. Inventory remaining references and justify each retained mechanism; do not delete user data or locked history.
- [ ] Audit and fix shared systemprompt resolution, Thinking and TER trace; verify Q/QC, authorization, error/cancel/completion behavior, no resolved secret leakage.
- [ ] Complete MCP and #T routine vertical, including automatic parent binding and fresh result publication; preserve explicit tool grants and bounded loops.
- [ ] Update regression source, contracts/applicability docs, worklist and handover. Review diff and dependency closure; no autonomous runtime tests. Operator runs test all and browser/live Ollama/MCP acceptance.
- [ ] Commit to coderunner; backup complete changed MetaModule packages to AIGMos-metamodules with exact source commit/blob provenance when authorized; SSOT remains AIGMos-1.9. System Library backup as applicable.

Status: owner design decision and proposed implementation ordering only. No source audit for this new projection yet, no runtime changes or tests. Exact existing command syntax, component paths and migration requirements must be derived from source, not invented. Earlier legacy-removal and tool-stage gates remain open where not verified.
