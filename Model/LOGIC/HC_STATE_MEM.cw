{
  "id": "#LOGIC:AIGMOS19:HC.STATE.MEM",
  "name": "MEM adapter",
  "entity_type_ref": "code",
  "status": "unlocked",
  "required_links": [],
  "properties": [
    {
      "id": "DATA_MEM_ADDRESS",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:mem_address",
        "value": null,
        "properties": {
          "semantic_role": "Address supplied by private STATE adapter route; representation open"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-007",
          "A19-055"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "DATA_MEM_VALUE",
      "property_type_ref": "data",
      "ruleset_ref": "RULESET_DATA",
      "status": "unlocked",
      "value": {
        "data_type_ref": "a19:mem_value",
        "value": null,
        "properties": {
          "semantic_role": "Volatile working value"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-055"
        ],
        "authority": "source_derived_functional_role_not_exact_API"
      }
    },
    {
      "id": "FUNCTION_MEM_READ",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:mem_read",
        "input_refs": [
          "DATA_MEM_ADDRESS"
        ],
        "output_refs": [
          "DATA_MEM_VALUE"
        ],
        "properties": {
          "semantic_role": "Read working value",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-055"
        ],
        "authority": "source_derived_functional_role_not_exact_API",
        "implementation_evidence": {
          "source": "system/core/state/memory.py",
          "symbol": "MemAdapter.get",
          "test_file": "tests/test_hardcore_state.py",
          "test_cases": [
            "TestMemory.test_defensive_copy",
            "TestMemory.test_missing_and_null"
          ],
          "scope": "CPython evidence for volatile read",
          "verification": "CPYTHON_COMPONENT_TESTS_PASSED",
          "report_ref": "developer/audits/AIGMos_1.9_Hardcore_State_Implementation_2026-12-18_v0.1.0.json"
        }
      }
    },
    {
      "id": "FUNCTION_MEM_WRITE",
      "property_type_ref": "function",
      "ruleset_ref": "RULESET_FUNCTION",
      "status": "unlocked",
      "value": {
        "function_type_ref": "a19:mem_write",
        "input_refs": [
          "DATA_MEM_ADDRESS",
          "DATA_MEM_VALUE"
        ],
        "output_refs": [],
        "properties": {
          "semantic_role": "Update volatile working value without implicit FILE persistence",
          "runtime_symbol": "UNRESOLVED"
        }
      },
      "metadata": {
        "source_requirement_ids": [
          "A19-055"
        ],
        "authority": "source_derived_functional_role_not_exact_API",
        "implementation_evidence": {
          "source": "system/core/state/memory.py",
          "symbol": "MemAdapter.set",
          "test_file": "tests/test_hardcore_state.py",
          "test_cases": [
            "TestMemory.test_defensive_copy",
            "TestMemory.test_invalid_write_preserves_old",
            "TestMemory.test_cyclic_write"
          ],
          "scope": "CPython evidence for volatile write; no FILE link",
          "verification": "CPYTHON_COMPONENT_TESTS_PASSED",
          "report_ref": "developer/audits/AIGMos_1.9_Hardcore_State_Implementation_2026-12-18_v0.1.0.json"
        }
      }
    }
  ],
  "metadata": {
    "source_requirement_ids": [
      "A19-055"
    ],
    "authority": "source_derived_functional_role_not_exact_API",
    "implementation_evidence": {
      "report_ref": "developer/audits/AIGMos_1.9_Hardcore_State_Implementation_2026-12-18_v0.1.0.json",
      "status": "PARTIAL_COMPONENT_EVIDENCE",
      "scope": "runtime symbol and normalized full semantic/ABI closure remain unresolved until composed runtime is verified"
    }
  }
}
