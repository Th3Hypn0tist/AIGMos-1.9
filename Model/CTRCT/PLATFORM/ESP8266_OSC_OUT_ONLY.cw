{
  "id": "#CTRCT:AIGMOS19:PLATFORM:ESP8266_OSC_OUT_ONLY",
  "name": "PLATFORM / ESP8266 OSC OUT AND CONFIGURATION EXPOSE",
  "entity_type_ref": "contract",
  "status": "unlocked",
  "members": [
    {
      "entity_ref": "#LOGIC:AIGMOS19:OSC.OUT",
      "property_ref": "FUNCTION_OSC_OUT"
    },
    "#LOGIC:AIGMOS19:HC.EXPOSE"
  ],
  "properties": [
    {
      "id": "REQUIREMENTS",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "A19_DECLARED_REQUIREMENTS",
        "value": {
          "requirements": [
            {
              "id": "ESP8266-003",
              "requirement": "The immediate ESP8266 node requires OSC out for outbound communication and at least one EXPOSE interface for control configuration on the node. OSC out is not EXPOSE. The exact configuration interface and its retention or removal after configuration are not yet selected. The common Hardcore mechanism set and ESP32-C6 reference target remain unchanged.",
              "source_file": "developer/contracts/AIGMos_1.9_ESP8266_Configuration_Expose_Delta_v0.1.0.json",
              "source_record_ref": "ESP8266-003",
              "provenance_class": "registered_development_decision",
              "status": "unlocked"
            }
          ]
        },
        "properties": {}
      }
    },
    {
      "id": "COMMUNICATION_SELECTION",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:target_communication_selection",
        "value": {
          "hardware": "ESP8266",
          "required_outbound": [
            {
              "entity_ref": "#LOGIC:AIGMOS19:OSC.OUT",
              "property_ref": "FUNCTION_OSC_OUT"
            }
          ],
          "configuration_expose": {
            "required": true,
            "minimum_selected_interfaces": 1,
            "selected_interfaces": null,
            "selection_status": "OPEN",
            "purpose": "control_configuration",
            "post_configuration_retention": "OPEN"
          }
        },
        "properties": {
          "scope": "desired target selection, not runtime config or derived dependency closure",
          "authority": "user_confirmed_deployment_scope"
        }
      }
    }
  ],
  "metadata": {
    "source_document": "developer/contracts/AIGMos_1.9_ESP8266_Configuration_Expose_Delta_v0.1.0.json",
    "source_requirement_ids": [
      "ESP8266-003"
    ],
    "review_status": "UNLOCKED"
  }
}
