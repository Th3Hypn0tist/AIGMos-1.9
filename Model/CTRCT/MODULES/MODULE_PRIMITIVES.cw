{
  "id": "#CTRCT:AIGMOS19:MODULES:MODULE_PRIMITIVES",
  "name": "MODULES / MODULE PRIMITIVES",
  "entity_type_ref": "contract",
  "status": "unlocked",
  "members": [],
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
              "id": "BEM-001",
              "requirement": "The five functional module primitives of AIGMos 1.9 are command, input, adapter, backend and panel. A module has exactly one functional primitive type. Output is retired as a separate type; View is declarative composition and EXPOSE remains Hardcore.",
              "source_file": "developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json",
              "source_record_ref": "BEM-001",
              "provenance_class": "registered_development_decision",
              "status": "unlocked"
            },
            {
              "id": "BEM-002",
              "requirement": "Existing Output effects are migrated by responsibility to declared Command operations (and Backend engines where genuinely shared domain functionality is needed), not by renaming every Output to Backend. Preserve applicable effect, target, validation, safety and authorization constraints; no silent feature loss.",
              "source_file": "developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json",
              "source_record_ref": "BEM-002",
              "provenance_class": "derived_candidate_requirement",
              "status": "unlocked"
            },
            {
              "id": "A19-023",
              "requirement": "View is declarative composition of Panels, not a sixth primitive. Panel replaces the former small UI View primitive; legacy .tmpl is conceptually a View composition.",
              "source_file": "developer/contracts/AIGMos_1.9_Decision_Baseline_v0.3.0.json",
              "source_record_ref": "A19-023",
              "provenance_class": "registered_development_decision",
              "status": "unlocked"
            }
          ]
        },
        "properties": {}
      },
      "metadata": {
        "source_trace": "developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json",
        "authority": "development_evidence_not_cw_locked"
      }
    },
    {
      "id": "PRIMITIVE_TYPE_SET",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "A19_MODULE_PRIMITIVE_VOCABULARY",
        "value": {
          "current": [
            "command",
            "input",
            "adapter",
            "backend",
            "panel"
          ],
          "cardinality_per_module": 1,
          "retired": [
            "output"
          ],
          "non_primitive": [
            "view",
            "layout",
            "expose"
          ],
          "migration": [
            {
              "former": "output",
              "target": "command",
              "condition": "declared effect invocation",
              "shared_functionality": "backend only when independent functional engine is warranted"
            },
            {
              "former": "view",
              "target": "panel",
              "condition": "UI component; actual declarative View composition is not a module type"
            }
          ]
        },
        "properties": {}
      },
      "metadata": {
        "source_trace": "developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json#/primitive_vocabulary",
        "authority": "development_evidence_not_cw_locked"
      }
    },
    {
      "id": "CONTRACT_ROLE",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "A19_CONTRACT_ROLE",
        "value": {
          "category": "MODULES",
          "logical_role": "MODULE_PRIMITIVES",
          "implementation_member_status": "unmapped_no_identity_invented"
        },
        "properties": {}
      }
    }
  ],
  "metadata": {
    "source_document": "developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json",
    "source_requirement_ids": [
      "BEM-001",
      "BEM-002",
      "A19-023"
    ],
    "review_status": "UNLOCKED",
    "superseded_source_requirement_ids": [
      "A19-022"
    ]
  }
}
