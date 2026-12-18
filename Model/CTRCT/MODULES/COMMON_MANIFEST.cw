{
  "id": "#CTRCT:AIGMOS19:MODULES:COMMON_MANIFEST",
  "name": "MODULES / COMMON MANIFEST AND LIFECYCLE",
  "entity_type_ref": "contract",
  "status": "unlocked",
  "members": [],
  "properties": [
    {
      "id": "REQUIREMENTS",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "A19_DECLARED_REQUIREMENTS",
        "value": {
          "requirements": [
            {
              "id": "CMM-001",
              "requirement": "One versioned common module.json for every module; use the prior required fields, explicit lifecycle/dependency/projection metadata and the existing MEC-001–006 external_communication schema. The separate type vocabulary is resolved from BEM-001; no Backend-specific manifest or implicit legacy alias.",
              "source_file": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json",
              "source_record_ref": "CMM-001",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "CMM-002",
              "requirement": "Select the primitive-specific entrypoint shape by type. Command entries are exact registered CS command names; Backend entries are module-local operation identifiers with declared implementation and typed interface references. No Backend operation is automatically a CS command. A Command that calls a Backend declares the operation binding; exact name/implementation correspondence must be verified against registry/source, not inferred from filenames.",
              "source_file": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json",
              "source_record_ref": "CMM-002",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "CMM-003",
              "requirement": "Resolve interface_ref against the pinned operation/argument/data contract (empty input/output explicitly where none). Resolve binding artifact_ref and export against declared package sources. Use the existing CS context, internal outcome, CSo, Buffer and Error contracts; implementation language ABI is the selected runtime adapter's concern, not a second universal protocol.",
              "source_file": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json",
              "source_record_ref": "CMM-003",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "CMM-004",
              "requirement": "Reuse the selected extension lifecycle states discovered, validated, loaded, enabled, disabled, error, removed. Discovery is metadata-only; validate manifest, dependencies, target, binding identity and permissions before loading. Register only declared entries; admit invocations only when enabled. Loading/registration is not domain execution. Disable closes admission and completes declared cancellation/stop/cleanup of owned active entities before successful disable; removal requires the cleanup plan. Fail closed on failure, never report successful removal while owned active work remains. The same admission/cleanup gates govern update/reload; validate the candidate and preserve owned state unless an explicit migration or deletion is authorized. No new update scheduler or implied rollback.",
              "source_file": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json",
              "source_record_ref": "CMM-004",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "CMM-005",
              "requirement": "Stateless modules need no lifecycle handlers or runtime resources; declare [] and cleanup plan. Active resource/instance ownership and release are explicit; runtime-managed resources are released by runtime, module-managed by declared release binding. Multiple instances, asynchronous operation completion and concurrency constraints derive from operation/ownership contracts and target runtime; no generic Backend thread, queue, process, instance root or scheduler.",
              "source_file": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json",
              "source_record_ref": "CMM-005",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "CMM-006",
              "requirement": "Functional type does not determine dependency class. Resolve every required or selected optional provider and enforce the existing class matrix fail-closed. Unapproved same-level edges are denied, including System→System and AIGM User→AIGM User. Composition over shared Hardcore APIs is not a hidden-dependency exemption: a Command bound to a specific Backend has an explicit dependency even if a resolver dispatches the call. A direct external surface is declared, not authorization; required external providers still count as dependencies.",
              "source_file": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json",
              "source_record_ref": "CMM-006",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "CMM-007",
              "requirement": "Source headers remain the only authored authority for code deps/libs/target. Manifest requires/optional_requires entries with source_header origin are derived/verified against those headers. Non-code resources and service/config bindings use explicit manifest declarations. provides/target_requirements are derived declarations where the sources supply them; no competing independent edit authority. Validate direct edges, transitive closure, conditions, class and target separately.",
              "source_file": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json",
              "source_record_ref": "CMM-007",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "CMM-008",
              "requirement": "Maintain legacy Output policy/validation by explicit responsibility migration into Command effects, with reusable engine extraction only when needed. Historical manifests and pins are not reinterpreted as new module types. View composition is a separate artifact; a Panel binds a component implementation, not a View template. No silent type rename or widening of rights.",
              "source_file": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json",
              "source_record_ref": "CMM-008",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "CMM-009",
              "requirement": "Validate common structural schema, declared provider/binding references, lifecycle/resource and communication evidence separately from runtime conformance. CW readiness of declared canonical structure is not an implementation certification; admission must fail when an obligatory reference or selected dependency is not resolved, and absent evidence remains unverified.",
              "source_file": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json",
              "source_record_ref": "CMM-009",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "CMM-010",
              "requirement": "The adapter entrypoint binding declares the exact registered adapter name, factory artifact/export, selected profile identities and one implementation binding for each required public instance method. Resolve profile identities against the selected existing AdapterRegistry profile definitions; method identities are the union of the selected profile methods and mandatory lifecycle methods. A method shared by profiles has a single implementation binding. A profile declaration is not a permission grant. No inference from method presence or alternate adapter registration.",
              "source_file": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.1.json",
              "source_record_ref": "CMM-010",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "CMM-011",
              "requirement": "The adapter provides projection matches its selected profile identities. Distinct selected module owners cannot claim the same adapter registry name. Validate factory and method bindings against selected owned sources and existing trusted composition. The runtime mount/adapter owner retains creation and close responsibility; each adapter declares its runtime-managed instance resource and release reference to the single declared mandatory close method (no second authored implementation binding for close). Other owned resources follow CMM-004/005; no implicit persistence deletion.",
              "source_file": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.1.json",
              "source_record_ref": "CMM-011",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "CMM-012",
              "requirement": "Interpret V1 and V2 by explicit protocol. Preserve V1 structural semantics and historical pinned source; do not silently infer factory/profile bindings for V1 adapters. V2 derives the common schema from V1, changes only schema identity/protocol and adapter entrypoints; all other functional types, communication fields, dependency rules and lifecycle requirements are inherited. A V1 adapter must be explicitly migrated before active V2 adapter preflight.",
              "source_file": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.1.json",
              "source_record_ref": "CMM-012",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "CMM-013",
              "requirement": "An explicitly registered alias is a distinct exact CS entrypoint in the selected V2 manifest. Its referenced local interface descriptor declares alias_of, naming a non-alias primary command in the same module. All other interface fields except the operation identity are identical; implementation and optional Backend operation binding match the primary. No alias chain, implicit name derivation, alternate execution path or authority grant. The existing trusted registry must bind the same handler, redaction and effect to both names. The candidate CP static checker recognizes only the existing explicit straight-line register_source and register pair with the same handler name, registry and literal effect; other binding patterns require separate explicit evidence. Source evidence is not runtime execution proof. V1 structural semantics are unchanged and V1 alias preflight does not infer a V2 binding.",
              "source_file": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.2.json",
              "source_record_ref": "CMM-013",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            }
          ]
        },
        "properties": {}
      },
      "metadata": {
        "source_trace": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json",
        "authority": "development_evidence_not_cw_locked"
      }
    },
    {
      "id": "BINDING",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "A19_COMMON_MANIFEST_BINDING_REF",
        "value": {
          "manifest_contract_ref": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json#/schema",
          "dependency_policy_ref": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json#/dependency_policy",
          "lifecycle_ref": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json#/lifecycle",
          "semantic_checks_ref": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json#/semantic_checks",
          "primitive_contract_ref": "#CTRCT:AIGMOS19:MODULES:MODULE_PRIMITIVES",
          "communication_contract_ref": "#CTRCT:AIGMOS19:MODULES:EXTERNAL_COMMUNICATION",
          "dependency_classes_contract_ref": "#CTRCT:AIGMOS19:MODULES:MODULE_DEPENDENCY_CLASSES",
          "backend_contract_ref": "#CTRCT:AIGMOS19:MODULES:BACKEND",
          "active_adapter_binding_delta_ref": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.1.json#/schema_delta",
          "adapter_manifest_protocol": "AIGMOS_MODULE_V2",
          "command_alias_clarification_ref": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.2.json#/requirements"
        },
        "properties": {
          "binding_status": "candidate",
          "implementation_status": "unverified"
        }
      }
    },
    {
      "id": "CONTRACT_ROLE",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "A19_CONTRACT_ROLE",
        "value": {
          "category": "MODULES",
          "logical_role": "COMMON_MANIFEST",
          "implementation_member_status": "unmapped_no_identity_invented"
        },
        "properties": {}
      }
    }
  ],
  "metadata": {
    "source_document": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json",
    "source_requirement_ids": [
      "CMM-001",
      "CMM-002",
      "CMM-003",
      "CMM-004",
      "CMM-005",
      "CMM-006",
      "CMM-007",
      "CMM-008",
      "CMM-009",
      "CMM-010",
      "CMM-011",
      "CMM-012",
      "CMM-013"
    ],
    "review_status": "UNLOCKED",
    "adapter_binding_delta_source": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.1.json",
    "command_alias_clarification_source": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.2.json"
  }
}
