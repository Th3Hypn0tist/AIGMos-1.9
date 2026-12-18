# Backend/common manifest integration — checkpoint 0.1.0

Date: 2026-12-18. **UNLOCKED.** Source baseline: `dev/q-qc-runtime` commit `a087d9f6f5515360bc872ff268fb1dd3a2a9992e`; all 401 upstream blobs verified byte-for-byte before changes. This increment does not use or merge `impl/hardcore-state`.

## Existing functionality retained

Actual `AIGMos.py`, BOOT, HC, CS, TER, STATE, INPUT, EXPOSE, AC, IAM, DWH, Q/QC, command/adapter/panel code and the selected local CP foundation remain in place. No alternate module loader, command parser, scheduler or access boundary. Baseline native run: 289/290; `HC.TER.symbol_names` was testing one scheduler tick despite a retained, stopped runner. Corrected the test to check event admission and then exercise a complete cycle; no TER engine code or acceptance invariant changed.

## Spec integration

The eight canonical Model/README files and six developer contract/audit/fixture files from `spec/backend-module-0.1.0` (`d2680a791e8485477f94a974082997eb62e9c9bc`) have been reconciled onto the runtime baseline. The canonical shards were unchanged from the branches' common ancestor before integration. Overlapping development documents are reconciled, not overwritten. Spec-branch D-016/D-017 were numbered D-025/D-026 in human development notes to retain existing runtime D-016/D-017 through D-024; original immutable source references retain their own revision context and BEM/MEC/CMM identities.

## Implemented stage: selected build metadata preflight

`system/lib/build/module_manifest.py` reads the pinned common schema and its two offline reference documents, checking Git blob identities. It handles only the pinned schema vocabulary, with strict JSON parsing (including duplicate member and non-finite value rejection), duplicate surface/resource identity and communication detail checks. No external runtime dependencies. It is not a general JSON Schema implementation.

`Snapshot.select(..., manifest_spec=ManifestSpec(repository_root), manifest_paths={owner: captured_module_json_path, ...})` invokes preflight after the existing source dependency validator. Selected module owners must each have an explicit captured `module.json` matching owner and class. Header projections are checked against the selected source graph; Backend operation bindings require the declared selected operation and explicit required dependency in that same graph. The selected communication inventory contains declaring module identity and full surface metadata, plus manifest source hashes. Unselected module manifests do not contribute surfaces. The builder report explicitly says `partial_preflight`, `admission: not_performed`, and `communication_implementation_evidence: unverified`.

This candidate CP preflight uses the existing Snapshot's captured `system/` tree and explicit owner path mapping; it adds no filesystem discovery or USER-root implementation. The existing pre-manifest local development profile remains source-closure-only. A manifest-selected report cannot be emitted while admission remains incomplete. Neither path establishes network isolation or production permission.

## Evidence

- Native `AIGMos.py --root <fresh isolated fixture root>` / `test all`: **297/297**, CPython 3.12.16; 290 existing cases (one test setup corrected), seven new BUILD cases including all 22 schema fixtures and 24 class-matrix cases exercised against the existing dependency validator. Network-free local config with `config/exposes.json` containing `{"boot_order": []}`.
- CW model 0.6.7: pinned CW_CORE_v1.6.0; spec lint 2.1.0 PASS (0 errors), CW validator 2.5.0 READY (0 findings). This is structural validation, not runtime conformance.

## Next mandatory gates

1. Inventory actual selected modules, including the root and exact existing registration bindings. Declare real `module.json` manifests based on verified source/ownership; do not generate empty communication declarations for unverified implementations.
2. Resolve and verify artifact/export, typed interface, lifecycle cleanup, target, optional/non-code dependencies and protocol-specific destination references. Extend existing selected source/ownership model to user roots. No privilege expansion; actual System→System/AIGM User→AIGM User prohibited unless explicitly allowed by the contract (shared Hardcore/system library APIs have their existing separate rules).
3. Wire verified module declarations to the existing registries and CS/AC boundary. Prove enable/disable/remove/update cleanup with real Backend operations and TER completion, without a new loader or independent runtime. Capture actual direct communication evidence separately; declaration is not enforcement.
4. Exercise selected CP and MP target builds, live providers, release/owner acceptance and migration parity. Do not mark LOCKED or merge main until the applicable gates are met.

## Checkpoint 0.1.1 — actual BASIC and MEM bindings (2026-12-18)

Parent `e78dda9dc5eabdde0758647957ff97634a83e0e6` is the preceding integration commit, verified against the complete Git tree. Retain the grouped existing `BASIC` command owner and `MEM` adapter owner; no relocation or replacement of their Python implementation. Concrete `module.json` and local `bindings.json` metadata now cover both actual module owners of the existing minimal `ROOTS` profile.

The CP Build Tool resolves explicit selected Python artifact/export declarations (including direct class methods); for commands it uses the existing `command_name_from_source` function. Selected source ownership and source-header projection are required. It resolves candidate module-local `bindings.json#/...` references from captured manifest-declared resource bytes only, with pointer/identity and explicit input/output port shape checks. It reports source and resource hashes. Command/Backend `provides` must match entrypoint names. This is a bounded candidate CP serialization; neither JSON Pointer placement nor the descriptive type references establish a universal language ABI, runtime type validation or a second canonical contract authority.

The existing `local_profile.selection(..., manifest_spec=...)` now selects the two real manifests for the minimal CP or legacy MP-target source closure. Full local/onboarding/interactive profiles deliberately remain incomplete, and `Snapshot.emit` still rejects a partial manifest preflight. The ordinary pre-manifest local development profile is unchanged. The real local CP BOOT test inspects the existing registry and MEM mount **only within the native fixture**: exact command paths, actual handler/factory provenance and effects, actual adapter profile and method correspondence, volatile reads/writes and existing mount cleanup. No new runtime registration mechanism or security permission is introduced.

### Evidence and remaining structure gaps

- Native suite 299/299 on CPython 3.12.16; two additional BUILD cases (static fail-closed and actual MINIMAL manifest+BOOT correspondence). CP-hosted MP **selection** verified, not MP hardware. CW 0.6.7 still READY, 0 findings; no canonical Model change.
- `BASIC`: ten actual commands; no direct communication in the binding modules. Delegated STATE/TER/EXPOSE access remains governed by existing composition and authority. Exact injected non-code dependencies and executable cleanup/admission are separate gates.
- `MEM`: four schema entrypoint bindings plus actual release binding. Registry's `create_adapter` factory and `storage`, `navigation`, `atomic_tree` profiles (including both `list_symbols` and `list_entries`, and `replace_tree`) exceed the v0.1.0 adapter binding vocabulary. The true factory and profiles are preserved as local correspondence evidence, not silently mapped to a startup hook or an independent ABI. A versioned common adapter binding correction is required before readiness.
- `HELP` has explicit `/help` alias registered outside `register_source`; `EXPOSE_CONTROL` deliberately reuses `bind_action` from another source in the same owner. Reconcile alias and binder-versus-handler correspondence without creating duplicate implementations. `STATIC_HTML`, `CS_VIEW`, `VIEW_ENGINE`, `VIEW_MENU_HOST` are provisional ownership groups and must not be blindly classified as functional module types. For `IMPORT.CODE`, `SQLITE`, `TEST` and remaining modules, verify actual external boundary and resource ownership before authoring declarations. Q is not selected in the local profile; its existing service/worker/provider composition must be classified from actual dependencies, not renamed by functional resemblance.

Machine-readable inventory and checks: [manifest binding inventory](../developer/audits/AIGMos_1.9_Manifest_Binding_Inventory_2026-12-18_v0.1.0.json). Keep UNLOCKED, no main integration or production admission claim.

## Checkpoint 0.1.2 — versioned adapter binding and real FILE/EXPOSE_CONTROL (2026-12-18)

Parent `fd11df51d4b1195a3c9f72f2746c47e93b5b7edb`. [CMM v0.1.1 delta](../developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.1.json) derives V2 from pinned V1, changing only the schema/protocol identity and adapter entrypoints. CMM-010–012 retain the actual registered name, factory, selected profile identities, unique method bindings and runtime-managed close reference. The existing sealed AdapterRegistry is the method authority; shared methods are bound once. The existing host composition uses the same local extension-profile declaration as preflight. Unknown profiles, incomplete/extra method sets, duplicate names, absent release or mismatched artifacts fail closed. V1 remains historically parseable; active V1 adapter selection requires explicit migration.

- BASIC and MEM use V2; MEM resolves factory + seven methods, with no second close binding.
- FILE binds its actual CP factory + six methods and declares four conservative local filesystem boundary surfaces (directory handle, document read, replace and delete). These are not network endpoints, nor proof of isolation. Concrete deployment destination/config and independent boundary evidence remain open.
- EXPOSE_CONTROL binds the existing three CS entrypoints; `expose.stop` reuses `start.bind_action` as verified in the actual native registry. Expose owns transport and lifecycle, not these three command binders.
- The combined CP selected manifest inventory now contains four owners; ordinary host registration is unchanged. CP-hosted MP selection of BASIC/MEM is checked; FILE's CP-only source rejects MP selection. No physical MP test.
- Native suite 302/302 on CPython 3.12.16; three additional BUILD cases check fail-closed V2, actual FILE read/write/cleanup and existing Expose command provenance. Independent Draft 2020-12 schema validation passed both schemas and all four real manifests (development-only tool). CW 0.6.9 with unchanged pinned CW_CORE_v1.6.0: spec lint PASS, zero errors; validator READY, zero findings.
- SQLite is not falsely represented as its raw adapter factory: the current trusted host registers a wrapper that captures deployment root. Resolve wrapper binding and ownership before claiming exact correspondence. HELP, other existing sources and Q/Backend selection remain open. No new Backend implementation, lifecycle admission or external enforcement claimed. `Snapshot.emit` still rejects partial preflight.

Machine-readable evidence: [adapter binding V2 audit](../developer/audits/AIGMos_1.9_Adapter_Binding_V2_2026-12-18_v0.1.0.json). Keep UNLOCKED; no main merge.
