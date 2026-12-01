{
  "id": "#LOGIC:AIGMOS19:HC.INPUT",
  "name": "INPUT",
  "entity_type_ref": "code",
  "status": "unlocked",
  "properties": [
    {
      "id": "DATA_INPUT",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:input_sample",
        "value": null,
        "properties": {
          "semantic_role": "Received input sample"
        }
      }
    },
    {
      "id": "DATA_DESTINATION",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:input_destination",
        "value": null,
        "properties": {
          "semantic_role": "Configured restricted input destination $I or #I"
        }
      }
    },
    {
      "id": "FUNCTION_WRITE_INPUT",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:write_input",
        "input_refs": [
          "DATA_INPUT",
          "DATA_DESTINATION"
        ],
        "output_refs": [],
        "properties": {
          "write_only": true,
          "permitted_roots": [
            "$I",
            "#I"
          ],
          "state_read": false,
          "cs_call": false,
          "normalized_logic_body": "UNRESOLVED",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_INPUT_REQUIRES_STATE_GATE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_DEPENDENCY",
      "status": "unlocked",
      "value": {
        "link_type_ref": "dependency",
        "parent_ref": "#LOGIC:AIGMOS19:HC.STATE",
        "child_ref": "#LOGIC:AIGMOS19:HC.INPUT",
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-006",
          "A19-054"
        ],
        "authority": "source_derived_semantic_relation_not_runtime_import"
      }
    },
    {
      "id": "LINK_INPUT_RESTRICTED_WRITE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "restricted_input_write",
        "parent_ref": {
          "entity_ref": "#LOGIC:AIGMOS19:HC.INPUT",
          "property_ref": "FUNCTION_WRITE_INPUT"
        },
        "child_ref": {
          "entity_ref": "#LOGIC:AIGMOS19:HC.STATE",
          "property_ref": "FUNCTION_WRITE_STATE"
        },
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-006",
          "A19-007"
        ],
        "authority": "source_derived_semantic_relation_not_runtime_import"
      }
    }
  ],
  "required_links": [],
  "metadata": {
    "source_requirement_ids": [
      "A19-006",
      "A19-054"
    ],
    "authority": "source_derived_semantic_role_no_runtime_correspondence"
  }
}
