{
  "id": "#CTRCT:AIGMOS19:PLATFORM:ESP8266_OSC_OUT_ONLY",
  "name": "PLATFORM / ESP8266 OSC OUT ONLY",
  "entity_type_ref": "contract",
  "status": "unlocked",
  "members": [
    {
      "entity_ref": "#LOGIC:AIGMOS19:HC.EXPOSE",
      "property_ref": "FUNCTION_OSC_OUT"
    }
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
              "id": "ESP8266-001",
              "requirement": "For the immediate ESP8266 node deployment, OSC out is the only required EXPOSE transport capability. OSC in and other EXPOSE transports are not selected for this deployment. This does not change general EXPOSE capabilities or the ESP32-C6 reference target.",
              "source_file": "developer/contracts/AIGMos_1.9_ESP8266_OSC_Out_Delta_v0.1.0.json",
              "source_record_ref": "ESP8266-001",
              "provenance_class": "registered_development_decision",
              "status": "unlocked"
            }
          ]
        },
        "properties": {}
      }
    },
    {
      "id": "EXPOSE_SELECTION",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:target_expose_selection",
        "value": {
          "hardware": "ESP8266",
          "required": [
            {
              "entity_ref": "#LOGIC:AIGMOS19:HC.EXPOSE",
              "property_ref": "FUNCTION_OSC_OUT"
            }
          ],
          "selection_mode": "only_listed_expose_capabilities"
        },
        "properties": {
          "scope": "target desired selection, not runtime config or derived dependency closure",
          "authority": "user_confirmed_deployment_scope"
        }
      }
    }
  ],
  "metadata": {
    "source_document": "developer/contracts/AIGMos_1.9_ESP8266_OSC_Out_Delta_v0.1.0.json",
    "source_requirement_ids": [
      "ESP8266-001"
    ],
    "review_status": "UNLOCKED"
  }
}
