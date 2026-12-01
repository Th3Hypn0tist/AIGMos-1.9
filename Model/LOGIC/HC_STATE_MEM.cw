{
  "id": "#LOGIC:AIGMOS19:HC.STATE.MEM",
  "name": "MEM adapter",
  "entity_type_ref": "code",
  "status": "unlocked",
  "required_links": [],
  "properties": [
    {
      "id": "DATA_MEM_ADDRESS",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:mem_address",
        "value": null,
        "properties": {
          "semantic_role": "Address supplied by private STATE adapter route; representation open"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-007",
          "A19-055"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "DATA_MEM_VALUE",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:mem_value",
        "value": null,
        "properties": {
          "semantic_role": "Volatile working value"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-055"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "FUNCTION_MEM_READ",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:mem_read",
        "input_refs": [
          "DATA_MEM_ADDRESS"
        ],
        "output_refs": [
          "DATA_MEM_VALUE"
        ],
        "properties": {
          "semantic_role": "Read working value",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-055"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "FUNCTION_MEM_WRITE",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:mem_write",
        "input_refs": [
          "DATA_MEM_ADDRESS",
          "DATA_MEM_VALUE"
        ],
        "output_refs": [],
        "properties": {
          "semantic_role": "Update volatile working value without implicit FILE persistence",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-055"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    }
  ],
  "metadata": {
    "source_requirement_ids": [
      "A19-055"
    ],
    "authority": "source_derived_functional_role_not_exact_API"
  }
}
