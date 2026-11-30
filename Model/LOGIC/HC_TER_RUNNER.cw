{
  "id": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
  "name": "Runner",
  "entity_type_ref": "code",
  "status": "unlocked",
  "properties": [
    {
      "id": "DATA_RUNNER_REQUEST",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:runner_request",
        "value": null,
        "properties": {
          "semantic_role": "Request for named Runner"
        }
      }
    },
    {
      "id": "DATA_RUNNER_QUEUE",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:runner_queue",
        "value": null,
        "properties": {
          "semantic_role": "Named Runner FIFO"
        }
      }
    },
    {
      "id": "DATA_ROUTINE",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:cs_routine",
        "value": null,
        "properties": {
          "semantic_role": "Ordered CS command sequence"
        }
      }
    },
    {
      "id": "FUNCTION_ADMIT_RUNNER",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:admit_runner",
        "input_refs": [
          "DATA_RUNNER_REQUEST",
          "DATA_RUNNER_QUEUE"
        ],
        "output_refs": [
          "DATA_RUNNER_QUEUE"
        ],
        "properties": {
          "overflow": "reject_new_FAIL",
          "stopped": "reject",
          "normalized_logic_body": "UNRESOLVED",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "FUNCTION_EXECUTE_ROUTINE",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:execute_routine",
        "input_refs": [
          "DATA_ROUTINE"
        ],
        "output_refs": [],
        "properties": {
          "command_order": "declared",
          "execution_boundary": "CSi",
          "concurrent_same_runner": false,
          "MP_modes": [
            "once"
          ],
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
      "A19-063",
      "A19-064",
      "A19-065",
      "A19-067"
    ],
    "authority": "source_derived_semantic_role_no_runtime_correspondence"
  }
}
