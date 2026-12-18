# AIGMos 1.9 Canonical Wireframe

**2026-11-28 CURRENT SESSION HANDOFF:** [read the complete CW handoff](../developer/handovers/AIGMos_1.9_CW_Handoff_2026-11-28_v0.1.0.md) or [machine-readable JSON](../developer/handovers/AIGMos_1.9_CW_Handoff_2026-11-28_v0.1.0.json). The sharded Model is UNLOCKED; official CW validation not run.

This is the first **actual sharded CW project** in the AIGMos-1.9 repository. Before this commit the repository had **zero .cw files**: only development JSON documents, candidate CCF-shaped drafts, architecture notes and audits. Those are historical evidence, not the active CW composition.

## Canonical entry point

`Model/model.cw` (the sharded CW root) + its explicit `shards` closure: `75` `#CTRCT` Nodes, `16` `#LOGIC` skeleton Nodes and `10` `#ABS` Nodes (candidate 0.6.10).

- Contract Ruleset semantics live in CCF/Core: `contract.members` lists canonical scope; it is not source-code implementation correspondence.
- A Contract without established #LOGIC member has `members: []` rather than a guessed implementation.
- Every normative source decision is preserved as an ID + exact development decision text in one Contract's RULESET_DATA Property. This **does not mean** that the generic RULESET_DATA validator proves the behavior; direct behavioral Ruleset/Function formalization is a follow-up.
- Earlier `developer/canonical/*.json` snapshots remain for audit/history, but **do not import or compose them alongside Model/model.cw**.
- `Model/model.cw` is the source for StructureTree and validator projections once supported tooling validates the model; no parallel hand-maintained Node inventory is authoritative.

## Abstraction topologies

- `#ABS:AIGMOS19` selects the architecture hierarchy. Existing CS, Error, Logging and BOOT logic nodes are reused. INPUT, STATE, Trigger, Event, Runner and EXPOSE are new source-derived functional-role skeletons, replacing former leaf abstraction placeholders. No source-file or runtime correspondence is claimed.
- `#ABS:AIGMOS19:CONTRACT_NAVIGATION` selects a partial contract-navigation topology (36/72 contracts). Links do not change normative membership or establish dependencies. Complete coverage is a later source-audit task.
- Both use `abs` / `RULESET_LINK` with explicit topology selectors. No duplicate semantic entities. Build Tool is a System View, not a mandatory independent layer.
- The 0.1.0 inventory preflight is historical. New topology edges have only a limited structural preflight, not official CW validation.

## Source coverage

Sources: `developer/contracts/AIGMos_1.9_Decision_Baseline_v0.3.0.json` (79 entries), `developer/contracts/AIGMos_1.9_Config_Ownership_Parity_Delta_v0.1.0.json` (9), `developer/contracts/AIGMos_1.9_Build_CodeMarkup_Integration_v0.1.0.json` (7), `developer/canonical/AIGMos_1.9_Errors_Logging_CTRCT_First_v0.1.0.json` (22 earlier rules). The inventory covers **110 candidate requirements**, with **7 classifications as historical, superseded or deferred**. Details and source/exclusion ledger in `developer/audits/AIGMos_1.9_CW_Model_Inventory_Preflight_2026-11-27_v0.1.0.json`.

## Selected CW specification

Explicit opt-in: `CW_CORE_v1.6.0` (CCF 2.6.0 / NodeTypes 1.19.0 / Dependency Rules 4.4.0), pinned by content hash in the `Model/model.cw` specification_ref. It remains UNLOCKED.

Run the official validator from an adjacent CW repo checkout:

```bash
cd ../CW
python3 linter/cw_spec_lint.py --spec-set spec_sets/CW_CORE_v1.6.0.json --coverage
python3 linter/cw_validate.py ../AIGMos-1.9/Model --spec-set spec_sets/CW_CORE_v1.6.0.json --json
```

**This commit does not claim that command has been executed or that the package is READY.** A structural preflight and source coverage audit are included. Next: run validator, reconcile gaps, derive missing #LOGIC Nodes from contracts, and implement code mapping / runtime tests.

## 0.4.0 increment

The ESP8266 is the immediate deployment priority, not a replacement for the existing C6-N16 reference target contract. Scheduler, dependency and TER causal boundaries are source-derived roles; no executable runtime or exact API is claimed. CSo success projection has a normalized pure function body. See the incremental audit for reference evaluation and unresolved CW representation limits.

## 0.4.1 event classification correction

Emit and abort are Event semantics, not missing Function.logic primitives (user clarification 2026-12-01). CS and BOOT have owner-local abort Events and handler roles. G-003 remains open for actual execution termination, conditional causality and propagation, not a request for new logic primitives. No official validation or runtime verification has been performed.

## 0.5.0 storage and initialization increment

MEM and FILE adapter roles are navigable under STATE. TER owns its definitions, not the storage adapter. Three responsibility splits retain their original source records. BOOT initialization roles are derived from existing contracts; no concrete schema, firmware, source API or runtime acceptance is claimed.

## 0.6.0 reload and admission increment

TER reload is modeled as a shared responsibility with candidate/active selection, validation, commit/reject Events and trigger priming. Component-owned definitions are not duplicated. Admission and internal CS failure predicates have pure normalized bodies; the reload commit has one logical write. Neither establishes actual runtime atomicity or failure handling. G-011 tracks open synchronization, validation schemas and lifecycle details. ESP8266 remains the deployment priority.

## 0.6.1 ESP8266 deployment scope

Superseded by 0.6.2: the original deployment scope was incorrectly classified as an EXPOSE selection.

## 0.6.2 OSC direction correction

OSC in belongs to EXPOSE; OSC out does not. The empty EXPOSE selection in 0.6.2 is superseded by 0.6.3. The OSC out functional role is independent and visible in contract navigation pending the exact architectural owner. The common Hardcore mechanisms and C6 reference target remain unchanged. Two earlier source decisions are superseded by the versioned correction delta. No runtime configuration, module classification, firmware or source closure is inferred.

## 0.6.3 ESP8266 configuration access

OSC out remains outside EXPOSE. At least one EXPOSE interface is required for configuring control on the ESP8266 node. Interface choice, exact command surface and retention after configuration are open (G-013). The existing platform contract identity is preserved. No generic access to protected configuration is granted.

## 0.6.4 NodeManager serial-cs

NodeManager requires a host-side serial-cs client for node configuration via Serial EXPOSE. Node-side CS executes requests and retains authority; no parallel command implementation. OSC out remains independent. G-013 tracks exact framing, feedback/status, command scope, retention and verification. NodeManager's actual implementation location is not yet established in this repository.

## 0.6.5 common module manifest — external communication

D-025 / MEC-001–MEC-006: `#CTRCT:AIGMOS19:MODULES:EXTERNAL_COMMUNICATION` records the common manifest obligation, including explicit communication mechanism and conscious external boundary crossing. The [versioned manifest extension](../developer/contracts/AIGMos_1.9_Module_Manifest_External_Communication_v0.1.0.json) defines the proposed `external_communication` field. Historical pinned contracts and source dependency authority are preserved. The same contract is navigable from Core, System and User Modules without duplicating semantics. G-014 tracks remaining schema integration, evidence and validator/Build Tool work. No official CW validation or runtime verification has been performed for this increment.

## 0.6.6 Backend primitive and boundary

D-026 / BEM-001–BEM-013: the active functional type vocabulary is command, input, adapter, backend, panel. A19-022 is superseded; the original pinned specification and historical source records remain unchanged. The new [Backend contract](../developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json) separates shared domain engine responsibility from CS command binding; legacy Output effects migrate to Command and retain applicable effect constraints. `#CTRCT:AIGMOS19:MODULES:BACKEND` is navigable from System and User Modules. Common communication declarations remain authoritative in MEC; no privilege class, runtime parser, dependency exemption or implementation identity is invented. G-015 records open common manifest/ABI, lifecycle, dependency admission, migration and verification. The existing pinned CW_CORE_v1.6.0 context is unchanged; the project-provided older CCF/NodeTypes/Rulesets do not replace it. This increment records candidates; no official CW or runtime validation has been run.

## 0.6.7 Common manifest and CW preflight

CMM-001–009: [Common Module Manifest v0.1.0](../developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json) defines the single candidate common manifest binding, typed operation/command references, inherited lifecycle and fail-closed dependency class matrix. Backend uses that binding; no dedicated loader, parser, scheduler or cross-layer exemption. D-026 / BEM-G01–04 guide design reconciliation; concrete implementation/ABI and runtime correspondence remain open. The existing ESP8266 OSC contract member now references the OSC OUT Entity (precise Function selection retained under COMMUNICATION_SELECTION), as required by the pinned Node section reader. Official validator from CW commit cdd552e3c16d1d7afb58661347065eaea6543559 with the unchanged hash-pinned CW_CORE_v1.6.0 returned READY, zero findings, after the fix. Spec lint: PASS, zero errors. 22 manifest schema fixtures and 24 dependency matrix comparisons passed. Neither READY nor these tests prove runtime or locked status. See [preflight](../developer/audits/AIGMos_1.9_Common_Manifest_CW_Preflight_2026-12-18_v0.1.0.json).


## 0.6.9 Adapter binding delta

[CMM-010–012 / common manifest adapter binding delta v0.1.1](../developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.1.json): V2 declares the exact registered name, factory, selected registry profiles and unique required instance-method bindings. The already selected AdapterRegistry profile definitions remain authoritative; runtime ownership and close are retained. The historical V1 schema remains pinned, without inference of missing adapter bindings. Actual BASIC, MEM, FILE and EXPOSE_CONTROL sources are represented in partial static preflight. G-016 explicitly retains trusted host wrapper, remaining owner, interface/config, runtime admission and lifecycle work. This is a candidate model, not an accepted implementation.


## 0.6.10 Explicit command alias binding

[CMM-013 / common manifest v0.1.2](../developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.2.json) clarifies exact same-owner command alias correspondence via the existing selected interface reference. V2 manifest schema is unchanged. HELP retains its existing direct /help registration with the same handler and effect; no alias inference. SQLite's existing root-bound factory becomes a named owned method, not a new registration mechanism. IMPORT.CODE and development TEST use existing conditional composition. G-016 remains open for other wrappers/owners, complete resolution, production admission and lifecycle.
