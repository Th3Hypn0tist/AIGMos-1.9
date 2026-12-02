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
            "OSC IN"
          ],
          "headless_allowed": true,
          "normalized_logic_body": "UNRESOLVED",
          "runtime_symbol": "UNRESOLVED",
          "semantic_role": "Configure selected externally exposed interface bindings; outbound OSC is not owned here."
        }
      },
      "metadata": {
        "authority": "source_derived_functional_role_not_exact_API"
      }
    }
  ],
  "required_links": [],
  "metadata": {
    "source_requirement_ids": [
      "A19-013",
      "OSC-DIR-001",
      "A19-015"
    ],
    "authority": "source_derived_semantic_role_no_runtime_correspondence"
  }
}
