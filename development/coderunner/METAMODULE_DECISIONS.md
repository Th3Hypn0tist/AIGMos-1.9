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
