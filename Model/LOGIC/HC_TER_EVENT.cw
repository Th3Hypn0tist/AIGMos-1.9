{
  "id": "#LOGIC:AIGMOS19:HC.TER.EVENT",
  "name": "Event",
  "entity_type_ref": "code",
  "status": "unlocked",
  "properties": [
    {
      "id": "DATA_EVENT_REQUEST",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:event_request",
        "value": null,
        "properties": {
          "semantic_role": "Event admission request and acquired definition snapshot"
        }
      }
    },
    {
      "id": "DATA_EVENT_QUEUE",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:event_queue",
        "value": null,
        "properties": {
          "semantic_role": "Volatile FIFO; exact representation and capacity open"
        }
      }
    },
    {
      "id": "FUNCTION_ADMIT_EVENT",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:admit_event",
        "input_refs": [
          "DATA_EVENT_REQUEST",
          "DATA_EVENT_QUEUE"
        ],
        "output_refs": [
          "DATA_EVENT_QUEUE"
        ],
        "properties": {
          "overflow": "reject_new_FAIL",
          "retain_admitted": true,
          "normalized_logic_body": "UNRESOLVED",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "FUNCTION_DISPATCH_EVENT",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:dispatch_event",
        "input_refs": [
          "DATA_EVENT_QUEUE"
        ],
        "output_refs": [],
        "properties": {
          "one_at_a_time": true,
          "priorities": false,
          "definition_snapshot": "enqueue_time",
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
      "A19-061",
      "A19-062"
    ],
    "authority": "source_derived_semantic_role_no_runtime_correspondence"
  }
}
