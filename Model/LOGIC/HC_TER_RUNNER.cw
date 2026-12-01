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
    },
    {
      "id": "LINK_RUNNER_REQUIRES_CS",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_DEPENDENCY",
      "status": "unlocked",
      "value": {
        "link_type_ref": "dependency",
        "parent_ref": "#LOGIC:AIGMOS19:HC.CS",
        "child_ref": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-008",
          "A19-009"
        ],
        "authority": "source_derived_semantic_relation_not_runtime_import"
      }
    },
    {
      "id": "LINK_RUNNER_CSI_INVOCATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "invokes_csi",
        "parent_ref": {
          "entity_ref": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
          "property_ref": "FUNCTION_EXECUTE_ROUTINE"
        },
        "child_ref": {
          "entity_ref": "#LOGIC:AIGMOS19:HC.CS",
          "property_ref": "DATA_CS_INPUT"
        },
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-008",
          "A19-009"
        ],
        "authority": "source_derived_semantic_relation_not_runtime_import"
      }
    },
    {
      "id": "EVENT_RUNNER_REQUEST",
      "property_type_ref": "event",
      "ruleset_ref": "RULESET_EVENT",
      "status": "unlocked",
      "value": {
        "event_type_ref": "a19:ter_runner_request",
        "properties": {
          "semantic_role": "CW boundary for a dispatched TER Event requesting named Runner work; not automatic acceptance"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-008",
          "A19-063"
        ],
        "authority": "CW_causal_boundary_not_runtime_queue_or_API"
      }
    },
    {
      "id": "LINK_EVENT_RUNNER_REQUEST_HANDLER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_EVENT_HANDLER",
      "status": "unlocked",
      "value": {
        "link_type_ref": "event_handler",
        "parent_ref": "EVENT_RUNNER_REQUEST",
        "child_ref": "FUNCTION_ADMIT_RUNNER",
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-008",
          "A19-063"
        ],
        "authority": "source_derived_semantic_relation_not_runtime_import"
      }
    },
    {
      "id": "DATA_RUNNER_DEFINITION",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:runner_definition",
        "value": null,
        "properties": {
          "semantic_role": "RUNNER definition owned by TER; exact schema open"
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
        "function_type_ref": "a19:validate_runner_definition",
        "input_refs": [
          "DATA_RUNNER_DEFINITION"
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
      "id": "LINK_RUNNER_DEFINITION_FILE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "explicit_definition_persistence",
        "parent_ref": {
          "entity_ref": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
          "property_ref": "DATA_RUNNER_DEFINITION"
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
      "id": "DATA_RUNNER_QUEUE_FULL",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:queue_full",
        "value": null,
        "properties": {
          "semantic_role": "Derived view of selected named Runner queue capacity",
          "value_domain": [
            true,
            false
          ],
          "storage": "derived_invocation_view_not_independent_runtime_state"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-063"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "DATA_RUNNER_STOPPED",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:runner_stopped",
        "value": null,
        "properties": {
          "semantic_role": "Derived view of selected named Runner stopped state",
          "value_domain": [
            true,
            false
          ],
          "storage": "derived_invocation_view_not_independent_runtime_state"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-065"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "DATA_RUNNER_ADMISSIBLE",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:admission_predicate",
        "value": null,
        "properties": {
          "semantic_role": "Pure stopped/capacity predicate output; not admission itself",
          "value_domain": [
            true,
            false
          ],
          "storage": "derived_invocation_view_not_independent_runtime_state"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-063",
          "A19-065"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "FUNCTION_CAN_ADMIT_RUNNER",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:can_admit_runner",
        "input_refs": [
          "DATA_RUNNER_QUEUE_FULL",
          "DATA_RUNNER_STOPPED"
        ],
        "output_refs": [
          "DATA_RUNNER_ADMISSIBLE"
        ],
        "properties": {
          "semantic_role": "Named Runner accepts work only when neither stopped nor full; caller fails rejected request.",
          "scope": "pure predicate; atomic admission and stop transition remain open",
          "runtime_symbol": "UNRESOLVED"
        },
        "logic": {
          "primitive_set_ref": "CW_LOGIC_PRIMITIVES",
          "body": [
            {
              "op": "return",
              "value": {
                "op": "and",
                "args": [
                  {
                    "op": "not",
                    "arg": {
                      "op": "read",
                      "source": {
                        "ref": "DATA_RUNNER_QUEUE_FULL"
                      }
                    }
                  },
                  {
                    "op": "not",
                    "arg": {
                      "op": "read",
                      "source": {
                        "ref": "DATA_RUNNER_STOPPED"
                      }
                    }
                  }
                ]
              }
            }
          ]
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-063",
          "A19-065"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_RUNNER_ADMISSION_GATE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "admission_guard",
        "parent_ref": "DATA_RUNNER_ADMISSIBLE",
        "child_ref": "FUNCTION_ADMIT_RUNNER",
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-063",
          "A19-065"
        ],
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
