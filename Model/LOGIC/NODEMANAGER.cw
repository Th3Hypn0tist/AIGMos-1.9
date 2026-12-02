{
  "id": "#LOGIC:AIGMOS19:NODEMANAGER",
  "name": "NodeManager",
  "entity_type_ref": "code",
  "status": "unlocked",
  "required_links": [],
  "properties": [
    {
      "id": "DATA_SERIAL_CS_REQUEST",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:serial_cs_request",
        "value": null,
        "properties": {
          "semantic_role": "Client-side CS command request; exact serial framing open"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "NODEMANAGER-001"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "DATA_SERIAL_CS_RESPONSE",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:serial_cs_response",
        "value": null,
        "properties": {
          "semantic_role": "Node CS feedback; preserve status separately from ambiguous payload where required"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "NODEMANAGER-001",
          "CSO-06"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "FUNCTION_SERIAL_CS",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:serial-cs",
        "input_refs": [
          "DATA_SERIAL_CS_REQUEST"
        ],
        "output_refs": [
          "DATA_SERIAL_CS_RESPONSE"
        ],
        "properties": {
          "semantic_role": "Connect to node Serial EXPOSE and exchange CS commands and feedback; no local reimplementation of node CS",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "NODEMANAGER-001"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "LINK_SERIAL_CS_TO_NODE",
      "property_type_ref": "link",
      "ruleset_ref": "RULESET_LINK",
      "status": "unlocked",
      "value": {
        "link_type_ref": "serial_cs_client_interface",
        "parent_ref": {
          "entity_ref": "#LOGIC:AIGMOS19:NODEMANAGER",
          "property_ref": "FUNCTION_SERIAL_CS"
        },
        "child_ref": {
          "entity_ref": "#LOGIC:AIGMOS19:HC.EXPOSE",
          "property_ref": "FUNCTION_SERIAL_EXPOSE"
        },
        "properties": {
          "semantic_scope": "client/server interface relation; not an import dependency or a direct cross-owner function_call"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "NODEMANAGER-001",
          "ESP8266-004"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    }
  ],
  "metadata": {
    "source_requirement_ids": [
      "NODEMANAGER-001"
    ],
    "authority": "source_derived_functional_role_not_exact_API",
    "architectural_owner_status": "OPEN",
    "role": "host_side_management_client"
  }
}
