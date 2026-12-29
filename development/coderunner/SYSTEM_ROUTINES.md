## Owner decision — native routine LIB and MetaModule namespace (2026-12-28)

See `developer/contracts/AIGMos_1.9_Routine_LIB_MetaModule_v0.1.0.json` (UNLOCKED). `#R` (RW) and `#R:system` (RO) use existing LIB, hierarchical directories and terminal `.cs` files, one CS command per line; omit `.cs` from symbolic addresses. `&` is a distinct ordinary STATE zero-based ordered array. Load a library routine explicitly with `cp #R:<name> &<name>`; run the active array only. MetaModule-owned routines use `&MM.<module>.` prefix, e.g. `&MM.chat.main`; Studio generates it and scopes the inventory. No duplicate library store or automatic synchronization between library and active array. `install all` prepares definitions only; explicitly start REST, then WebEngine. Latest owner clarification 2026-12-29; fresh development cutover only. This supersedes conflicting older development naming/storage examples, not locked contracts.

# System routine inventory — CodeRunner vertical

Status: UNLOCKED working inventory, 2026-12-24. Names are proposed logical routine IDs,
not claims of executable implementation or new canonical CS operations.

One file per owner in `system/library/routines/`; each contains multiple named routines.
The first dot-separated segment identifies the owning module, later segments identify
the operation hierarchy. Extension is physical only. Use existing CS, TER, QC, STATE,
DWH and AC; bind arguments and roles, not code in the runner. Editor projections call
these routines. Do not publish empty runnable lists or grant authority through a name.

## chat.json

- chat.session.list
- chat.session.create
- chat.session.get
- chat.session.close
- chat.history.get
- chat.history.summarize
- chat.history.clear
- chat.message.send
- chat.message.regenerate

## tools.json

- tools.definition.list
- tools.definition.get
- tools.definition.create
- tools.definition.update
- tools.definition.delete
- tools.definition.generate
- tools.arguments.get
- tools.arguments.update
- tools.schema.get
- tools.invoke

## roles.json

- roles.definition.list
- roles.definition.get
- roles.definition.create
- roles.definition.update
- roles.definition.delete
- roles.definition.generate

## routines.json

- routines.definition.list
- routines.definition.get
- routines.definition.create
- routines.definition.update
- routines.definition.delete
- routines.definition.generate
- routines.master.role.bind
- routines.step.add
- routines.step.remove
- routines.step.move
- routines.step.role.bind
- routines.step.arguments.bind
- routines.run.start
- routines.run.stop
- routines.run.status

## mcp.json

- mcp.instance.list
- mcp.instance.get
- mcp.instance.create
- mcp.instance.update
- mcp.instance.delete
- mcp.instance.tools.list
- mcp.instance.status.get

## metamodule.json

- metamodule.definition.list
- metamodule.definition.get
- metamodule.definition.create
- metamodule.definition.update
- metamodule.definition.delete
- metamodule.definition.generate
- metamodule.routine.bind
- metamodule.role.bind
- metamodule.tools.bind
- metamodule.mcp.bind
- metamodule.backend.bind
- metamodule.mount.bind
- metamodule.mount.unbind

## q.json — first backend

- q.model.list
- q.profile.list
- q.profile.get
- q.profile.create
- q.profile.update
- q.profile.delete
- q.inference.status
- q.inference.cancel

## Composition notes

- Chat Type Editor projects chat MetaModules: history, Q, roles, tools, MCP and one locked routine.
- The Routine Editor is one reusable projector, with full / embedded / compact presentations.
- Routine master role and step roles are distinct bindings. Role binding is not an AC grant.
- Generated tools, roles, routines and MetaModules are drafts; generating is not installing or running.
- Mutations and destructive operations such as history clear require their actual selected CS/AC boundary.
- System tool library initial candidates: deterministic math; timedate.now, timedate.format,
  timedate.convert, timedate.diff, timedate.add. These are tool definitions, not duplicated
  System routine names. No unrestricted eval or shell.
- Scope, exact arguments/outputs and mapping to existing CS must be resolved per vertical.
  Do not invent a second runner or rename existing canonical roots without reconciliation.

## Owner correction — tool roots and precedence

Physical paths and symbolic roots (case-sensitive as specified):

| Owner | Definition directory | Example symbol |
|---|---|---|
| System | `system/library/TOOLS/` | `#TOOLSsystem:math` |
| User | `library/TOOLS/` | `#TOOLS:mytool` |

System and user definitions are distinct namespaces. A user definition cannot shadow,
replace, delete or otherwise write into `#TOOLSsystem`. Identical leaf names do not
establish precedence or fallback. Ownership and the write boundary are enforced by the
actual adapter/selected AC path, not by the user interface. System tools are selectable
only through the installed composition and its permissions.

This is the owner's target naming decision. Existing runtime `#T:system:...` and
lowercase tool roots are still in place; reconcile them explicitly before migrating.
No automatic aliases, override behaviour or parallel registry.

## Owner decisions — Coder / Studio dogfooding and System Library (2026-12-24)

These decisions supersede conflicting earlier development notes. CodeRunner was a working name; the MetaModule is Coder. Existing branch, fixture paths and historical identifiers remain until an explicit migration. Coder is the full AIGMos vertical integration test, not a separate runtime. It authors routines, bot configuration (including roles, models and inference settings), prompts and tool bindings using reusable editors and its own explicit library mount. Studio is a subsequent MetaModule built using Coder, for composing further MetaModules. Both use the same system capabilities and normal CS/AC admission boundaries; neither receives special authority.

#R is the routine namespace; #R:system is the System routine library. A MetaModule may supply its own routines, reference System routines, or combine both. All use the existing Routine Engine. #P is the prompt namespace; #ROLE is singular and extensionless at the symbolic level. Reconcile #BOT and #T bindings with current canonical contracts before migration; do not introduce parallel registries. Earlier Q and TOOLS naming proposals require reconciliation with later owner decisions.

AIGMos system/library is the SSOT for reusable System definitions (routines, prompts, roles, bots, tools and libraries). The aggregate backup destination is https://github.com/Th3Hypn0tist/AIGMos-1.9-System-Library.git (main; public). Backup flows from AIGMos to this repository; no automatic reverse sync or runtime dependency. Preserve the System Library tree and provenance. The existing individual library backup destinations remain separately configurable. Single/all backup operations use the same restricted operator-authorized tool and reusable panel/projector. No secrets, private data, runtime state or unapproved third-party content may be published. Verify publication rights, especially S3D, before any push. Restore is a separate explicit operation. Normal System Library mounts remain R; authoring drafts does not grant System write access. No autonomous shell, tests, git or execution by bots.

Acceptance: Coder produces reusable routines and definitions; Studio consumes them to compose new MetaModules; subsequent improvements benefit both without duplicated execution or permission mechanisms. Human admission remains required. These are owner requirements, not claims of implementation or canonical validation.


## Latest owner clarification — 2026-12-25

Read [ROUTINE_COMPOSITION.md](ROUTINE_COMPOSITION.md) for the authoritative current development decisions (supersedes conflicting earlier planning). Routine = ordered CS OneShot list; nested routines allowed; no user wait. Studio original .tmpl is System Library RO; WebEngine static projection permits JS interaction. Studio exports only .tmpl; AI proposal uses one linter, three total attempts, exact previous result + error, preview then separate user acceptance. Owner baseline 320/320 passed. Planning/audit only before further implementation.


## MetaModule backup — owner decision 2026-12-25

Aggregate one-way backup target: https://github.com/Th3Hypn0tist/AIGMos-metamodules (main; public). AIGMos remains SSOT. Preserve the original checkout-relative library/metamodules and selected System Library definition paths; never publish runtime state, credentials, conversation histories, machine configuration, private evidence or unapproved third-party content. No reverse sync, automatic restore or runtime GitHub dependency. A future independent Backup Editor MetaModule should reuse the selected operator-authorized backup operation for single/all MetaModule and System Library backups; do not create a second backup engine.

Initial verified snapshot: source 63dc4a983f5b58274b7fed45aa194b96aa378f47, backup commit a130d6fbd9206038c60b4ba6742735745305d0ad. All 32 copied blobs match the source, including all five present package directories (coder, layout_editor, routine_editor, prompt_editor, studio), selected .tmpl, Coder prompts/routines and CodeRunner role definitions. The manifest is backup metadata, not canonical admission or proof of a complete Studio. No runtime tests executed. Additional editor packages are backed up when they actually exist; missing implementations are not manufactured for backup.

## Owner clarification — clean development-instance cutover (2026-12-28)

**PRESERVE_USER_DATA = FALSE for this development cutover.** The owner explicitly waived preservation of old runtime user data. This supersedes earlier preservation/migration requirements in worklists and handovers. Do not develop or retain legacy readers, migration utilities, dual stores, aliases or fallback paths merely to preserve old installations. Remove replaced code/data formats and update tracked package definitions, system routines, manifests, BOT/TER references and fixtures together. Acceptance uses a fresh development instance with the new definitions, `install all`, and explicit REST then WebEngine startup. Any old local runtime data may be discarded by the operator; no automatic deletion of volumes, databases, configuration or unrelated files on boot. Repository source, locked contracts, access/validation boundaries and one-way source backup obligations remain protected. NO_AUTONOMOUS_TESTING remains in force.
