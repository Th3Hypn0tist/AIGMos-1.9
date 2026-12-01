{
  "id": "#CTRCT:AIGMOS19:STORAGE:TER_DEFINITION_DOCUMENTS",
  "name": "STORAGE / TER DEFINITION DOCUMENTS",
  "entity_type_ref": "contract",
  "status": "unlocked",
  "members": [
    "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
    "#LOGIC:AIGMOS19:HC.TER.EVENT",
    "#LOGIC:AIGMOS19:HC.TER.RUNNER",
    "#LOGIC:AIGMOS19:HC.STATE.FILE"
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
              "id": "A19-056",
              "requirement": "Triggers, Events and Runners are stored as distinct FILE JSON documents (e.g. triggers.json, events.json, runners.json). One JSON document per component, plain JSON without mandatory version wrapper; each component validates its own content.",
              "source_file": "developer/contracts/AIGMos_1.9_Decision_Baseline_v0.3.0.json",
              "source_record_ref": "A19-056",
              "provenance_class": "registered_development_decision",
              "status": "unlocked"
            }
          ]
        },
        "properties": {}
      },
      "metadata": {
        "source_trace": "developer/contracts/AIGMos_1.9_Decision_Baseline_v0.3.0.json",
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
          "category": "STORAGE",
          "logical_role": "TER_DEFINITION_DOCUMENTS",
          "implementation_member_status": "candidate_CW_LOGIC_no_code_validation"
        },
        "properties": {}
      }
    }
  ],
  "metadata": {
    "source_document": "developer/contracts/AIGMos_1.9_Decision_Baseline_v0.3.0.json",
    "source_requirement_ids": [
      "A19-056"
    ],
    "review_status": "UNLOCKED"
  }
}
