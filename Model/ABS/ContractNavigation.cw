{
  "id": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
  "name": "Contract navigation",
  "entity_type_ref": "abs",
  "status": "unlocked",
  "properties": [
    {
      "id": "LINK_ABS_AIGMOS19_HARDCORE__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#ABS:AIGMOS19:HARDCORE",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_HARDCORE_HARDCORE_SET__FROM__ABS_AIGMOS19_HARDCORE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:HARDCORE",
        "child_ref": "#CTRCT:AIGMOS19:HARDCORE:HARDCORE_SET",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_HARDCORE_INPUT__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#LOGIC:AIGMOS19:HC.INPUT",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_HARDCORE_INPUT_STATE_GATE__FROM__ABS_AIGMOS19_HARDCORE_INPUT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.INPUT",
        "child_ref": "#CTRCT:AIGMOS19:HARDCORE:INPUT_STATE_GATE",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_HARDCORE_STATE__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#LOGIC:AIGMOS19:HC.STATE",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_HARDCORE_STATE_ACCESS__FROM__ABS_AIGMOS19_HARDCORE_STATE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.STATE",
        "child_ref": "#CTRCT:AIGMOS19:HARDCORE:STATE_ACCESS",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_HARDCORE_TER__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#ABS:AIGMOS19:HARDCORE:TER",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_HARDCORE_TER_EXECUTION__FROM__ABS_AIGMOS19_HARDCORE_TER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:HARDCORE:TER",
        "child_ref": "#CTRCT:AIGMOS19:HARDCORE:TER_EXECUTION",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_TER_TER_PERSISTENCE_CLOSURE__FROM__ABS_AIGMOS19_HARDCORE_TER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:HARDCORE:TER",
        "child_ref": "#CTRCT:AIGMOS19:TER:TER_PERSISTENCE_CLOSURE",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_HARDCORE_TER_TRIGGER__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_HARDCORE_TER_EXECUTION__FROM__ABS_AIGMOS19_HARDCORE_TER_TRIGGER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
        "child_ref": "#CTRCT:AIGMOS19:HARDCORE:TER_EXECUTION",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_HARDCORE_TER_EVENT__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#LOGIC:AIGMOS19:HC.TER.EVENT",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_TER_EVENT_QUEUE__FROM__ABS_AIGMOS19_HARDCORE_TER_EVENT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.EVENT",
        "child_ref": "#CTRCT:AIGMOS19:TER:EVENT_QUEUE",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_HARDCORE_TER_RUNNER__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_TER_RUNNER_QUEUE__FROM__ABS_AIGMOS19_HARDCORE_TER_RUNNER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
        "child_ref": "#CTRCT:AIGMOS19:TER:RUNNER_QUEUE",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_TER_RUNNER_CONTROL__FROM__ABS_AIGMOS19_HARDCORE_TER_RUNNER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
        "child_ref": "#CTRCT:AIGMOS19:TER:RUNNER_CONTROL",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_TER_RUNNER_TARGET_MODES__FROM__ABS_AIGMOS19_HARDCORE_TER_RUNNER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
        "child_ref": "#CTRCT:AIGMOS19:TER:RUNNER_TARGET_MODES",
        "properties": {}
      }
    },
    {
      "id": "LINK_LOGIC_AIGMOS19_HC_CS__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#LOGIC:AIGMOS19:HC.CS",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_HARDCORE_CS_EXECUTION__FROM__LOGIC_AIGMOS19_HC_CS",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.CS",
        "child_ref": "#CTRCT:AIGMOS19:HARDCORE:CS_EXECUTION",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_HARDCORE_EXPOSE__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#LOGIC:AIGMOS19:HC.EXPOSE",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_HARDCORE_EXPOSE_BOUNDARY__FROM__ABS_AIGMOS19_HARDCORE_EXPOSE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.EXPOSE",
        "child_ref": "#CTRCT:AIGMOS19:HARDCORE:EXPOSE_BOUNDARY",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_CORE_MODULES__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#ABS:AIGMOS19:CORE_MODULES",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_MODULES_MODULE_DEPENDENCY_CLASSES__FROM__ABS_AIGMOS19_CORE_MODULES",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CORE_MODULES",
        "child_ref": "#CTRCT:AIGMOS19:MODULES:MODULE_DEPENDENCY_CLASSES",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_MODULES_OPTIONAL_STRUCTURE__FROM__ABS_AIGMOS19_CORE_MODULES",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CORE_MODULES",
        "child_ref": "#CTRCT:AIGMOS19:MODULES:OPTIONAL_STRUCTURE",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_PLATFORM_MINIMAL_MP_NO_STRUCTURE__FROM__ABS_AIGMOS19_CORE_MODULES",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CORE_MODULES",
        "child_ref": "#CTRCT:AIGMOS19:PLATFORM:MINIMAL_MP_NO_STRUCTURE",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_SYSTEM_LIBRARIES__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#ABS:AIGMOS19:SYSTEM_LIBRARIES",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_MODULES_MODULE_DEPENDENCY_CLASSES__FROM__ABS_AIGMOS19_SYSTEM_LIBRARIES",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:SYSTEM_LIBRARIES",
        "child_ref": "#CTRCT:AIGMOS19:MODULES:MODULE_DEPENDENCY_CLASSES",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_SYSTEM_LIBRARIES_EXP__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#ABS:AIGMOS19:SYSTEM_LIBRARIES:EXP",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_EXP_EXP_CLASSIFICATION__FROM__ABS_AIGMOS19_SYSTEM_LIBRARIES_EXP",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:SYSTEM_LIBRARIES:EXP",
        "child_ref": "#CTRCT:AIGMOS19:EXP:EXP_CLASSIFICATION",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_SYSTEM_MODULES__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#ABS:AIGMOS19:SYSTEM_MODULES",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_MODULES_MODULE_DEPENDENCY_CLASSES__FROM__ABS_AIGMOS19_SYSTEM_MODULES",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:SYSTEM_MODULES",
        "child_ref": "#CTRCT:AIGMOS19:MODULES:MODULE_DEPENDENCY_CLASSES",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_MODULES_MODULE_PRIMITIVES__FROM__ABS_AIGMOS19_SYSTEM_MODULES",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:SYSTEM_MODULES",
        "child_ref": "#CTRCT:AIGMOS19:MODULES:MODULE_PRIMITIVES",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_USER_MODULES__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#ABS:AIGMOS19:USER_MODULES",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_MODULES_MODULE_DEPENDENCY_CLASSES__FROM__ABS_AIGMOS19_USER_MODULES",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:USER_MODULES",
        "child_ref": "#CTRCT:AIGMOS19:MODULES:MODULE_DEPENDENCY_CLASSES",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_MODULES_MODULE_PRIMITIVES__FROM__ABS_AIGMOS19_USER_MODULES",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:USER_MODULES",
        "child_ref": "#CTRCT:AIGMOS19:MODULES:MODULE_PRIMITIVES",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_BUILD_TOOL__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#ABS:AIGMOS19:BUILD_TOOL",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_BUILD_BUILDER_ROLE__FROM__ABS_AIGMOS19_BUILD_TOOL",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:BUILD_TOOL",
        "child_ref": "#CTRCT:AIGMOS19:BUILD:BUILDER_ROLE",
        "properties": {}
      }
    },
    {
      "id": "LINK_LOGIC_AIGMOS19_ERROR__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#LOGIC:AIGMOS19:ERROR",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_ERROR_SHARED_ERROR_LIBRARY__FROM__LOGIC_AIGMOS19_ERROR",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:ERROR",
        "child_ref": "#CTRCT:AIGMOS19:ERROR:SHARED_ERROR_LIBRARY",
        "properties": {}
      }
    },
    {
      "id": "LINK_LOGIC_AIGMOS19_LOGGING__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#LOGIC:AIGMOS19:LOGGING",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_LOGGING_MODE_DEPENDENCIES__FROM__LOGIC_AIGMOS19_LOGGING",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:LOGGING",
        "child_ref": "#CTRCT:AIGMOS19:LOGGING:MODE_DEPENDENCIES",
        "properties": {}
      }
    },
    {
      "id": "LINK_LOGIC_AIGMOS19_BOOT__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#LOGIC:AIGMOS19:BOOT",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_BOOT_EARLY_BOOT_ERROR__FROM__LOGIC_AIGMOS19_BOOT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:BOOT",
        "child_ref": "#CTRCT:AIGMOS19:BOOT:EARLY_BOOT_ERROR",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_HARDCORE_INPUT_STATE_GATE__FROM__LOGIC_AIGMOS19_HC_STATE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.STATE",
        "child_ref": "#CTRCT:AIGMOS19:HARDCORE:INPUT_STATE_GATE",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_HARDCORE_STATE_ACCESS__FROM__LOGIC_AIGMOS19_HC_INPUT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.INPUT",
        "child_ref": "#CTRCT:AIGMOS19:HARDCORE:STATE_ACCESS",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_HARDCORE_STATE_ACCESS__FROM__LOGIC_AIGMOS19_HC_CS",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.CS",
        "child_ref": "#CTRCT:AIGMOS19:HARDCORE:STATE_ACCESS",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_HARDCORE_TER_EXECUTION__FROM__LOGIC_AIGMOS19_HC_TER_EVENT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.EVENT",
        "child_ref": "#CTRCT:AIGMOS19:HARDCORE:TER_EXECUTION",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_HARDCORE_TER_EXECUTION__FROM__LOGIC_AIGMOS19_HC_TER_RUNNER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
        "child_ref": "#CTRCT:AIGMOS19:HARDCORE:TER_EXECUTION",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_HARDCORE_TER_CS_BOUNDARY__FROM__LOGIC_AIGMOS19_HC_TER_TRIGGER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
        "child_ref": "#CTRCT:AIGMOS19:HARDCORE:TER_CS_BOUNDARY",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_HARDCORE_TER_CS_BOUNDARY__FROM__LOGIC_AIGMOS19_HC_TER_RUNNER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
        "child_ref": "#CTRCT:AIGMOS19:HARDCORE:TER_CS_BOUNDARY",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_HARDCORE_TER_CS_BOUNDARY__FROM__LOGIC_AIGMOS19_HC_CS",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.CS",
        "child_ref": "#CTRCT:AIGMOS19:HARDCORE:TER_CS_BOUNDARY",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_HARDCORE_TRIGGER_PREDICATES__FROM__LOGIC_AIGMOS19_HC_TER_TRIGGER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
        "child_ref": "#CTRCT:AIGMOS19:HARDCORE:TRIGGER_PREDICATES",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_HARDCORE_EXPOSE_OSC_OWNERSHIP__FROM__LOGIC_AIGMOS19_HC_EXPOSE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.EXPOSE",
        "child_ref": "#CTRCT:AIGMOS19:HARDCORE:EXPOSE_OSC_OWNERSHIP",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_HARDCORE_EXPOSE_TRANSPORT_PRUNING__FROM__LOGIC_AIGMOS19_HC_EXPOSE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.EXPOSE",
        "child_ref": "#CTRCT:AIGMOS19:HARDCORE:EXPOSE_TRANSPORT_PRUNING",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_TER_RELOAD_ATOMICITY__FROM__LOGIC_AIGMOS19_HC_TER_TRIGGER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
        "child_ref": "#CTRCT:AIGMOS19:TER:RELOAD_ATOMICITY",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_TER_RELOAD_ATOMICITY__FROM__LOGIC_AIGMOS19_HC_TER_EVENT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.EVENT",
        "child_ref": "#CTRCT:AIGMOS19:TER:RELOAD_ATOMICITY",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_TER_RELOAD_ATOMICITY__FROM__LOGIC_AIGMOS19_HC_TER_RUNNER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
        "child_ref": "#CTRCT:AIGMOS19:TER:RELOAD_ATOMICITY",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_TER_TER_PERSISTENCE_CLOSURE__FROM__LOGIC_AIGMOS19_HC_TER_TRIGGER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
        "child_ref": "#CTRCT:AIGMOS19:TER:TER_PERSISTENCE_CLOSURE",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_TER_TER_PERSISTENCE_CLOSURE__FROM__LOGIC_AIGMOS19_HC_TER_EVENT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.EVENT",
        "child_ref": "#CTRCT:AIGMOS19:TER:TER_PERSISTENCE_CLOSURE",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_TER_TER_PERSISTENCE_CLOSURE__FROM__LOGIC_AIGMOS19_HC_TER_RUNNER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
        "child_ref": "#CTRCT:AIGMOS19:TER:TER_PERSISTENCE_CLOSURE",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_STATE_KV_SYMBOL_ROOT__FROM__LOGIC_AIGMOS19_HC_STATE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.STATE",
        "child_ref": "#CTRCT:AIGMOS19:STATE:KV_SYMBOL_ROOT",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_STORAGE_MEM_FILE_DEFINITIONS__FROM__LOGIC_AIGMOS19_HC_STATE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.STATE",
        "child_ref": "#CTRCT:AIGMOS19:STORAGE:MEM_FILE_DEFINITIONS",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_STORAGE_MEM_FILE_DEFINITIONS__FROM__LOGIC_AIGMOS19_HC_TER_TRIGGER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
        "child_ref": "#CTRCT:AIGMOS19:STORAGE:MEM_FILE_DEFINITIONS",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_STORAGE_MEM_FILE_DEFINITIONS__FROM__LOGIC_AIGMOS19_HC_TER_EVENT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.EVENT",
        "child_ref": "#CTRCT:AIGMOS19:STORAGE:MEM_FILE_DEFINITIONS",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_STORAGE_MEM_FILE_DEFINITIONS__FROM__LOGIC_AIGMOS19_HC_TER_RUNNER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
        "child_ref": "#CTRCT:AIGMOS19:STORAGE:MEM_FILE_DEFINITIONS",
        "properties": {}
      }
    },
    {
      "id": "LINK_LOGIC_AIGMOS19_MP_SCHEDULER__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#LOGIC:AIGMOS19:MP.SCHEDULER",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_PLATFORM_COOPERATIVE_SCHEDULER__FROM__LOGIC_AIGMOS19_MP_SCHEDULER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:MP.SCHEDULER",
        "child_ref": "#CTRCT:AIGMOS19:PLATFORM:COOPERATIVE_SCHEDULER",
        "properties": {}
      }
    },
    {
      "id": "LINK_LOGIC_AIGMOS19_HC_STATE_MEM__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#LOGIC:AIGMOS19:HC.STATE.MEM",
        "properties": {}
      }
    },
    {
      "id": "LINK_LOGIC_AIGMOS19_HC_STATE_FILE__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#LOGIC:AIGMOS19:HC.STATE.FILE",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_STORAGE_MEM_FILE_DEFINITIONS__FROM__LOGIC_AIGMOS19_HC_STATE_MEM",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.STATE.MEM",
        "child_ref": "#CTRCT:AIGMOS19:STORAGE:MEM_FILE_DEFINITIONS",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_STORAGE_MEM_FILE_DEFINITIONS__FROM__LOGIC_AIGMOS19_HC_STATE_FILE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.STATE.FILE",
        "child_ref": "#CTRCT:AIGMOS19:STORAGE:MEM_FILE_DEFINITIONS",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_TER_TER_PERSISTENCE_CLOSURE__FROM__LOGIC_AIGMOS19_BOOT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:BOOT",
        "child_ref": "#CTRCT:AIGMOS19:TER:TER_PERSISTENCE_CLOSURE",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_TER_TER_PERSISTENCE_CLOSURE__FROM__LOGIC_AIGMOS19_HC_STATE_FILE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.STATE.FILE",
        "child_ref": "#CTRCT:AIGMOS19:TER:TER_PERSISTENCE_CLOSURE",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_STORAGE_TER_DEFINITION_DOCUMENTS__FROM__LOGIC_AIGMOS19_HC_TER_TRIGGER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
        "child_ref": "#CTRCT:AIGMOS19:STORAGE:TER_DEFINITION_DOCUMENTS",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_STORAGE_TER_DEFINITION_DOCUMENTS__FROM__LOGIC_AIGMOS19_HC_TER_EVENT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.EVENT",
        "child_ref": "#CTRCT:AIGMOS19:STORAGE:TER_DEFINITION_DOCUMENTS",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_STORAGE_TER_DEFINITION_DOCUMENTS__FROM__LOGIC_AIGMOS19_HC_TER_RUNNER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
        "child_ref": "#CTRCT:AIGMOS19:STORAGE:TER_DEFINITION_DOCUMENTS",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_STORAGE_TER_DEFINITION_DOCUMENTS__FROM__LOGIC_AIGMOS19_HC_STATE_FILE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.STATE.FILE",
        "child_ref": "#CTRCT:AIGMOS19:STORAGE:TER_DEFINITION_DOCUMENTS",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_STORAGE_ATOMIC_FILE_SAVE__FROM__LOGIC_AIGMOS19_HC_STATE_FILE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.STATE.FILE",
        "child_ref": "#CTRCT:AIGMOS19:STORAGE:ATOMIC_FILE_SAVE",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_STORAGE_ATOMIC_FILE_SAVE__FROM__LOGIC_AIGMOS19_BOOT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:BOOT",
        "child_ref": "#CTRCT:AIGMOS19:STORAGE:ATOMIC_FILE_SAVE",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_TER_PERSISTED_REFERENCE_CLOSURE__FROM__LOGIC_AIGMOS19_HC_TER_TRIGGER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
        "child_ref": "#CTRCT:AIGMOS19:TER:PERSISTED_REFERENCE_CLOSURE",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_TER_PERSISTED_REFERENCE_CLOSURE__FROM__LOGIC_AIGMOS19_HC_TER_EVENT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.EVENT",
        "child_ref": "#CTRCT:AIGMOS19:TER:PERSISTED_REFERENCE_CLOSURE",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_TER_PERSISTED_REFERENCE_CLOSURE__FROM__LOGIC_AIGMOS19_HC_TER_RUNNER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
        "child_ref": "#CTRCT:AIGMOS19:TER:PERSISTED_REFERENCE_CLOSURE",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_STORAGE_MOUNT_BINDINGS__FROM__LOGIC_AIGMOS19_BOOT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:BOOT",
        "child_ref": "#CTRCT:AIGMOS19:STORAGE:MOUNT_BINDINGS",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_STORAGE_MOUNT_BINDINGS__FROM__LOGIC_AIGMOS19_HC_STATE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.STATE",
        "child_ref": "#CTRCT:AIGMOS19:STORAGE:MOUNT_BINDINGS",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_SYSTEM_DATA_OWNER_ISOLATION__FROM__LOGIC_AIGMOS19_HC_STATE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.STATE",
        "child_ref": "#CTRCT:AIGMOS19:SYSTEM:DATA_OWNER_ISOLATION",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_SYSTEM_DATA_OWNER_ISOLATION__FROM__LOGIC_AIGMOS19_HC_TER_TRIGGER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
        "child_ref": "#CTRCT:AIGMOS19:SYSTEM:DATA_OWNER_ISOLATION",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_SYSTEM_DATA_OWNER_ISOLATION__FROM__LOGIC_AIGMOS19_HC_TER_EVENT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.EVENT",
        "child_ref": "#CTRCT:AIGMOS19:SYSTEM:DATA_OWNER_ISOLATION",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_SYSTEM_DATA_OWNER_ISOLATION__FROM__LOGIC_AIGMOS19_HC_TER_RUNNER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
        "child_ref": "#CTRCT:AIGMOS19:SYSTEM:DATA_OWNER_ISOLATION",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_CONFIG_PROTECTED_CONFIG_ACCESS__FROM__LOGIC_AIGMOS19_BOOT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:BOOT",
        "child_ref": "#CTRCT:AIGMOS19:CONFIG:PROTECTED_CONFIG_ACCESS",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_CONFIG_PROTECTED_CONFIG_ACCESS__FROM__LOGIC_AIGMOS19_HC_CS",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.CS",
        "child_ref": "#CTRCT:AIGMOS19:CONFIG:PROTECTED_CONFIG_ACCESS",
        "properties": {}
      }
    },
    {
      "id": "LINK_LOGIC_AIGMOS19_HC_TER_RELOAD__FROM__ABS_AIGMOS19_CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#LOGIC:AIGMOS19:HC.TER.RELOAD",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_TER_RELOAD_ATOMICITY__FROM__LOGIC_AIGMOS19_HC_TER_RELOAD",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.RELOAD",
        "child_ref": "#CTRCT:AIGMOS19:TER:RELOAD_ATOMICITY",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_TER_RELOAD_ATOMICITY__FROM__LOGIC_AIGMOS19_HC_CS",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.CS",
        "child_ref": "#CTRCT:AIGMOS19:TER:RELOAD_ATOMICITY",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_TER_TER_PERSISTENCE_CLOSURE__FROM__LOGIC_AIGMOS19_HC_TER_RELOAD",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.TER.RELOAD",
        "child_ref": "#CTRCT:AIGMOS19:TER:TER_PERSISTENCE_CLOSURE",
        "properties": {}
      }
    },
    {
      "id": "LINK_ESP8266_OSC_OUT_ONLY__FROM__OSC_OUT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:OSC.OUT",
        "child_ref": "#CTRCT:AIGMOS19:PLATFORM:ESP8266_OSC_OUT_ONLY",
        "properties": {}
      }
    },
    {
      "id": "LINK_OSC_OUT__FROM__CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#LOGIC:AIGMOS19:OSC.OUT",
        "properties": {}
      }
    },
    {
      "id": "LINK_EXPOSE_OSC_DIRECTION_BOUNDARY__FROM__OSC_OUT",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:OSC.OUT",
        "child_ref": "#CTRCT:AIGMOS19:HARDCORE:EXPOSE_OSC_OWNERSHIP",
        "properties": {}
      }
    },
    {
      "id": "LINK_ESP8266_CONFIGURATION_EXPOSE__FROM__EXPOSE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.EXPOSE",
        "child_ref": "#CTRCT:AIGMOS19:PLATFORM:ESP8266_OSC_OUT_ONLY",
        "properties": {}
      }
    },
    {
      "id": "LINK_NODEMANAGER__FROM__CONTRACT_NAVIGATION",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "child_ref": "#LOGIC:AIGMOS19:NODEMANAGER",
        "properties": {}
      }
    },
    {
      "id": "LINK_SERIAL_CS__FROM__NODEMANAGER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:NODEMANAGER",
        "child_ref": "#CTRCT:AIGMOS19:NODEMANAGER:SERIAL_CS",
        "properties": {}
      }
    },
    {
      "id": "LINK_SERIAL_CS__FROM__EXPOSE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#LOGIC:AIGMOS19:HC.EXPOSE",
        "child_ref": "#CTRCT:AIGMOS19:NODEMANAGER:SERIAL_CS",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_MODULES_EXTERNAL_COMMUNICATION__FROM__ABS_AIGMOS19_CORE_MODULES",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CORE_MODULES",
        "child_ref": "#CTRCT:AIGMOS19:MODULES:EXTERNAL_COMMUNICATION",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_MODULES_EXTERNAL_COMMUNICATION__FROM__ABS_AIGMOS19_SYSTEM_MODULES",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:SYSTEM_MODULES",
        "child_ref": "#CTRCT:AIGMOS19:MODULES:EXTERNAL_COMMUNICATION",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_MODULES_EXTERNAL_COMMUNICATION__FROM__ABS_AIGMOS19_USER_MODULES",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:USER_MODULES",
        "child_ref": "#CTRCT:AIGMOS19:MODULES:EXTERNAL_COMMUNICATION",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_MODULES_BACKEND__FROM__ABS_AIGMOS19_SYSTEM_MODULES",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:SYSTEM_MODULES",
        "child_ref": "#CTRCT:AIGMOS19:MODULES:BACKEND",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_MODULES_BACKEND__FROM__ABS_AIGMOS19_USER_MODULES",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:USER_MODULES",
        "child_ref": "#CTRCT:AIGMOS19:MODULES:BACKEND",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_MODULES_COMMON_MANIFEST__FROM__ABS_AIGMOS19_CORE_MODULES",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:CORE_MODULES",
        "child_ref": "#CTRCT:AIGMOS19:MODULES:COMMON_MANIFEST",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_MODULES_COMMON_MANIFEST__FROM__ABS_AIGMOS19_SYSTEM_MODULES",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:SYSTEM_MODULES",
        "child_ref": "#CTRCT:AIGMOS19:MODULES:COMMON_MANIFEST",
        "properties": {}
      }
    },
    {
      "id": "LINK_CTRCT_AIGMOS19_MODULES_COMMON_MANIFEST__FROM__ABS_AIGMOS19_USER_MODULES",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
        "parent_ref": "#ABS:AIGMOS19:USER_MODULES",
        "child_ref": "#CTRCT:AIGMOS19:MODULES:COMMON_MANIFEST",
        "properties": {}
      }
    }
  ]
}
