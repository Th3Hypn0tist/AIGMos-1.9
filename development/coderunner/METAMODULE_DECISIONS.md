## Owner decision — native routine LIB and MetaModule namespace (2026-12-28)

See `developer/contracts/AIGMos_1.9_Routine_LIB_MetaModule_v0.1.0.json` (UNLOCKED). `&` routines use existing LIB, hierarchical directories and terminal `.cs` files, one CS command per line; omit `.cs` from symbolic addresses. Routine body is a zero-based ordered array. MetaModule-owned routines use `&MM.<module>.` prefix, e.g. `&MM.chat.main`; Studio generates it and scopes the inventory. No parallel persistent routine store. `install all` prepares definitions only; explicitly start REST, then WebEngine. Exact path grammar and migration remain audit gates; no runtime changes or tests. This supersedes conflicting older development naming/storage examples, not locked contracts.

> **Owner reaffirmation — 2026-12-28:** Read [ORIGINAL_WEBENGINE_ARCHITECTURE.md](ORIGINAL_WEBENGINE_ARCHITECTURE.md) first. Original architecture restored as audit baseline: WebEngine = #SITE + STATE; panels use WebGUI and one canonical REST Expose; MetaModules own application routines, EXP and bindings. No application-specific WebEngine backend. Expose management is a MetaModule. Jeeves Routine Editor exposes the actual active routine closure and TER trace using the shared FlowChart mechanism. The correction worklist in that document takes precedence over conflicting older development notes, not canonical contracts. Implementation and owner acceptance pending.

# MetaModule development decisions — 2026-12-25

- MetaModules are declarative packages owning their routines, prompts, runner/event bindings, symbolic memory and chat composition. Studio composes MetaModules. WebEngine is the primary projection.
- An `&` routine is a `.cs` file with one CS command per line, executed in line order. JSON arrays are legacy definitions, not the target routine format.
- Use the existing universal `cp <src> <dst>` primitive. `state.copy` is redundant and must not be introduced into new definitions.
- `event.emit` is explicitly approved and retained.
- Audit CS commands by functional redundancy, not by mechanically restoring the historical command list. Do not invent editor-specific commands or parallel runtime mechanisms.
- Shared operations use existing primitives; shared definitions belong in System Library, package-specific definitions remain owned by the package.
- Process packages individually, starting with Coder. Verify current command and installer support before migration. No implicit grants, autonomous execution or publication.

Status: owner decisions recorded; existing routine files and installer have not yet been migrated. Other command changes remain unapproved pending audit.

## Owner clarification — clean development-instance cutover (2026-12-28)

**PRESERVE_USER_DATA = FALSE for this development cutover.** The owner explicitly waived preservation of old runtime user data. This supersedes earlier preservation/migration requirements in worklists and handovers. Do not develop or retain legacy readers, migration utilities, dual stores, aliases or fallback paths merely to preserve old installations. Remove replaced code/data formats and update tracked package definitions, system routines, manifests, BOT/TER references and fixtures together. Acceptance uses a fresh development instance with the new definitions, `install all`, and explicit REST then WebEngine startup. Any old local runtime data may be discarded by the operator; no automatic deletion of volumes, databases, configuration or unrelated files on boot. Repository source, locked contracts, access/validation boundaries and one-way source backup obligations remain protected. NO_AUTONOMOUS_TESTING remains in force.
