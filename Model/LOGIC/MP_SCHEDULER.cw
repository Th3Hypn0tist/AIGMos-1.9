{
  "id": "#LOGIC:AIGMOS19:MP.SCHEDULER",
  "name": "MP Cooperative Scheduler",
  "entity_type_ref": "code",
  "status": "unlocked",
  "required_links": [],
  "properties": [
    {
      "id": "DATA_SCHEDULABLE_WORK",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:schedulable_work",
        "value": null,
        "properties": {
          "semantic_role": "Eligible INPUT when present, TER and Runner work; exact registration and task representation remain open"
        }
      }
    },
    {
      "id": "FUNCTION_SCHEDULE_WORK",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:schedule_work",
        "input_refs": [
          "DATA_SCHEDULABLE_WORK"
        ],
        "output_refs": [],
        "properties": {
          "policy": "round_robin",
          "priority": "equal",
          "cooperative": true,
          "scope": "MP runtime scheduling; not a sixth Hardcore mechanism",
          "source_requirement_ids": [
            "A19-068"
          ],
          "open": [
            "scheduler API",
            "yield/checkpoint contract",
            "task eligibility and precise rotation"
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
      "id": "LINK_SCHEDULES_HC_INPUT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "cooperative_scheduling_scope",
        "parent_ref": "#LOGIC:AIGMOS19:MP.SCHEDULER",
        "child_ref": "#LOGIC:AIGMOS19:HC.INPUT",
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-068"
        ],
        "authority": "source_derived_semantic_relation_not_runtime_import"
      }
    },
    {
      "id": "LINK_SCHEDULES_HC_TER_TRIGGER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "cooperative_scheduling_scope",
        "parent_ref": "#LOGIC:AIGMOS19:MP.SCHEDULER",
        "child_ref": "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-068"
        ],
        "authority": "source_derived_semantic_relation_not_runtime_import"
      }
    },
    {
      "id": "LINK_SCHEDULES_HC_TER_EVENT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "cooperative_scheduling_scope",
        "parent_ref": "#LOGIC:AIGMOS19:MP.SCHEDULER",
        "child_ref": "#LOGIC:AIGMOS19:HC.TER.EVENT",
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-068"
        ],
        "authority": "source_derived_semantic_relation_not_runtime_import"
      }
    },
    {
      "id": "LINK_SCHEDULES_HC_TER_RUNNER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "cooperative_scheduling_scope",
        "parent_ref": "#LOGIC:AIGMOS19:MP.SCHEDULER",
        "child_ref": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
        "properties": {}
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-068"
        ],
        "authority": "source_derived_semantic_relation_not_runtime_import"
      }
    }
  ],
  "metadata": {
    "source_requirement_ids": [
      "A19-068"
    ],
    "authority": "source_derived_semantic_role_no_runtime_correspondence"
  }
}
