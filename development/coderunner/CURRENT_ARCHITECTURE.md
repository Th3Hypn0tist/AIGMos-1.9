# Current architecture decisions — 2026-12-26

Status: owner-approved development direction; UNLOCKED, not a modification of pinned contracts. Supersedes conflicting historical planning.

- Q alias identifies provider (type, endpoint, connection configuration); model selection is independent per chat. Model profile owns model identifier, context, load and generation settings; editors reference the same definitions, not copies. Switch model without runtime restart or history reset.
- #WEB is static web content consumed by StaticHTML. #SITE is the .tmpl GUI definition consumed by WebEngine; selected SITE targets may be independent. No #WEB intermediary or second persistent hierarchy for WebEngine. Inspect legacy imported contracts and reconcile explicitly before implementation; do not silently modify locked contracts.
- MetaModule is a complete directory owning its definitions and scoped symbolic memory as applicable. Shared System Library definitions have explicit ownership; distinguish package originals from installed definitions and avoid dual writable SSOT. Studio composes independent editor MetaModules; Layout Editor is the visual binder and exports .tmpl only.
- Routine = .cs, one registered OneShot CS command per line. Nested routine composition, QC completion, bounded retries and bot TOOL loops use existing CS/TER mechanisms; audit actual closure. CS works directly, TOOL is bot-facing. Use cp, not duplicate state.copy; event.emit retained. No parallel workflow engine.
- Web first, normal Expose/WebEngine, shared TUI/WebGUI/Style projections. Every completed capability also composed into Jeeves. Tool/MCP before model-callable chat integration.
- Local Q may operate without AC; active AC requires normal authorization. Separate trusted LAN development login from public static access; HTTP does not protect credentials in transit. No arbitrary public CS mutation.
- Study external workflows and failure modes only, never copy code. No new dependencies, duplicate registries, autonomous tests or cloud code execution. Owner runs tests. Complete changed MetaModule packages backed up with provenance, no private data.

Owner approved the conflict resolutions in the preceding audit with the explicit #WEB/#SITE correction. Exact schemas, migration and existing implementation/contract compatibility remain to be verified.
