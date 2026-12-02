{
  "id": "#CTRCT:AIGMOS19:HARDCORE:EXPOSE_OSC_OWNERSHIP",
  "name": "HARDCORE / EXPOSE OSC DIRECTION BOUNDARY",
  "entity_type_ref": "contract",
  "status": "unlocked",
  "members": [
    "#LOGIC:AIGMOS19:HC.EXPOSE",
    "#LOGIC:AIGMOS19:OSC.OUT"
  ],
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
              "id": "OSC-DIR-001",
              "requirement": "OSC in belongs to EXPOSE. OSC out does not belong to EXPOSE; it is an outbound capability. The exact owning module or library and its runtime configuration are not determined by this correction.",
              "source_file": "developer/contracts/AIGMos_1.9_OSC_Direction_Boundary_Delta_v0.1.0.json",
              "source_record_ref": "OSC-DIR-001",
              "provenance_class": "registered_development_decision",
              "status": "unlocked"
            }
          ]
        },
        "properties": {}
      },
      "metadata": {
        "source_trace": "developer/contracts/AIGMos_1.9_OSC_Direction_Boundary_Delta_v0.1.0.json",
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
          "category": "HARDCORE",
          "logical_role": "EXPOSE_OSC_OWNERSHIP",
          "implementation_member_status": "candidate_CW_LOGIC_no_code_validation"
        },
        "properties": {}
      }
    }
  ],
  "metadata": {
    "source_document": "developer/contracts/AIGMos_1.9_OSC_Direction_Boundary_Delta_v0.1.0.json",
    "source_requirement_ids": [
      "OSC-DIR-001"
    ],
    "review_status": "UNLOCKED"
  }
}
