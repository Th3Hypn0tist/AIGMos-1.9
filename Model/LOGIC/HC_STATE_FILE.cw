{
  "id": "#LOGIC:AIGMOS19:HC.STATE.FILE",
  "name": "FILE adapter",
  "entity_type_ref": "code",
  "status": "unlocked",
  "required_links": [],
  "properties": [
    {
      "id": "DATA_DOCUMENT_ADDRESS",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:file_document_address",
        "value": null,
        "properties": {
          "semantic_role": "Explicit FILE document destination; protected config access is not granted by address"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-055",
          "CLEAN-005"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "DATA_DOCUMENT",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:file_json_document",
        "value": null,
        "properties": {
          "semantic_role": "JSON document supplied by semantic owner"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-056",
          "A19-057"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "FUNCTION_LOAD_JSON",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:load_json",
        "input_refs": [
          "DATA_DOCUMENT_ADDRESS"
        ],
        "output_refs": [
          "DATA_DOCUMENT"
        ],
        "properties": {
          "semantic_role": "Load explicit definition document; missing definition file is normal/empty; invalid existing JSON during boot fails closed",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-057"
        ],
        "authority": "source_derived_functional_role_not_exact_API",
        "implementation_evidence": {
          "source": "system/core/state/file.py",
          "symbol": "FileAdapter.load_json",
          "test_file": "tests/test_hardcore_state.py",
          "test_cases": [
            "TestFile.test_explicit_file_roundtrip",
            "TestFile.test_existing_invalid_fails"
          ],
          "scope": "Explicit bound document load result (exists,value); BOOT owner not yet implemented",
          "verification": "CPYTHON_COMPONENT_TESTS_PASSED",
          "report_ref": "developer/audits/AIGMos_1.9_Hardcore_State_Implementation_2026-12-18_v0.1.0.json"
        }
      }
    },
    {
      "id": "FUNCTION_SAVE_JSON_ATOMIC",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:save_json_atomic",
        "input_refs": [
          "DATA_DOCUMENT_ADDRESS",
          "DATA_DOCUMENT"
        ],
        "output_refs": [],
        "properties": {
          "semantic_role": "Explicit atomic temporary write, validate, replace; keep old file on failure; do not roll back MEM",
          "ordered_phases": [
            "temporary_write",
            "validate",
            "replace"
          ],
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-057"
        ],
        "authority": "source_derived_functional_role_not_exact_API",
        "implementation_evidence": {
          "source": "system/core/state/file.py",
          "symbol": "FileAdapter.save_json_atomic",
          "test_file": "tests/test_hardcore_state.py",
          "test_cases": [
            "TestFile.test_failed_replace_preserves_file_and_mem",
            "TestFile.test_verify_candidate_before_replace",
            "TestFile.test_cleanup_error_preserves_operation_error"
          ],
          "scope": "CPython atomic replacement and failure semantics; no target filesystem/durability result",
          "verification": "CPYTHON_COMPONENT_TESTS_PASSED",
          "report_ref": "developer/audits/AIGMos_1.9_Hardcore_State_Implementation_2026-12-18_v0.1.0.json"
        }
      }
    }
  ],
  "metadata": {
    "source_requirement_ids": [
      "A19-055",
      "A19-057"
    ],
    "authority": "source_derived_functional_role_not_exact_API",
    "implementation_evidence": {
      "report_ref": "developer/audits/AIGMos_1.9_Hardcore_State_Implementation_2026-12-18_v0.1.0.json",
      "status": "PARTIAL_COMPONENT_EVIDENCE",
      "scope": "runtime symbol and normalized full semantic/ABI closure remain unresolved until composed runtime is verified"
    }
  }
}
