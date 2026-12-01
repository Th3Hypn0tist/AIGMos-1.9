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
    },
    {
      "id": "LINK_TRIGGER_REQUIRES_CS",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_DEPENDENCY",
      "status": "unlocked",
      "value": {
        "link_type_ref": "dependency",
        "parent_ref": "#LOGIC:AIGMOS19:HC.CS",
        "child_ref": "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-009"
        ],
        "authority": "source_derived_semantic_relation_not_runtime_import"
      }
    },
    {
      "id": "LINK_TRIGGER_CS_MEDIATED_READ",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "cs_mediated_state_read",
        "parent_ref": {
          "entity_ref": "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
          "property_ref": "FUNCTION_EVALUATE_PREDICATE"
        },
        "child_ref": "#LOGIC:AIGMOS19:HC.CS",
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-009"
        ],
        "authority": "source_derived_semantic_relation_not_runtime_import"
      }
    },
    {
      "id": "FUNCTION_ACTIVATE_TRIGGER",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:activate_trigger",
        "input_refs": [
          "DATA_TRIGGER_DEFINITION",
          "DATA_PREDICATE_RESULT"
        ],
        "output_refs": [],
        "properties": {
          "scope": "actual trigger activation only, not every evaluation; condition/timing/edge semantics unresolved",
          "source_requirement_ids": [
            "A19-008",
            "A19-010",
            "A19-060"
          ],
          "runtime_symbol": "UNRESOLVED",
          "normalized_logic_body": "UNRESOLVED"
        }
      },
      "metadata": {
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_TRIGGER_ACTIVATION_CAUSES_EVENT_REQUEST",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_EVENT_CAUSE",
      "status": "unlocked",
      "value": {
        "link_type_ref": "event_cause",
        "parent_ref": "FUNCTION_ACTIVATE_TRIGGER",
        "child_ref": {
          "entity_ref": "#LOGIC:AIGMOS19:HC.TER.EVENT",
          "property_ref": "EVENT_ADMISSION_REQUEST"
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
      "id": "FUNCTION_VALIDATE_DEFINITION",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:validate_trigger_definition",
        "input_refs": [
          "DATA_TRIGGER_DEFINITION"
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
      "id": "LINK_TRIGGER_DEFINITION_FILE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "explicit_definition_persistence",
        "parent_ref": {
          "entity_ref": "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
          "property_ref": "DATA_TRIGGER_DEFINITION"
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
      "id": "FUNCTION_PRIME_TRIGGER",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:prime_trigger",
        "input_refs": [
          "DATA_TRIGGER_DEFINITION"
        ],
        "output_refs": [],
        "properties": {
          "semantic_role": "Re-prime trigger from current STATE via CS without emitting TER Events",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-060",
          "A19-009"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "EVENT_RELOAD_PRIME",
      "property_type_ref": "event",
      "ruleset_ref": "RULESET_EVENT",
      "status": "unlocked",
      "value": {
        "event_type_ref": "a19:ter_reload_prime",
        "properties": {
          "semantic_role": "Successful reload requires trigger re-priming from current STATE without TER event emission"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-060"
        ],
        "authority": "CW_semantic_event_not_additional_runtime_queue"
      }
    },
    {
      "id": "LINK_RELOAD_PRIME_HANDLER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_EVENT_HANDLER",
      "status": "unlocked",
      "value": {
        "link_type_ref": "event_handler",
        "parent_ref": "EVENT_RELOAD_PRIME",
        "child_ref": "FUNCTION_PRIME_TRIGGER",
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-060"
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
      "A19-010",
      "A19-060"
    ],
    "authority": "source_derived_semantic_role_no_runtime_correspondence"
  }
}
