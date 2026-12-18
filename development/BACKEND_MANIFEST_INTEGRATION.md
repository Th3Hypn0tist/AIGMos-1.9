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
