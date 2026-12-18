{
  "id": "#CTRCT:AIGMOS19:MODULES:EXTERNAL_COMMUNICATION",
  "name": "MODULES / EXTERNAL COMMUNICATION",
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
              "id": "MEC-001",
              "requirement": "Every module manifest, regardless of module type or SYSTEM/USER ownership class, must explicitly declare external_communication as an array of its direct external communication surfaces. An empty array declares none; omission is not equivalent to an empty array.",
              "source_file": "developer/contracts/AIGMos_1.9_Module_Manifest_External_Communication_v0.1.0.json",
              "source_record_ref": "MEC-001",
              "provenance_class": "registered_development_decision",
              "status": "unlocked"
            },
            {
              "id": "MEC-002",
              "requirement": "Every declared surface must identify how communication occurs: unique surface ID, initiation direction, transport, protocol, protocol operation, destination or explicit binding/configuration reference, purpose, outbound and inbound data categories, and managing owner. Non-applicable protocol operations must be explicitly marked; unknown communication details must not be silently treated as absent.",
              "source_file": "developer/contracts/AIGMos_1.9_Module_Manifest_External_Communication_v0.1.0.json",
              "source_record_ref": "MEC-002",
              "provenance_class": "registered_development_decision",
              "status": "unlocked"
            },
            {
              "id": "MEC-003",
              "requirement": "A Backend may communicate directly across the AIGMos boundary. Direct external communication is a consciously declared surface outside the ordinary internal CS/AccessCore control boundary; it is not prohibited merely because it is direct. This declaration does not widen existing module-type responsibilities or permit bypass of internal CS, STATE, ownership or authorization rules.",
              "source_file": "developer/contracts/AIGMos_1.9_Module_Manifest_External_Communication_v0.1.0.json",
              "source_record_ref": "MEC-003",
              "provenance_class": "registered_development_decision",
              "status": "unlocked"
            },
            {
              "id": "MEC-004",
              "requirement": "A communication declaration is descriptive, not a permission grant, runtime enforcement mechanism or proof of implementation conformance. Direct communication must not be represented as AccessCore-controlled unless that control is actually established.",
              "source_file": "developer/contracts/AIGMos_1.9_Module_Manifest_External_Communication_v0.1.0.json",
              "source_record_ref": "MEC-004",
              "provenance_class": "registered_development_decision",
              "status": "unlocked"
            },
            {
              "id": "MEC-005",
              "requirement": "Missing or malformed external_communication declarations, ambiguous surface identities, or established undeclared direct communication are hard failures in manifest/conformance validation. Unverified implementation correspondence must remain explicitly unverified.",
              "source_file": "developer/contracts/AIGMos_1.9_Module_Manifest_External_Communication_v0.1.0.json",
              "source_record_ref": "MEC-005",
              "provenance_class": "registered_development_decision",
              "status": "unlocked"
            },
            {
              "id": "MEC-006",
              "requirement": "The Build Tool must derive an inventory of external communication surfaces for the selected composition from its module manifests, preserving the declaring module identity and surface ID. A composition without declared surfaces must not be represented as proven network-isolated solely on that basis.",
              "source_file": "developer/contracts/AIGMos_1.9_Module_Manifest_External_Communication_v0.1.0.json",
              "source_record_ref": "MEC-006",
              "provenance_class": "registered_development_decision",
              "status": "unlocked"
            }
          ]
        },
        "properties": {}
      },
      "metadata": {
        "source_trace": "developer/contracts/AIGMos_1.9_Module_Manifest_External_Communication_v0.1.0.json",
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
          "logical_role": "EXTERNAL_COMMUNICATION",
          "implementation_member_status": "unmapped_no_identity_invented"
        },
        "properties": {}
      }
    }
  ],
  "metadata": {
    "source_document": "developer/contracts/AIGMos_1.9_Module_Manifest_External_Communication_v0.1.0.json",
    "source_requirement_ids": [
      "MEC-001",
      "MEC-002",
      "MEC-003",
      "MEC-004",
      "MEC-005",
      "MEC-006"
    ],
    "review_status": "UNLOCKED"
  }
}
