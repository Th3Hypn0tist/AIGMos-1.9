{
  "id": "#LOGIC:AIGMOS19:OSC.OUT",
  "name": "OSC out",
  "entity_type_ref": "code",
  "status": "unlocked",
  "properties": [
    {
      "id": "DATA_OSC_OUT_REQUEST",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:osc_out_request",
        "value": null,
        "properties": {
          "semantic_role": "Outbound OSC message request; destination, address, argument encoding and exact schema open"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "OSC-DIR-001",
          "ESP8266-002"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "FUNCTION_OSC_OUT",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:osc_out",
        "input_refs": [
          "DATA_OSC_OUT_REQUEST"
        ],
        "output_refs": [],
        "properties": {
          "semantic_role": "Send outbound OSC; not an EXPOSE binding. Architectural owner and exact runtime API open.",
          "direction": "out",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "OSC-DIR-001",
          "ESP8266-002"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    }
  ],
  "required_links": [],
  "metadata": {
    "source_requirement_ids": [
      "OSC-DIR-001",
      "ESP8266-002"
    ],
    "authority": "source_derived_functional_role_not_exact_API",
    "architectural_owner_status": "OPEN",
    "classification": "outbound_capability_not_EXPOSE"
  }
}
