{
  "id": "#LOGIC:AIGMOS19:HC.EXPOSE",
  "name": "EXPOSE",
  "entity_type_ref": "code",
  "status": "unlocked",
  "properties": [
    {
      "id": "DATA_EXPOSE_BINDINGS",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:expose_bindings",
        "value": null,
        "properties": {
          "semantic_role": "Configured interface bindings; exact schema open"
        }
      }
    },
    {
      "id": "FUNCTION_CONFIGURE_BINDINGS",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:configure_expose_bindings",
        "input_refs": [
          "DATA_EXPOSE_BINDINGS"
        ],
        "output_refs": [],
        "properties": {
          "owner": "EXPOSE",
          "optional_transports": [
            "Serial",
            "Telnet",
            "HTTP/REST",
            "OSC"
          ],
          "headless_allowed": true,
          "normalized_logic_body": "UNRESOLVED",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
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
          "ESP8266-001",
          "A19-014"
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
          "semantic_role": "Send outbound OSC through selected EXPOSE binding",
          "direction": "out",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "ESP8266-001",
          "A19-014"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    }
  ],
  "required_links": [],
  "metadata": {
    "source_requirement_ids": [
      "A19-013",
      "A19-014",
      "A19-015"
    ],
    "authority": "source_derived_semantic_role_no_runtime_correspondence"
  }
}
