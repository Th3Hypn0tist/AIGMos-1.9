{
  "id": "#LOGIC:AIGMOS19:BOOT",
  "name": "BOOT bootstrap and Error reporting",
  "entity_type_ref": "code",
  "status": "unlocked",
  "properties": [
    {
      "id": "DATA_BOOT_STATUS",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:boot_status",
        "value": null,
        "properties": {
          "semantic_role": "Boot initialization result, fatal when canonical ERROR"
        }
      },
      "metadata": {
        "authority": "confirmed_behavior"
      }
    },
    {
      "id": "FUNCTION_BOOT_FAILURE_REPORT",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:report_boot_failure",
        "input_refs": [],
        "output_refs": [
          "DATA_BOOT_STATUS"
        ],
        "properties": {
          "must_work_before_CS": true,
          "uses_shared_ERROR": true,
          "error_aborts_BOOT": true,
          "bootstrap_storage": "OPEN",
          "normalized_logic_body": "UNRESOLVED",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "authority": "functional_role_derived_not_exact_API"
      }
    },
    {
      "id": "LINK_BOOT_USES_ERROR",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_DEPENDENCY",
      "status": "unlocked",
      "value": {
        "link_type_ref": "dependency",
        "parent_ref": "#LOGIC:AIGMOS19:ERROR",
        "child_ref": "#LOGIC:AIGMOS19:BOOT",
        "properties": {}
      },
      "metadata": {
        "authority": "confirmed_dependency"
      }
    },
    {
      "id": "EVENT_BOOT_ABORT",
      "property_type_ref": "event",
      "ruleset_ref": "RULESET_EVENT",
      "status": "unlocked",
      "value": {
        "event_type_ref": "a19:boot_abort",
        "properties": {
          "semantic_role": "Abort initialization on actual BOOT ERROR; do not infer general whole-instance termination from other errors."
        }
      },
      "metadata": {
        "authority": "user_event_semantics_clarification_2026-12-01",
        "source_requirement_ids": [
          "ERROR-01",
          "ERROR-06"
        ]
      }
    },
    {
      "id": "FUNCTION_BOOT_ABORT",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:abort_boot",
        "input_refs": [
          "DATA_BOOT_STATUS"
        ],
        "output_refs": [],
        "properties": {
          "normalized_logic_body": "UNRESOLVED",
          "runtime_symbol": "UNRESOLVED",
          "semantic_role": "Abort initialization on actual BOOT ERROR; do not infer general whole-instance termination from other errors."
        }
      },
      "metadata": {
        "authority": "user_event_semantics_clarification_2026-12-01",
        "source_requirement_ids": [
          "ERROR-01",
          "ERROR-06"
        ]
      }
    },
    {
      "id": "LINK_BOOT_ABORT_HANDLER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_EVENT_HANDLER",
      "status": "unlocked",
      "value": {
        "link_type_ref": "event_handler",
        "parent_ref": "EVENT_BOOT_ABORT",
        "child_ref": "FUNCTION_BOOT_ABORT",
        "properties": {}
      },
      "metadata": {
        "authority": "user_event_semantics_clarification_2026-12-01",
        "source_requirement_ids": [
          "ERROR-01",
          "ERROR-06"
        ]
      }
    },
    {
      "id": "FUNCTION_LOAD_PROTECTED_CONFIG",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:load_protected_config",
        "input_refs": [],
        "output_refs": [],
        "properties": {
          "semantic_role": "Privileged BOOT config loader; no ordinary CS raw access and no wholesale STATE mirror",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "CLEAN-005"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "FUNCTION_VALIDATE_MOUNT_BINDINGS",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:validate_mount_bindings",
        "input_refs": [],
        "output_refs": [],
        "properties": {
          "semantic_role": "Validate required bindings/dependencies before active module initialization; unbound optional module inactive, missing required active binding fails BOOT",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-058"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "FUNCTION_RESTORE_TER_DEFINITIONS",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:restore_ter_definitions",
        "input_refs": [],
        "output_refs": [],
        "properties": {
          "semantic_role": "Restore persisted definitions deterministically before enabling trigger execution; no accidental firing",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-044",
          "A19-056"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "FUNCTION_EXECUTE_BOOT_CS",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:execute_boot_cs",
        "input_refs": [],
        "output_refs": [],
        "properties": {
          "semantic_role": "Optional boot.cs via CS; failure aborts boot without rollback or retry",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-066"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_BOOT_FAILURE_CAUSES_ABORT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK_EVENT_CAUSE",
      "status": "unlocked",
      "value": {
        "link_type_ref": "event_cause",
        "parent_ref": "FUNCTION_BOOT_FAILURE_REPORT",
        "child_ref": "EVENT_BOOT_ABORT",
        "properties": {
          "semantic_scope": "actual BOOT failure; not ordinary successful boot"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "BOOT-02",
          "ERROR-01"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    }
  ],
  "required_links": []
}
