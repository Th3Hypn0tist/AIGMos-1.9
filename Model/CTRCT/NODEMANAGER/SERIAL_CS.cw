{
  "id": "#CTRCT:AIGMOS19:NODEMANAGER:SERIAL_CS",
  "name": "NODEMANAGER / serial-cs",
  "entity_type_ref": "contract",
  "status": "unlocked",
  "members": [
    "#LOGIC:AIGMOS19:NODEMANAGER",
    "#LOGIC:AIGMOS19:HC.EXPOSE"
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
              "id": "NODEMANAGER-001",
              "requirement": "NodeManager must include a capability named serial-cs for sending CS commands to the node over its Serial EXPOSE interface and receiving CS feedback. NodeManager is the client side; node-side CS retains command execution and access authority.",
              "source_file": "developer/contracts/AIGMos_1.9_NodeManager_Serial_CS_Delta_v0.1.0.json",
              "source_record_ref": "NODEMANAGER-001",
              "provenance_class": "registered_development_decision",
              "status": "unlocked"
            }
          ]
        },
        "properties": {}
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
          "category": "NODEMANAGER",
          "logical_role": "SERIAL_CS",
          "implementation_member_status": "candidate_CW_LOGIC_no_code_validation"
        },
        "properties": {}
      }
    }
  ],
  "metadata": {
    "source_document": "developer/contracts/AIGMos_1.9_NodeManager_Serial_CS_Delta_v0.1.0.json",
    "source_requirement_ids": [
      "NODEMANAGER-001"
    ],
    "review_status": "UNLOCKED"
  }
}
