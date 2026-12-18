# AIGMos 1.9 — Module paths

Owner correction, 2026-12-04. Applies to runtime implementation.

| Module type | System Module | User Module |
|---|---|---|
| Command | system/library/commands/ | library/commands/ |
| Adapter | system/library/adapters/ | library/adapters/ |
| Input | system/library/inputs/ | library/inputs/ |
| Backend | system/library/backends/ | library/backends/ |
| Panel | system/library/panels/ | library/panels/ |
| Expose | system/library/exposes/ | library/exposes/ |

All other System Module types follow system/library/<type>/; User Modules follow library/<type>/.

Expose implementations use the same root-parameterized discovery and registration pattern. HC.EXPOSE owns the interface binding mechanism; transport modules such as REST, Serial, Telnet and OSC IN are optional implementations. OSC OUT is not Expose. EXP remains a System Lib, not an Expose transport. The 2026-12-18 BEM-001 / D-026 delta supersedes A19-022: Backend replaces separate Output; legacy output effects remain Command responsibilities. Backend destination roots above are candidate placement, not a file relocation or runtime discovery claim.

System Modules and User Modules share the same implementation model, module-type directory layout, registration ABI, discovery mechanism and lifecycle. The installation root identifies System versus User origin; do not introduce separate module base classes, loaders or execution paths merely because the root differs. Use one registry implementation per module type for both roots. Discovery receives the source directory as an input; the same discovery and registration logic handles system/library/<type>/ and library/<type>/. Preserve source-root provenance for dependency validation. The selected composition supplies the roots and approved modules; discovery alone does not grant execution rights. Duplicate identities must not silently override an existing registration.

Existing dependency-class restrictions and independent runtime authorization still apply. A module is not automatically eligible for relocation into the System root if its dependencies violate System Module rules.

HardCore mechanisms are not command or adapter modules. HC.CS parser, dispatcher, registry and outcome remain in system/cs/. Shared System Lib infrastructure remains separate under system/lib/. Adapter Registry is infrastructure, not an adapter module; its implementation path is system/lib/adapter_registry.py.

Tests remain under tests/. No compatibility copies or alternate module paths. Dependency declarations remain in source headers. Directory placement is not a permission grant and does not replace dependency-class validation. AIGM User Module classification remains distinct from ordinary User Modules; no additional path decision is inferred here.

All executable testing takes place on the target environment, not GitHub or the assistant's execution environment.

Migration: move the existing MEM adapter and native test command to System Module paths; move Adapter Registry to System Lib; update imports and the registry dependency category. Retain the same module identities and behavior. CW model remains UNLOCKED.

## Expose symbol root and listing — owner clarification 2026-12-04

The latest owner example selects `>` for the Expose symbol space (superseding the preceding tentative `<` suggestion). `>osc` identifies an incoming OSC Expose. `ls >` lists all registered Expose bindings and the actual IP/address and port on which each serves. Non-network transports report their own actual endpoint (e.g. serial device), rather than invented IP/port values. Registered but inactive bindings must not be presented as listening; actual bound endpoints are distinct from requested configuration. Expose instances and module factories are distinct. Listing is read-only and subject to existing CS access control. OSC OUT remains outside Expose. REST symbol mappings remain unchanged. Exact instance naming, output columns and non-network endpoint schema are implementation details pending review. No meaning is assigned to `<` by this clarification. Status: UNLOCKED.

## Core Module source root — owner decision 2026-12-05

Core Module implementations are collected under system/cm/<module>/. Current relocation: IAM, AccessCore, DWH and Q. This is a physical source-layout correction, not a change to dependency permissions, build selection or authority. HardCore mechanisms INPUT, STATE, TER, CS and EXPOSE remain in their current paths; BOOT, scheduler and shared System Lib remain separate. EXP remains system/lib/expressions.py. Adapters, command implementations and trusted composition remain system/library/. The structured STATE facility remains where implemented pending its separate extraction; no duplicate implementation or compatibility import paths.

## HardCore source root — owner decision 2026-12-05

The five HardCore mechanisms (A19-005) now live under system/hc/{cs,state,input,ter,expose}/. This supersedes previous references to their direct system/ paths. BOOT, config, scheduler, System Lib and Core Modules remain separate. No change to mechanism identities, dependencies, target selection or authorization. No compatibility copies.
