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
    },
    {
      "id": "EVENT_ADMISSION_REQUEST",
      "property_type_ref": "event",
      "ruleset_ref": "RULESET_EVENT",
      "status": "unlocked",
      "value": {
        "event_type_ref": "a19:ter_event_admission_request",
        "properties": {
          "semantic_role": "CW boundary for actual trigger activation requesting Event admission; not an already admitted TER Event"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-008",
          "A19-061"
        ],
        "authority": "CW_causal_boundary_not_runtime_queue_or_API"
      }
    },
    {
      "id": "LINK_EVENT_ADMISSION_REQUEST_HANDLER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_EVENT_HANDLER",
      "status": "unlocked",
      "value": {
        "link_type_ref": "event_handler",
        "parent_ref": "EVENT_ADMISSION_REQUEST",
        "child_ref": "FUNCTION_ADMIT_EVENT",
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-008",
          "A19-061"
        ],
        "authority": "source_derived_semantic_relation_not_runtime_import"
      }
    },
    {
      "id": "LINK_EVENT_DISPATCH_CAUSES_RUNNER_REQUEST",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_EVENT_CAUSE",
      "status": "unlocked",
      "value": {
        "link_type_ref": "event_cause",
        "parent_ref": "FUNCTION_DISPATCH_EVENT",
        "child_ref": {
          "entity_ref": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
          "property_ref": "EVENT_RUNNER_REQUEST"
        },
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-008"
        ],
        "authority": "source_derived_semantic_relation_not_runtime_import"
      }
    },
    {
      "id": "DATA_EVENT_DEFINITION",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:event_definition",
        "value": null,
        "properties": {
          "semantic_role": "EVENT definition owned by TER; exact schema open"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-056",
          "CLEAN-002"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "FUNCTION_VALIDATE_DEFINITION",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:validate_event_definition",
        "input_refs": [
          "DATA_EVENT_DEFINITION"
        ],
        "output_refs": [],
        "properties": {
          "semantic_role": "Component validates its own definition document; schema not yet settled",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-056"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_EVENT_DEFINITION_FILE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "explicit_definition_persistence",
        "parent_ref": {
          "entity_ref": "#LOGIC:AIGMOS19:HC.TER.EVENT",
          "property_ref": "DATA_EVENT_DEFINITION"
        },
        "child_ref": "#LOGIC:AIGMOS19:HC.STATE.FILE",
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-056",
          "A19-044"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "DATA_EVENT_QUEUE_FULL",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:queue_full",
        "value": null,
        "properties": {
          "semantic_role": "Derived view of actual Event queue capacity/admission state",
          "value_domain": [
            true,
            false
          ],
          "storage": "derived_invocation_view_not_independent_runtime_state"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-061"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "DATA_EVENT_ADMISSIBLE",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:admission_predicate",
        "value": null,
        "properties": {
          "semantic_role": "Pure capacity predicate output; not admission itself",
          "value_domain": [
            true,
            false
          ],
          "storage": "derived_invocation_view_not_independent_runtime_state"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-061"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "FUNCTION_CAN_ADMIT_EVENT",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:can_admit_event",
        "input_refs": [
          "DATA_EVENT_QUEUE_FULL"
        ],
        "output_refs": [
          "DATA_EVENT_ADMISSIBLE"
        ],
        "properties": {
          "semantic_role": "Acceptability from capacity only; caller must preserve admitted work and fail new request when full.",
          "scope": "pure predicate; atomic check/enqueue remains open",
          "runtime_symbol": "UNRESOLVED"
        },
        "logic": {
          "primitive_set_ref": "CW_LOGIC_PRIMITIVES",
          "body": [
            {
              "op": "return",
              "value": {
                "op": "not",
                "arg": {
                  "op": "read",
                  "source": {
                    "ref": "DATA_EVENT_QUEUE_FULL"
                  }
                }
              }
            }
          ]
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-061"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_EVENT_ADMISSION_GATE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "admission_guard",
        "parent_ref": "DATA_EVENT_ADMISSIBLE",
        "child_ref": "FUNCTION_ADMIT_EVENT",
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-061"
        ],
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
