{
  "id": "#LOGIC:AIGMOS19:HC.TER.RELOAD",
  "name": "TER atomic reload coordination",
  "entity_type_ref": "code",
  "status": "unlocked",
  "required_links": [],
  "properties": [
    {
      "id": "DATA_RELOAD_CANDIDATE",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:ter_definition_selection",
        "value": null,
        "properties": {
          "semantic_role": "Transient validated-candidate input selection over component-owned definitions; not another definition registry"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-059",
          "A19-060"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "DATA_ACTIVE_DEFINITION_SELECTION",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:ter_definition_selection",
        "value": null,
        "properties": {
          "semantic_role": "Abstract currently published definition selection; underlying definitions remain owned by Trigger, Event and Runner",
          "representation": "OPEN",
          "semantic_not_additional_storage": true
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-059",
          "A19-062"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "DATA_RELOAD_VALID",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:reload_validation_result",
        "value": null,
        "properties": {
          "semantic_role": "Boolean validation result covering candidate definitions; precise schemas and persisted-reference checks remain open",
          "value_domain": [
            true,
            false
          ],
          "storage": "derived_invocation_view_not_independent_runtime_state"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-059",
          "A19-060",
          "A19-045"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "FUNCTION_VALIDATE_RELOAD",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:validate_reload",
        "input_refs": [
          "DATA_RELOAD_CANDIDATE"
        ],
        "output_refs": [
          "DATA_RELOAD_VALID"
        ],
        "properties": {
          "semantic_role": "Privileged explicit reload validation; no file watching or static binding changes",
          "scope": "coordinate owner validation and reference closure; exact API open",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-059",
          "A19-060",
          "CLEAN-005",
          "A19-045"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "EVENT_RELOAD_COMMIT",
      "property_type_ref": "event",
      "ruleset_ref": "RULESET_EVENT",
      "status": "unlocked",
      "value": {
        "event_type_ref": "a19:ter_reload_commit",
        "properties": {
          "semantic_role": "Valid candidate may replace active definitions atomically"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-059",
          "A19-060"
        ],
        "authority": "CW_semantic_event_not_additional_runtime_queue"
      }
    },
    {
      "id": "EVENT_RELOAD_REJECT",
      "property_type_ref": "event",
      "ruleset_ref": "RULESET_EVENT",
      "status": "unlocked",
      "value": {
        "event_type_ref": "a19:ter_reload_reject",
        "properties": {
          "semantic_role": "Invalid candidate fails the originating reload; no publication"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-060",
          "ERROR-01"
        ],
        "authority": "CW_semantic_event_not_additional_runtime_queue"
      }
    },
    {
      "id": "FUNCTION_COMMIT_RELOAD",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:commit_reload",
        "input_refs": [
          "DATA_RELOAD_CANDIDATE"
        ],
        "output_refs": [
          "DATA_ACTIVE_DEFINITION_SELECTION"
        ],
        "properties": {
          "semantic_role": "Single logical replacement of active selection; existing in-flight work keeps acquired definitions",
          "precondition": "validated candidate; actual atomicity, synchronization and handle lifetime require implementation verification",
          "runtime_symbol": "UNRESOLVED"
        },
        "logic": {
          "primitive_set_ref": "CW_LOGIC_PRIMITIVES",
          "body": [
            {
              "op": "write",
              "target": "DATA_ACTIVE_DEFINITION_SELECTION",
              "value": {
                "op": "read",
                "source": {
                  "ref": "DATA_RELOAD_CANDIDATE"
                }
              }
            }
          ]
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-059",
          "A19-062"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "FUNCTION_REJECT_RELOAD",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:reject_reload",
        "input_refs": [
          "DATA_RELOAD_VALID"
        ],
        "output_refs": [],
        "properties": {
          "semantic_role": "Fail originating reload without replacing active definitions",
          "failure_disposition": "HARD_FAIL",
          "runtime_failure_propagation": "OPEN",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-060",
          "ERROR-01"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_RELOAD_VALIDATION_CAUSES_COMMIT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_EVENT_CAUSE",
      "status": "unlocked",
      "value": {
        "link_type_ref": "event_cause",
        "parent_ref": "FUNCTION_VALIDATE_RELOAD",
        "child_ref": "EVENT_RELOAD_COMMIT",
        "properties": {
          "semantic_scope": "valid candidate only"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-059",
          "A19-060"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_RELOAD_VALIDATION_CAUSES_REJECT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_EVENT_CAUSE",
      "status": "unlocked",
      "value": {
        "link_type_ref": "event_cause",
        "parent_ref": "FUNCTION_VALIDATE_RELOAD",
        "child_ref": "EVENT_RELOAD_REJECT",
        "properties": {
          "semantic_scope": "invalid candidate only"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-060"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_RELOAD_COMMIT_CONDITION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_EVENT_CONDITION",
      "status": "unlocked",
      "value": {
        "link_type_ref": "event_condition",
        "parent_ref": "DATA_RELOAD_VALID",
        "child_ref": "EVENT_RELOAD_COMMIT",
        "properties": {
          "expected_value": true
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-060"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_RELOAD_REJECT_CONDITION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_EVENT_CONDITION",
      "status": "unlocked",
      "value": {
        "link_type_ref": "event_condition",
        "parent_ref": "DATA_RELOAD_VALID",
        "child_ref": "EVENT_RELOAD_REJECT",
        "properties": {
          "expected_value": false
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-060"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_RELOAD_COMMIT_HANDLER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_EVENT_HANDLER",
      "status": "unlocked",
      "value": {
        "link_type_ref": "event_handler",
        "parent_ref": "EVENT_RELOAD_COMMIT",
        "child_ref": "FUNCTION_COMMIT_RELOAD",
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-059"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_RELOAD_REJECT_HANDLER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_EVENT_HANDLER",
      "status": "unlocked",
      "value": {
        "link_type_ref": "event_handler",
        "parent_ref": "EVENT_RELOAD_REJECT",
        "child_ref": "FUNCTION_REJECT_RELOAD",
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-060"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_RELOAD_COMMIT_CAUSES_PRIME",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_EVENT_CAUSE",
      "status": "unlocked",
      "value": {
        "link_type_ref": "event_cause",
        "parent_ref": "FUNCTION_COMMIT_RELOAD",
        "child_ref": {
          "entity_ref": "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
          "property_ref": "EVENT_RELOAD_PRIME"
        },
        "properties": {
          "semantic_scope": "successful reload; precise trigger quiescence/publication ordering open"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-060"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_SELECTION_DATA_TRIGGER_DEFINITION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "definition_selection_scope",
        "parent_ref": "DATA_ACTIVE_DEFINITION_SELECTION",
        "child_ref": {
          "entity_ref": "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
          "property_ref": "DATA_TRIGGER_DEFINITION"
        },
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-059"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_SELECTION_DATA_EVENT_DEFINITION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "definition_selection_scope",
        "parent_ref": "DATA_ACTIVE_DEFINITION_SELECTION",
        "child_ref": {
          "entity_ref": "#LOGIC:AIGMOS19:HC.TER.EVENT",
          "property_ref": "DATA_EVENT_DEFINITION"
        },
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-059"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_SELECTION_DATA_RUNNER_DEFINITION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "definition_selection_scope",
        "parent_ref": "DATA_ACTIVE_DEFINITION_SELECTION",
        "child_ref": {
          "entity_ref": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
          "property_ref": "DATA_RUNNER_DEFINITION"
        },
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-059"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_EVENT_ACQUIRED_SELECTION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "retains_acquired_definition_snapshot",
        "parent_ref": {
          "entity_ref": "#LOGIC:AIGMOS19:HC.TER.EVENT",
          "property_ref": "DATA_EVENT_REQUEST"
        },
        "child_ref": "DATA_ACTIVE_DEFINITION_SELECTION",
        "properties": {
          "semantic_scope": "enqueue-time selection, not live lookup after reload"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-062"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    }
  ],
  "metadata": {
    "source_requirement_ids": [
      "A19-059",
      "A19-060",
      "A19-062",
      "A19-045",
      "CLEAN-005"
    ],
    "authority": "source_derived_shared_responsibility_not_new_core_mechanism_or_runtime_module"
  }
}
