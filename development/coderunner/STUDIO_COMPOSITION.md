# Studio MetaModule composition — owner decisions 2026-12-25

Status: UNLOCKED development guidance; supersedes conflicting earlier Studio/Coder planning. No runtime changes.

- Studio is the composite MetaModule for the complete development environment. The current Studio layout editor becomes the independent Layout Editor MetaModule; Coder capabilities are included in Studio, not a separate development environment.
- Every editor is its own reusable MetaModule. Studio composes them; it is not their runtime parent, owner or required dependency. Layout Editor is the visual MetaModule Binder: it composes existing MetaModules and their presentation in .tmpl, not their internal logic. The same mechanism applies to other composite MetaModules.
- Initial Studio .tmpl, routines and prompts are hand-authored in System Library, protected originals, using existing formats and installation mechanisms. Installed resources become available to other consumers through existing mechanisms; editors only author/manage editable definitions. No editor is a bootstrap prerequisite. No new registry or installer.
- Deliver all editors as one usable implementation increment after shared structural/contract audit. Internal dependency order remains; Tool and MCP precede Chat. Include project Symbolic Memory and isolated chat histories. Exact navigation, module identities, manifest composition/binding and migration paths must be reconciled with existing contracts before coding.
- TOOL is a bot-facing tool definition that can be passed in a routine with a loop, not a mandatory CS binding layer. CS works directly. Routine accepts only OneShot CS commands and can invoke another routine. Preserve three-attempt .tmpl proposal/lint flow and exact result/error retry payload; audit actual loop placement and command bindings, do not invent primitives.
- Layout Editor exports only .tmpl. Studio is composed using the same mechanism it provides. WebEngine remains static #SITE projection with JS interaction; protected selected action ingress remains separate.

No canonical contracts changed. Planning only; no tests run.

## Package ownership clarification (2026-12-25)

Every MetaModule is a complete directory of its owned definitions, including its install plan, views and any actual owned routine, prompt, role, tool or other definitions. A `.tmpl` is only its presentation/composition definition. System Library is the provisioned destination/compatibility source for shared symbol access; it does not substitute for the owning package. Studio references other complete packages, not just their `.tmpl` files. Existing platform services are explicit dependencies, not duplicated package implementations. No new CW semantics or implicit installation.

## Latest agreement

Chat capabilities belong to generic chat instances, not Jeeves or Studio. Chat Editor is independent MetaModule composed by Studio; binds identity/history, role, model alias/profile, prompts, tools, MCP, routines/events/runners, memory and optional operator capabilities. Reuse existing editors, do not duplicate ownership. Jeeves is a selected chat projection plus generic SymbolViewer for history; existing CS composer, navigation, context and runtime controls are reusable selected components, not separate chat runtime. Remove structural editor routes from Jeeves only after Studio replacements work. Layout Editor owns .tmpl composition; Chat Editor owns binding authoring, not layout. Preserve history and existing role. Unsloth parity backlog applies to every chat, not Jeeves-specific code.
