{
  "id": "#CTRCT:AIGMOS19:MODULES:BACKEND",
  "name": "MODULES / BACKEND",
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
              "id": "BEM-003",
              "requirement": "A Backend encapsulates reusable domain functionality, operations and any state that it explicitly owns. It is not a storage mount, input collector, presentation component, Expose implementation or independent command parser. A Backend need not be stateful or a separate service.",
              "source_file": "developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json",
              "source_record_ref": "BEM-003",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "BEM-004",
              "requirement": "All ordinary AIGMos-facing invocations of Backend operations by humans, bots, UI and Runtime automation use the existing registered CS command surface. Command owns command grammar, argument binding and dispatch to the declared Backend operation; Backend owns domain validation and execution. There is no second AIGMos command authority. Internal implementation calls and explicitly permitted direct external communication are not a second CS surface.",
              "source_file": "developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json",
              "source_record_ref": "BEM-004",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "BEM-005",
              "requirement": "Preserve the originating trusted identity and scope across the CS-to-Backend binding. AccessCore enforcement is at the existing CS boundary when selected and active; structural ownership restrictions apply also without AccessCore. No discovery, manifest, provider result, module identity or direct external channel grants AIGMos command or data authority.",
              "source_file": "developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json",
              "source_record_ref": "BEM-005",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "BEM-006",
              "requirement": "Backend-owned domain state and any canonical data access obey the declared ownership and public STATE/DWH or applicable authorized adapter/target contracts. Private engine state is not free authority to mutate system roots or another module's state. No new symbol family; no mandatory database or relocation of Panel instance state.",
              "source_file": "developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json",
              "source_record_ref": "BEM-006",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "BEM-007",
              "requirement": "Declare the callable operations and their typed input/output boundaries, including collections or multiple named ports where required. Results and errors follow existing CS internal outcome/CSo and Error contracts; use explicit validated domain results and do not invent a replacement transport response envelope. External/provider data does not become executable or authoritative by itself.",
              "source_file": "developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json",
              "source_record_ref": "BEM-007",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "BEM-008",
              "requirement": "Reuse common module discovery, admission, registration, enable/disable, removal and cleanup. Registration or discovery alone does not initiate domain execution. Lifecycle hooks/resource ownership and stopping active work are declared where applicable; disable/remove stops or releases the owned runtime resources according to the common lifecycle contract. No mandatory process, polling loop or scheduler is implied.",
              "source_file": "developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json",
              "source_record_ref": "BEM-008",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "BEM-009",
              "requirement": "Use existing TER/Runner mechanisms for AIGMos workflow execution; a Backend may implement domain work but does not introduce a parallel AIGMos scheduler. Completion of a dependent operation means actual validated completion, not acknowledgement of enqueueing.",
              "source_file": "developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json",
              "source_record_ref": "BEM-009",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "BEM-010",
              "requirement": "Direct external communication by a Backend is permitted as a deliberate boundary outside normal CS/AccessCore mediation. Use the existing common external_communication declaration MEC-001–MEC-006. Declaration is neither a grant nor proof of enforcement; it does not authorize an alternate internal AIGMos invocation path.",
              "source_file": "developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json",
              "source_record_ref": "BEM-010",
              "provenance_class": "registered_development_decision",
              "status": "unlocked"
            },
            {
              "id": "BEM-011",
              "requirement": "Backend is a functional type, not a dependency/privilege class. Apply the existing module class matrix, explicit source-header deps/libs/target authority, manifest resource/communication declarations and selected build closure. Required external services remain dependencies; declaration of direct communication alone never relaxes the matrix. No System-to-System exception is inferred.",
              "source_file": "developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json",
              "source_record_ref": "BEM-011",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "BEM-012",
              "requirement": "A Backend is selectable and removable without a mandatory dependency on a Panel, View, Q, bot, external network stack or any particular domain engine. An unselected Backend and its exclusive dependencies are absent from selected builds. Dependencies actually required by an individual Backend remain explicit.",
              "source_file": "developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json",
              "source_record_ref": "BEM-012",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "BEM-013",
              "requirement": "The common module manifest type vocabulary must use the five current primitives and include the existing external_communication field. Backend operation binding is part of this shared registration/manifest contract, not a second Backend manifest or independent discovery system. Historical locked manifest versions remain interpreted with their own type vocabulary; migration is explicit.",
              "source_file": "developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json",
              "source_record_ref": "BEM-013",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            }
          ]
        },
        "properties": {}
      },
      "metadata": {
        "source_trace": "developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json",
        "authority": "development_evidence_not_cw_locked"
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
          "logical_role": "BACKEND",
          "implementation_member_status": "unmapped_no_identity_invented"
        },
        "properties": {}
      }
    },
    {
      "id": "COMMON_BINDING",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "A19_CONTRACT_BINDING_REF",
        "value": {
          "contract_ref": "#CTRCT:AIGMOS19:MODULES:COMMON_MANIFEST",
          "source_ref": "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json#/gap_reconciliation",
          "status": "candidate_binding_defined_runtime_unverified"
        },
        "properties": {}
      }
    }
  ],
  "metadata": {
    "source_document": "developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json",
    "source_requirement_ids": [
      "BEM-003",
      "BEM-004",
      "BEM-005",
      "BEM-006",
      "BEM-007",
      "BEM-008",
      "BEM-009",
      "BEM-010",
      "BEM-011",
      "BEM-012",
      "BEM-013"
    ],
    "review_status": "UNLOCKED"
  }
}
