{
  "id": "#LOGIC:AIGMOS19:HC.STATE",
  "name": "STATE",
  "entity_type_ref": "code",
  "status": "unlocked",
  "properties": [
    {
      "id": "DATA_STATE_ADDRESS",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:state_address",
        "value": null,
        "properties": {
          "semantic_role": "State address; exact address schema open"
        }
      }
    },
    {
      "id": "DATA_STATE_VALUE",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:state_value",
        "value": null,
        "properties": {
          "semantic_role": "State value"
        }
      }
    },
    {
      "id": "FUNCTION_READ_STATE",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:read_state",
        "input_refs": [
          "DATA_STATE_ADDRESS"
        ],
        "output_refs": [
          "DATA_STATE_VALUE"
        ],
        "properties": {
          "general_access": "CS_only",
          "normalized_logic_body": "UNRESOLVED",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "FUNCTION_WRITE_STATE",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:write_state",
        "input_refs": [
          "DATA_STATE_ADDRESS",
          "DATA_STATE_VALUE"
        ],
        "output_refs": [],
        "properties": {
          "general_access": "CS_only",
          "restricted_INPUT_exception": true,
          "default_store": "MEM",
          "implicit_FILE_mirror": false,
          "normalized_logic_body": "UNRESOLVED",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_STATE_MEM_ROUTE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "default_storage_route",
        "parent_ref": "#LOGIC:AIGMOS19:HC.STATE",
        "child_ref": "#LOGIC:AIGMOS19:HC.STATE.MEM",
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-055"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_STATE_FILE_ROUTE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "explicit_storage_route",
        "parent_ref": "#LOGIC:AIGMOS19:HC.STATE",
        "child_ref": "#LOGIC:AIGMOS19:HC.STATE.FILE",
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-055"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    }
  ],
  "required_links": [],
  "metadata": {
    "source_requirement_ids": [
      "A19-007",
      "A19-055",
      "A19-006"
    ],
    "authority": "source_derived_semantic_role_no_runtime_correspondence"
  }
}
