{
  "id": "#ABS:AIGMOS19",
  "name": "AIGMos 1.9",
  "entity_type_ref": "abs",
  "status": "unlocked",
  "properties": [
    {
      "id": "LINK_ABS_AIGMOS19_HARDCORE__FROM__ABS_AIGMOS19",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#ABS:AIGMOS19",
        "child_ref": "#ABS:AIGMOS19:HARDCORE",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_CORE_MODULES__FROM__ABS_AIGMOS19",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#ABS:AIGMOS19",
        "child_ref": "#ABS:AIGMOS19:CORE_MODULES",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_SYSTEM_LIBRARIES__FROM__ABS_AIGMOS19",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#ABS:AIGMOS19",
        "child_ref": "#ABS:AIGMOS19:SYSTEM_LIBRARIES",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_SYSTEM_MODULES__FROM__ABS_AIGMOS19",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#ABS:AIGMOS19",
        "child_ref": "#ABS:AIGMOS19:SYSTEM_MODULES",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_USER_MODULES__FROM__ABS_AIGMOS19",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#ABS:AIGMOS19",
        "child_ref": "#ABS:AIGMOS19:USER_MODULES",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_BUILD_TOOL__FROM__ABS_AIGMOS19",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#ABS:AIGMOS19",
        "child_ref": "#ABS:AIGMOS19:BUILD_TOOL",
        "properties": {}
      }
    },
    {
      "id": "LINK_LOGIC_AIGMOS19_BOOT__FROM__ABS_AIGMOS19",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#ABS:AIGMOS19",
        "child_ref": "#LOGIC:AIGMOS19:BOOT",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_HARDCORE_INPUT__FROM__ABS_AIGMOS19_HARDCORE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#ABS:AIGMOS19:HARDCORE",
        "child_ref": "#LOGIC:AIGMOS19:HC.INPUT",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_HARDCORE_STATE__FROM__ABS_AIGMOS19_HARDCORE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#ABS:AIGMOS19:HARDCORE",
        "child_ref": "#LOGIC:AIGMOS19:HC.STATE",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_HARDCORE_TER__FROM__ABS_AIGMOS19_HARDCORE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#ABS:AIGMOS19:HARDCORE",
        "child_ref": "#ABS:AIGMOS19:HARDCORE:TER",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_HARDCORE_EXPOSE__FROM__ABS_AIGMOS19_HARDCORE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#ABS:AIGMOS19:HARDCORE",
        "child_ref": "#LOGIC:AIGMOS19:HC.EXPOSE",
        "properties": {}
      }
    },
    {
      "id": "LINK_LOGIC_AIGMOS19_HC_CS__FROM__ABS_AIGMOS19_HARDCORE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#ABS:AIGMOS19:HARDCORE",
        "child_ref": "#LOGIC:AIGMOS19:HC.CS",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_HARDCORE_TER_TRIGGER__FROM__ABS_AIGMOS19_HARDCORE_TER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#ABS:AIGMOS19:HARDCORE:TER",
        "child_ref": "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_HARDCORE_TER_EVENT__FROM__ABS_AIGMOS19_HARDCORE_TER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#ABS:AIGMOS19:HARDCORE:TER",
        "child_ref": "#LOGIC:AIGMOS19:HC.TER.EVENT",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_HARDCORE_TER_RUNNER__FROM__ABS_AIGMOS19_HARDCORE_TER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#ABS:AIGMOS19:HARDCORE:TER",
        "child_ref": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
        "properties": {}
      }
    },
    {
      "id": "LINK_LOGIC_AIGMOS19_ERROR__FROM__ABS_AIGMOS19_SYSTEM_LIBRARIES",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#ABS:AIGMOS19:SYSTEM_LIBRARIES",
        "child_ref": "#LOGIC:AIGMOS19:ERROR",
        "properties": {}
      }
    },
    {
      "id": "LINK_LOGIC_AIGMOS19_LOGGING__FROM__ABS_AIGMOS19_SYSTEM_LIBRARIES",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#ABS:AIGMOS19:SYSTEM_LIBRARIES",
        "child_ref": "#LOGIC:AIGMOS19:LOGGING",
        "properties": {}
      }
    },
    {
      "id": "LINK_ABS_AIGMOS19_SYSTEM_LIBRARIES_EXP__FROM__ABS_AIGMOS19_SYSTEM_LIBRARIES",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#ABS:AIGMOS19:SYSTEM_LIBRARIES",
        "child_ref": "#ABS:AIGMOS19:SYSTEM_LIBRARIES:EXP",
        "properties": {}
      }
    },
    {
      "id": "LINK_LOGIC_AIGMOS19_MP_SCHEDULER__FROM__ABS_AIGMOS19",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#ABS:AIGMOS19",
        "child_ref": "#LOGIC:AIGMOS19:MP.SCHEDULER",
        "properties": {}
      }
    },
    {
      "id": "LINK_LOGIC_AIGMOS19_HC_STATE_MEM__FROM__LOGIC_AIGMOS19_HC_STATE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#LOGIC:AIGMOS19:HC.STATE",
        "child_ref": "#LOGIC:AIGMOS19:HC.STATE.MEM",
        "properties": {}
      }
    },
    {
      "id": "LINK_LOGIC_AIGMOS19_HC_STATE_FILE__FROM__LOGIC_AIGMOS19_HC_STATE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#LOGIC:AIGMOS19:HC.STATE",
        "child_ref": "#LOGIC:AIGMOS19:HC.STATE.FILE",
        "properties": {}
      }
    },
    {
      "id": "LINK_LOGIC_AIGMOS19_HC_TER_RELOAD__FROM__ABS_AIGMOS19_HARDCORE_TER",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "#ABS:AIGMOS19",
        "parent_ref": "#ABS:AIGMOS19:HARDCORE:TER",
        "child_ref": "#LOGIC:AIGMOS19:HC.TER.RELOAD",
        "properties": {}
      }
    }
  ]
}
