{
  "id": "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
  "name": "Trigger",
  "entity_type_ref": "code",
  "status": "unlocked",
  "properties": [
    {
      "id": "DATA_TRIGGER_DEFINITION",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:trigger_definition",
        "value": null,
        "properties": {
          "semantic_role": "Trigger predicate definition; exact schema open"
        }
      }
    },
    {
      "id": "DATA_PREDICATE_RESULT",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:trigger_predicate_result",
        "value": null,
        "properties": {
          "semantic_role": "TER-specific predicate result"
        }
      }
    },
    {
      "id": "FUNCTION_EVALUATE_PREDICATE",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:evaluate_trigger_predicate",
        "input_refs": [
          "DATA_TRIGGER_DEFINITION"
        ],
        "output_refs": [
          "DATA_PREDICATE_RESULT"
        ],
        "properties": {
          "state_access": "via_CS",
          "EXP_dependency": false,
          "normalized_logic_body": "UNRESOLVED",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "authority": "source_derived_functional_role_not_exact_API"
      }
    }
  ],
  "required_links": [],
  "metadata": {
    "source_requirement_ids": [
      "A19-008",
      "A19-009",
      "A19-010",
      "A19-060"
    ],
    "authority": "source_derived_semantic_role_no_runtime_correspondence"
  }
}
