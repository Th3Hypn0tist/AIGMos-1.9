{
  "id": "#LOGIC:AIGMOS19:HC.CS",
  "name": "HC.CS execution and CSo projection",
  "entity_type_ref": "code",
  "status": "unlocked",
  "properties": [
    {
      "id": "DATA_CS_INPUT",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:cs_input",
        "value": null,
        "properties": {
          "semantic_role": "Command input CSi"
        }
      },
      "metadata": {
        "authority": "confirmed_behavior"
      }
    },
    {
      "id": "DATA_EXECUTION_OUTCOME",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:cs_internal_outcome",
        "value": null,
        "properties": {
          "semantic_role": "Internal status OK/ERROR, separate payload_present and payload"
        }
      },
      "metadata": {
        "authority": "confirmed_behavior"
      }
    },
    {
      "id": "DATA_CSO_OUTPUT",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:cso_output",
        "value": null,
        "properties": {
          "semantic_role": "Public CSo: OK / original command feedback / unified ERROR"
        }
      },
      "metadata": {
        "authority": "confirmed_behavior"
      }
    },
    {
      "id": "DATA_CS_CONTEXT",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:cs_invocation_context",
        "value": null,
        "properties": {
          "semantic_role": "Command and parameters plus available invocation/AC actor context"
        }
      },
      "metadata": {
        "authority": "confirmed_behavior"
      }
    },
    {
      "id": "FUNCTION_EXECUTE_CS",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:execute_cs",
        "input_refs": [
          "DATA_CS_INPUT",
          "DATA_CS_CONTEXT"
        ],
        "output_refs": [
          "DATA_EXECUTION_OUTCOME"
        ],
        "properties": {
          "status_values": [
            "OK",
            "ERROR"
          ],
          "ERROR_means": "hard_fail",
          "success_payload_not_status": true,
          "normalized_logic_body": "UNRESOLVED",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "authority": "semantics_confirmed_runtime_symbol_open"
      }
    },
    {
      "id": "FUNCTION_PROJECT_CSO",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:project_cso",
        "input_refs": [
          "DATA_EXECUTION_OUTCOME"
        ],
        "output_refs": [
          "DATA_CSO_OUTPUT"
        ],
        "properties": {
          "status_discriminator": "internal",
          "unwrapped_success": true,
          "raw_string_ERROR_is_valid_success_data": true,
          "external_transport_status": "OPEN",
          "normalized_logic_body": "UNRESOLVED",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "authority": "functional_role_derived_not_exact_API"
      }
    },
    {
      "id": "LINK_CS_USES_ERROR",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_DEPENDENCY",
      "status": "unlocked",
      "value": {
        "link_type_ref": "dependency",
        "parent_ref": "#LOGIC:AIGMOS19:ERROR",
        "child_ref": "#LOGIC:AIGMOS19:HC.CS",
        "properties": {}
      },
      "metadata": {
        "authority": "confirmed_dependency"
      }
    },
    {
      "id": "DATA_SUCCESS_PAYLOAD_PRESENT",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:cso_payload_present",
        "value": null,
        "properties": {
          "semantic_role": "Owner-local input view of the existing tagged OK outcome; not independent persisted state",
          "value_domain": [
            true,
            false
          ],
          "precondition": "status OK"
        }
      }
    },
    {
      "id": "DATA_SUCCESS_PAYLOAD_VALUE",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:cso_payload_value",
        "value": null,
        "properties": {
          "semantic_role": "Owner-local input view of the existing tagged OK outcome value; may be any valid payload including null",
          "precondition": "status OK and payload_present=true"
        }
      }
    },
    {
      "id": "FUNCTION_PROJECT_SUCCESS_CSO",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:project_success_cso",
        "input_refs": [
          "DATA_SUCCESS_PAYLOAD_PRESENT",
          "DATA_SUCCESS_PAYLOAD_VALUE"
        ],
        "output_refs": [
          "DATA_CSO_OUTPUT"
        ],
        "properties": {
          "precondition": "already classified internal status OK",
          "source_requirement_ids": [
            "CSO-02",
            "CSO-03"
          ],
          "scope": "pure projection only; field extraction and outer dispatch remain unresolved",
          "runtime_symbol": "UNRESOLVED",
          "normalized_logic_body": "DEFINED_FOR_PURE_ROLE"
        },
        "logic": {
          "primitive_set_ref": "CW_LOGIC_PRIMITIVES",
          "body": [
            {
              "op": "if",
              "condition": {
                "op": "eq",
                "left": {
                  "op": "read",
                  "source": {
                    "ref": "DATA_SUCCESS_PAYLOAD_PRESENT"
                  }
                },
                "right": {
                  "literal": true
                }
              },
              "then": [
                {
                  "op": "return",
                  "value": {
                    "op": "read",
                    "source": {
                      "ref": "DATA_SUCCESS_PAYLOAD_VALUE"
                    }
                  }
                }
              ],
              "else": [
                {
                  "op": "return",
                  "value": {
                    "literal": "OK"
                  }
                }
              ]
            }
          ]
        }
      },
      "metadata": {
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_CS_REQUIRES_STATE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_DEPENDENCY",
      "status": "unlocked",
      "value": {
        "link_type_ref": "dependency",
        "parent_ref": "#LOGIC:AIGMOS19:HC.STATE",
        "child_ref": "#LOGIC:AIGMOS19:HC.CS",
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-007",
          "A19-011"
        ],
        "authority": "source_derived_semantic_relation_not_runtime_import"
      }
    },
    {
      "id": "EVENT_CS_ABORT",
      "property_type_ref": "event",
      "ruleset_ref": "RULESET_EVENT",
      "status": "unlocked",
      "value": {
        "event_type_ref": "a19:cs_abort",
        "properties": {
          "semantic_role": "Abort only the originating CS command execution on actual ERROR; preserve failure outcome."
        }
      },
      "metadata": {
        "authority": "user_event_semantics_clarification_2026-12-01",
        "source_requirement_ids": [
          "CSO-04",
          "ERROR-01",
          "ERROR-06"
        ]
      }
    },
    {
      "id": "FUNCTION_CS_ABORT",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:abort_cs_execution",
        "input_refs": [
          "DATA_EXECUTION_OUTCOME"
        ],
        "output_refs": [],
        "properties": {
          "normalized_logic_body": "UNRESOLVED",
          "runtime_symbol": "UNRESOLVED",
          "semantic_role": "Abort only the originating CS command execution on actual ERROR; preserve failure outcome."
        }
      },
      "metadata": {
        "authority": "user_event_semantics_clarification_2026-12-01",
        "source_requirement_ids": [
          "CSO-04",
          "ERROR-01",
          "ERROR-06"
        ]
      }
    },
    {
      "id": "LINK_CS_ABORT_HANDLER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_EVENT_HANDLER",
      "status": "unlocked",
      "value": {
        "link_type_ref": "event_handler",
        "parent_ref": "EVENT_CS_ABORT",
        "child_ref": "FUNCTION_CS_ABORT",
        "properties": {}
      },
      "metadata": {
        "authority": "user_event_semantics_clarification_2026-12-01",
        "source_requirement_ids": [
          "CSO-04",
          "ERROR-01",
          "ERROR-06"
        ]
      }
    },
    {
      "id": "DATA_INTERNAL_STATUS",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:cs_internal_status",
        "value": null,
        "properties": {
          "semantic_role": "Owner-local field view of DATA_EXECUTION_OUTCOME.status; never derived from CSo text",
          "value_domain": [
            "OK",
            "ERROR"
          ],
          "storage": "derived_invocation_view_not_independent_runtime_state"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "CSO-01",
          "CSO-04"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "DATA_CS_FAILED",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:cs_failed_predicate",
        "value": null,
        "properties": {
          "semantic_role": "Pure internal-status failure predicate output",
          "value_domain": [
            true,
            false
          ],
          "storage": "derived_invocation_view_not_independent_runtime_state"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "CSO-01",
          "CSO-04"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "FUNCTION_IS_CS_FAILURE",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:is_cs_failure",
        "input_refs": [
          "DATA_INTERNAL_STATUS"
        ],
        "output_refs": [
          "DATA_CS_FAILED"
        ],
        "properties": {
          "semantic_role": "Classify actual failure from tagged internal status only",
          "scope": "pure classification; does not report or abort execution itself",
          "runtime_symbol": "UNRESOLVED"
        },
        "logic": {
          "primitive_set_ref": "CW_LOGIC_PRIMITIVES",
          "body": [
            {
              "op": "return",
              "value": {
                "op": "eq",
                "left": {
                  "op": "read",
                  "source": {
                    "ref": "DATA_INTERNAL_STATUS"
                  }
                },
                "right": {
                  "literal": "ERROR"
                }
              }
            }
          ]
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "CSO-01",
          "CSO-04"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_CS_FAILURE_CAUSES_ABORT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_EVENT_CAUSE",
      "status": "unlocked",
      "value": {
        "link_type_ref": "event_cause",
        "parent_ref": "FUNCTION_EXECUTE_CS",
        "child_ref": "EVENT_CS_ABORT",
        "properties": {
          "semantic_scope": "actual ERROR outcome only; not unconditional emission"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "CSO-04"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_CS_ABORT_CONDITION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_EVENT_CONDITION",
      "status": "unlocked",
      "value": {
        "link_type_ref": "event_condition",
        "parent_ref": "DATA_CS_FAILED",
        "child_ref": "EVENT_CS_ABORT",
        "properties": {
          "expected_value": true
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "CSO-04"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    }
  ],
  "required_links": []
}
