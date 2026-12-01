{
  "id": "#CTRCT:AIGMOS19:PLATFORM:COOPERATIVE_SCHEDULER",
  "name": "PLATFORM / COOPERATIVE SCHEDULER",
  "entity_type_ref": "contract",
  "status": "unlocked",
  "members": [
    "#LOGIC:AIGMOS19:MP.SCHEDULER",
    "#LOGIC:AIGMOS19:HC.INPUT",
    "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
    "#LOGIC:AIGMOS19:HC.TER.EVENT",
    "#LOGIC:AIGMOS19:HC.TER.RUNNER",
    "#LOGIC:AIGMOS19:HC.CS"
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
              "id": "A19-068",
              "requirement": "Minimal MP runtime uses one common cooperative scheduler for INPUT when present, TER and Runner. Round-robin scheduling, equal priority; long-running CS commands must yield internally to avoid blocking the runtime. CP enhancements may use threading. Exact scheduler API remains open.",
              "source_file": "developer/contracts/AIGMos_1.9_Decision_Baseline_v0.3.0.json",
              "source_record_ref": "A19-068",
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
          "category": "PLATFORM",
          "logical_role": "COOPERATIVE_SCHEDULER",
          "implementation_member_status": "candidate_CW_LOGIC_no_code_validation"
        },
        "properties": {}
      }
    }
  ],
  "metadata": {
    "source_document": "developer/contracts/AIGMos_1.9_Decision_Baseline_v0.3.0.json",
    "source_requirement_ids": [
      "A19-068"
    ],
    "review_status": "UNLOCKED"
  }
}
