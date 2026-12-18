{
  "format": {
    "contract_format": "CANONICAL_CONTRACT",
    "format_version": "2.1"
  },
  "identity": {
    "id": "AIGMOS19_CW_MODEL",
    "name": "AIGMos 1.9 canonical CW model",
    "type": "system_architecture",
    "version": "0.6.8"
  },
  "specification_ref": "git-blob:Th3Hypn0tist/CW/spec_sets/CW_CORE_v1.6.0.json@3b712798e8a21a15c4981119188f340a335334b7",
  "status": "unlocked",
  "purpose": "Sharded source-traced CW contract, functional-role skeleton and explicit abstraction topology model.",
  "scope": {
    "owns": [
      "AIGMos 1.9 #CTRCT contract identity, scope and source-traced normative requirement inventory",
      "Source-derived CW #LOGIC skeletons for Hardcore mechanisms, Error, Logging and BOOT",
      "Canonical shard closure for the first active AIGMos 1.9 CW package",
      "Explicit architecture and contract-navigation abstraction topologies over canonical identities"
    ],
    "does_not_own": [
      "Unapproved behavioral decisions",
      "Unmodeled implementation identities or code",
      "Immutable/validator-approved contract status",
      "Runtime source implementation of functions",
      "Whole-instance shutdown from any ERROR",
      "Separate Bot-training Audit"
    ]
  },
  "entities": [],
  "shards": [
    {
      "entity_ref": "#CTRCT:AIGMOS19:FOUNDATION:STANDARD_BOUNDARY",
      "artifact_ref": "CTRCT/FOUNDATION/STANDARD_BOUNDARY.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:FOUNDATION:MIGRATION_PARITY",
      "artifact_ref": "CTRCT/FOUNDATION/MIGRATION_PARITY.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:PLATFORM:TARGET_MP_CP",
      "artifact_ref": "CTRCT/PLATFORM/TARGET_MP_CP.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:HARDCORE:HARDCORE_SET",
      "artifact_ref": "CTRCT/HARDCORE/HARDCORE_SET.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:HARDCORE:INPUT_STATE_GATE",
      "artifact_ref": "CTRCT/HARDCORE/INPUT_STATE_GATE.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:HARDCORE:STATE_ACCESS",
      "artifact_ref": "CTRCT/HARDCORE/STATE_ACCESS.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:HARDCORE:TER_EXECUTION",
      "artifact_ref": "CTRCT/HARDCORE/TER_EXECUTION.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:HARDCORE:CS_EXECUTION",
      "artifact_ref": "CTRCT/HARDCORE/CS_EXECUTION.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:SECURITY:AC_CS_CHOKEPOINT",
      "artifact_ref": "CTRCT/SECURITY/AC_CS_CHOKEPOINT.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:HARDCORE:EXPOSE_BOUNDARY",
      "artifact_ref": "CTRCT/HARDCORE/EXPOSE_BOUNDARY.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:CONFIG:ROOT_CONFIG",
      "artifact_ref": "CTRCT/CONFIG/ROOT_CONFIG.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:MODULES:MODULE_DEPENDENCY_CLASSES",
      "artifact_ref": "CTRCT/MODULES/MODULE_DEPENDENCY_CLASSES.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:MODULES:OPTIONAL_STRUCTURE",
      "artifact_ref": "CTRCT/MODULES/OPTIONAL_STRUCTURE.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:MODULES:MODULE_PRIMITIVES",
      "artifact_ref": "CTRCT/MODULES/MODULE_PRIMITIVES.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:EXP:EXP_CLASSIFICATION",
      "artifact_ref": "CTRCT/EXP/EXP_CLASSIFICATION.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:EXP:EXP_DEFINITION_SOURCE",
      "artifact_ref": "CTRCT/EXP/EXP_DEFINITION_SOURCE.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:EXP:EXP_EVALUATION",
      "artifact_ref": "CTRCT/EXP/EXP_EVALUATION.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:EXP:EXP_EFFECT_BOUNDARY",
      "artifact_ref": "CTRCT/EXP/EXP_EFFECT_BOUNDARY.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:REST:REST_GET",
      "artifact_ref": "CTRCT/REST/REST_GET.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:REST:REST_MODES",
      "artifact_ref": "CTRCT/REST/REST_MODES.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:REST:REST_SECURITY_AND_SELECTION",
      "artifact_ref": "CTRCT/REST/REST_SECURITY_AND_SELECTION.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:BUILD:BUILDER_ROLE",
      "artifact_ref": "CTRCT/BUILD/BUILDER_ROLE.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:BUILD:BUILD_TARGET_PROVISIONING",
      "artifact_ref": "CTRCT/BUILD/BUILD_TARGET_PROVISIONING.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:TER:TER_PERSISTENCE_CLOSURE",
      "artifact_ref": "CTRCT/TER/TER_PERSISTENCE_CLOSURE.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:BUILD:SOURCE_DEPENDENCY_AUTHORITY",
      "artifact_ref": "CTRCT/BUILD/SOURCE_DEPENDENCY_AUTHORITY.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:STORAGE:MEM_FILE_DEFINITIONS",
      "artifact_ref": "CTRCT/STORAGE/MEM_FILE_DEFINITIONS.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:STORAGE:MOUNT_BINDINGS",
      "artifact_ref": "CTRCT/STORAGE/MOUNT_BINDINGS.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:TER:RELOAD_ATOMICITY",
      "artifact_ref": "CTRCT/TER/RELOAD_ATOMICITY.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:TER:EVENT_QUEUE",
      "artifact_ref": "CTRCT/TER/EVENT_QUEUE.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:TER:RUNNER_QUEUE",
      "artifact_ref": "CTRCT/TER/RUNNER_QUEUE.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:TER:RUNNER_CONTROL",
      "artifact_ref": "CTRCT/TER/RUNNER_CONTROL.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:BOOT:BOOT_CS_SCRIPT",
      "artifact_ref": "CTRCT/BOOT/BOOT_CS_SCRIPT.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:TER:RUNNER_TARGET_MODES",
      "artifact_ref": "CTRCT/TER/RUNNER_TARGET_MODES.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:PLATFORM:COOPERATIVE_SCHEDULER",
      "artifact_ref": "CTRCT/PLATFORM/COOPERATIVE_SCHEDULER.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:BUILD:TARGET_PRUNING",
      "artifact_ref": "CTRCT/BUILD/TARGET_PRUNING.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:SECURITY:AC_ACTIVATION_BOUNDARY",
      "artifact_ref": "CTRCT/SECURITY/AC_ACTIVATION_BOUNDARY.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:SYSTEM:SYSTEM_OWNERSHIP",
      "artifact_ref": "CTRCT/SYSTEM/SYSTEM_OWNERSHIP.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:BUILD:CODEMARKUP_SOURCE_CONTRACT",
      "artifact_ref": "CTRCT/BUILD/CODEMARKUP_SOURCE_CONTRACT.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:MODULES:ONE_EIGHT_PARITY",
      "artifact_ref": "CTRCT/MODULES/ONE_EIGHT_PARITY.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:SYSTEM:DATA_OWNER_ISOLATION",
      "artifact_ref": "CTRCT/SYSTEM/DATA_OWNER_ISOLATION.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:STATE:KV_SYMBOL_ROOT",
      "artifact_ref": "CTRCT/STATE/KV_SYMBOL_ROOT.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:PLATFORM:MINIMAL_MP_NO_STRUCTURE",
      "artifact_ref": "CTRCT/PLATFORM/MINIMAL_MP_NO_STRUCTURE.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:CONFIG:PROTECTED_CONFIG_ACCESS",
      "artifact_ref": "CTRCT/CONFIG/PROTECTED_CONFIG_ACCESS.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:Q:OPTIONAL_Q_BOOT",
      "artifact_ref": "CTRCT/Q/OPTIONAL_Q_BOOT.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:SECURITY:AC_CONFIG_EXCEPTION",
      "artifact_ref": "CTRCT/SECURITY/AC_CONFIG_EXCEPTION.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:BUILD:PRUNE_OPTIONAL_Q_AND_AC",
      "artifact_ref": "CTRCT/BUILD/PRUNE_OPTIONAL_Q_AND_AC.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:ERROR:HARD_FAIL",
      "artifact_ref": "CTRCT/ERROR/HARD_FAIL.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:ERROR:SHARED_ERROR_LIBRARY",
      "artifact_ref": "CTRCT/ERROR/SHARED_ERROR_LIBRARY.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:ERROR:ERROR_BUFFER_OWNERSHIP",
      "artifact_ref": "CTRCT/ERROR/ERROR_BUFFER_OWNERSHIP.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:ERROR:ERROR_CS_CONTEXT",
      "artifact_ref": "CTRCT/ERROR/ERROR_CS_CONTEXT.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:ERROR:ERROR_AC_ACTOR",
      "artifact_ref": "CTRCT/ERROR/ERROR_AC_ACTOR.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:LOGGING:LOG_BUFFER_OWNERSHIP",
      "artifact_ref": "CTRCT/LOGGING/LOG_BUFFER_OWNERSHIP.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:LOGGING:LOGGING_MODE",
      "artifact_ref": "CTRCT/LOGGING/LOGGING_MODE.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:LOGGING:FAILED_CS_LOG",
      "artifact_ref": "CTRCT/LOGGING/FAILED_CS_LOG.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:LOGGING:MODE_DEPENDENCIES",
      "artifact_ref": "CTRCT/LOGGING/MODE_DEPENDENCIES.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:LOGGING:BUFFER_CAPACITY",
      "artifact_ref": "CTRCT/LOGGING/BUFFER_CAPACITY.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:LOGGING:AUDIT_EXCLUSION",
      "artifact_ref": "CTRCT/LOGGING/AUDIT_EXCLUSION.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:CS:INTERNAL_RESULT",
      "artifact_ref": "CTRCT/CS/INTERNAL_RESULT.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:CS:UNWRAPPED_CSO",
      "artifact_ref": "CTRCT/CS/UNWRAPPED_CSO.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:CS:CS_HARD_FAIL",
      "artifact_ref": "CTRCT/CS/CS_HARD_FAIL.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:CS:CSO_TRANSPORT",
      "artifact_ref": "CTRCT/CS/CSO_TRANSPORT.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:BOOT:EARLY_BOOT_ERROR",
      "artifact_ref": "CTRCT/BOOT/EARLY_BOOT_ERROR.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:BOOT:BOOT_HARD_FAIL",
      "artifact_ref": "CTRCT/BOOT/BOOT_HARD_FAIL.cw"
    },
    {
      "entity_ref": "#LOGIC:AIGMOS19:ERROR",
      "artifact_ref": "LOGIC/ERROR.cw"
    },
    {
      "entity_ref": "#LOGIC:AIGMOS19:LOGGING",
      "artifact_ref": "LOGIC/LOGGING.cw"
    },
    {
      "entity_ref": "#LOGIC:AIGMOS19:HC.CS",
      "artifact_ref": "LOGIC/HC_CS.cw"
    },
    {
      "entity_ref": "#LOGIC:AIGMOS19:BOOT",
      "artifact_ref": "LOGIC/BOOT.cw"
    },
    {
      "entity_ref": "#ABS:AIGMOS19",
      "artifact_ref": "ABS/AIGMos.cw"
    },
    {
      "entity_ref": "#ABS:AIGMOS19:HARDCORE",
      "artifact_ref": "ABS/Hardcore.cw"
    },
    {
      "entity_ref": "#ABS:AIGMOS19:HARDCORE:TER",
      "artifact_ref": "ABS/Hardcore/TER.cw"
    },
    {
      "entity_ref": "#ABS:AIGMOS19:CORE_MODULES",
      "artifact_ref": "ABS/CoreModules.cw"
    },
    {
      "entity_ref": "#ABS:AIGMOS19:SYSTEM_LIBRARIES",
      "artifact_ref": "ABS/SystemLibraries.cw"
    },
    {
      "entity_ref": "#ABS:AIGMOS19:SYSTEM_LIBRARIES:EXP",
      "artifact_ref": "ABS/SystemLibraries/EXP.cw"
    },
    {
      "entity_ref": "#ABS:AIGMOS19:SYSTEM_MODULES",
      "artifact_ref": "ABS/SystemModules.cw"
    },
    {
      "entity_ref": "#ABS:AIGMOS19:USER_MODULES",
      "artifact_ref": "ABS/UserModules.cw"
    },
    {
      "entity_ref": "#ABS:AIGMOS19:BUILD_TOOL",
      "artifact_ref": "ABS/BuildTool.cw"
    },
    {
      "entity_ref": "#ABS:AIGMOS19:CONTRACT_NAVIGATION",
      "artifact_ref": "ABS/ContractNavigation.cw"
    },
    {
      "entity_ref": "#LOGIC:AIGMOS19:HC.INPUT",
      "artifact_ref": "LOGIC/HC_INPUT.cw"
    },
    {
      "entity_ref": "#LOGIC:AIGMOS19:HC.STATE",
      "artifact_ref": "LOGIC/HC_STATE.cw"
    },
    {
      "entity_ref": "#LOGIC:AIGMOS19:HC.TER.TRIGGER",
      "artifact_ref": "LOGIC/HC_TER_TRIGGER.cw"
    },
    {
      "entity_ref": "#LOGIC:AIGMOS19:HC.TER.EVENT",
      "artifact_ref": "LOGIC/HC_TER_EVENT.cw"
    },
    {
      "entity_ref": "#LOGIC:AIGMOS19:HC.TER.RUNNER",
      "artifact_ref": "LOGIC/HC_TER_RUNNER.cw"
    },
    {
      "entity_ref": "#LOGIC:AIGMOS19:HC.EXPOSE",
      "artifact_ref": "LOGIC/HC_EXPOSE.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:HARDCORE:TER_CS_BOUNDARY",
      "artifact_ref": "CTRCT/HARDCORE/TER_CS_BOUNDARY.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:HARDCORE:TRIGGER_PREDICATES",
      "artifact_ref": "CTRCT/HARDCORE/TRIGGER_PREDICATES.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:HARDCORE:EXPOSE_OSC_OWNERSHIP",
      "artifact_ref": "CTRCT/HARDCORE/EXPOSE_OSC_OWNERSHIP.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:HARDCORE:EXPOSE_TRANSPORT_PRUNING",
      "artifact_ref": "CTRCT/HARDCORE/EXPOSE_TRANSPORT_PRUNING.cw"
    },
    {
      "entity_ref": "#LOGIC:AIGMOS19:MP.SCHEDULER",
      "artifact_ref": "LOGIC/MP_SCHEDULER.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:STORAGE:TER_DEFINITION_DOCUMENTS",
      "artifact_ref": "CTRCT/STORAGE/TER_DEFINITION_DOCUMENTS.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:STORAGE:ATOMIC_FILE_SAVE",
      "artifact_ref": "CTRCT/STORAGE/ATOMIC_FILE_SAVE.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:TER:PERSISTED_REFERENCE_CLOSURE",
      "artifact_ref": "CTRCT/TER/PERSISTED_REFERENCE_CLOSURE.cw"
    },
    {
      "entity_ref": "#LOGIC:AIGMOS19:HC.STATE.MEM",
      "artifact_ref": "LOGIC/HC_STATE_MEM.cw"
    },
    {
      "entity_ref": "#LOGIC:AIGMOS19:HC.STATE.FILE",
      "artifact_ref": "LOGIC/HC_STATE_FILE.cw"
    },
    {
      "entity_ref": "#LOGIC:AIGMOS19:HC.TER.RELOAD",
      "artifact_ref": "LOGIC/HC_TER_RELOAD.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:PLATFORM:ESP8266_OSC_OUT_ONLY",
      "artifact_ref": "CTRCT/PLATFORM/ESP8266_OSC_OUT_ONLY.cw"
    },
    {
      "entity_ref": "#LOGIC:AIGMOS19:OSC.OUT",
      "artifact_ref": "LOGIC/OSC_OUT.cw"
    },
    {
      "entity_ref": "#LOGIC:AIGMOS19:NODEMANAGER",
      "artifact_ref": "LOGIC/NODEMANAGER.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:NODEMANAGER:SERIAL_CS",
      "artifact_ref": "CTRCT/NODEMANAGER/SERIAL_CS.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:MODULES:EXTERNAL_COMMUNICATION",
      "artifact_ref": "CTRCT/MODULES/EXTERNAL_COMMUNICATION.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:MODULES:BACKEND",
      "artifact_ref": "CTRCT/MODULES/BACKEND.cw"
    },
    {
      "entity_ref": "#CTRCT:AIGMOS19:MODULES:COMMON_MANIFEST",
      "artifact_ref": "CTRCT/MODULES/COMMON_MANIFEST.cw"
    }
  ],
  "constraints": {
    "invariants": [
      {
        "id": "CW-001",
        "rule": "This sharded .cw root lists exactly one shard for each included canonical Entity; historical developer/canonical JSON drafts are NOT composed into this Model."
      },
      {
        "id": "CW-002",
        "rule": "Every Contract owns a distinct semantic responsibility and its source decision IDs; unmodeled #LOGIC identities are NOT invented."
      },
      {
        "id": "CW-003",
        "rule": "Sources marked superseded, reconciliation-pending, or historical are classified outside active Contracts; a new decision is needed before promoting unresolved semantics."
      },
      {
        "id": "CW-004",
        "rule": "Contract.members defines normative CW Entity scope, not proof of code or runtime compliance."
      },
      {
        "id": "CW-005",
        "rule": "Real Error means hard fail. Emit and abort are Event semantics, not new Function.logic primitives; the originating execution's abort and propagation semantics must be explicitly modeled and verified."
      },
      {
        "id": "CW-006",
        "rule": "One truth. Many topologies. Hierarchy Links select their topology explicitly; topology navigation does not imply dependency, authority, execution, normative contract membership or implementation identity."
      }
    ]
  },
  "references": [],
  "gaps": [
    {
      "gap_id": "G-001",
      "type": "unresolved_semantics",
      "status": "open",
      "entity_ref": "#CTRCT:AIGMOS19:BUILD:CODEMARKUP_SOURCE_CONTRACT",
      "description": "Pinned CodeMarkup target/header migration from earlier MP/CP headers to MP/CP/BOTH must remain versioned and validated before execution."
    },
    {
      "gap_id": "G-002",
      "type": "unresolved_semantics",
      "status": "open",
      "entity_ref": "#CTRCT:AIGMOS19:CONFIG:PROTECTED_CONFIG_ACCESS",
      "description": "Protected config paths, actual config schema, #SYSTEM projection and pre-config Error buffer still require reconciliation."
    },
    {
      "gap_id": "G-003",
      "type": "unresolved_semantics",
      "status": "open",
      "entity_ref": "#CTRCT:AIGMOS19:ERROR:HARD_FAIL",
      "description": "CS and BOOT abort Events, handlers, actual failure cause links and CS internal-status predicate modeled. Conditional event evaluation, actual termination, and failure propagation per operation remain unresolved."
    },
    {
      "gap_id": "G-004",
      "type": "unresolved_semantics",
      "status": "open",
      "entity_ref": "#CTRCT:AIGMOS19:CS:UNWRAPPED_CSO",
      "description": "CSo transport status must distinguish the success payload literal ERROR from actual hard fail, without wrapping success."
    },
    {
      "gap_id": "G-005",
      "type": "unresolved_semantics",
      "status": "open",
      "entity_ref": "#CTRCT:AIGMOS19:TER:RUNNER_CONTROL",
      "description": "Source-backed Runner once/cycle/loop stop/start/flush parity and propagation semantics remain open."
    },
    {
      "gap_id": "G-006",
      "type": "unresolved_semantics",
      "status": "open",
      "entity_ref": "#CTRCT:AIGMOS19:MODULES:ONE_EIGHT_PARITY",
      "description": "The union of valid 1.9 feature-selected builds must retain 1.8 parity; source audit and executable tests are not completed."
    },
    {
      "gap_id": "G-007",
      "type": "unresolved_semantics",
      "status": "open",
      "entity_ref": "#CTRCT:AIGMOS19:BOOT:EARLY_BOOT_ERROR",
      "description": "Early BOOT Error storage/loading before config/CS initialization unresolved."
    },
    {
      "gap_id": "G-008",
      "type": "unresolved_semantics",
      "status": "open",
      "entity_ref": "#CTRCT:AIGMOS19:ERROR:SHARED_ERROR_LIBRARY",
      "description": "Exact Error record schema, Error library APIs, actor/secret handling and failure propagation paths not yet approved."
    },
    {
      "gap_id": "G-009",
      "type": "unresolved_semantics",
      "status": "open",
      "entity_ref": "#CTRCT:AIGMOS19:LOGGING:BUFFER_CAPACITY",
      "description": "Exact config.json keys and buffer defaults, resource policy for N=0, persistence and access remain open."
    },
    {
      "gap_id": "G-010",
      "type": "unresolved_semantics",
      "status": "open",
      "entity_ref": "#CTRCT:AIGMOS19:MODULES:MODULE_DEPENDENCY_CLASSES",
      "description": "The existing four-class dependency matrix is interpreted fail-closed in CMM-006 (same-level edges not granted); any new privilege relaxation requires an explicit decision. Actual selected provider classifications and runtime registry/admission verification remain open."
    },
    {
      "gap_id": "G-011",
      "type": "unresolved_semantics",
      "status": "open",
      "entity_ref": "#CTRCT:AIGMOS19:TER:RELOAD_ATOMICITY",
      "description": "Atomic reload selection is modeled, but candidate validation schemas, synchronization/publication and trigger priming/quiescence ordering, acquired selection lifetime, and exact failure propagation require formalization and verification. Event expected_value properties are candidate AIGMos metadata, not an asserted executable rule."
    },
    {
      "gap_id": "G-012",
      "type": "unresolved_semantics",
      "status": "open",
      "entity_ref": "#LOGIC:AIGMOS19:OSC.OUT",
      "description": "OSC out is outside EXPOSE. Exact architectural owner/module or library classification, configuration location, runtime command signature, encoder and network adapter dependency closure remain open. "
    },
    {
      "gap_id": "G-013",
      "type": "unresolved_semantics",
      "status": "open",
      "entity_ref": "#CTRCT:AIGMOS19:PLATFORM:ESP8266_OSC_OUT_ONLY",
      "description": "Serial EXPOSE selected for ESP8266 configuration via NodeManager serial-cs. Exact control command surface, serial protocol/response framing, retention, implementation/source dependencies and device verification remain open."
    },
    {
      "gap_id": "G-014",
      "type": "unresolved_semantics",
      "status": "open",
      "entity_ref": "#CTRCT:AIGMOS19:MODULES:EXTERNAL_COMMUNICATION",
      "description": "The common manifest structural field binding is defined in COMMON_MANIFEST. Concrete protocol-specific endpoint/config resolution, conformance evidence, validator and Build Tool integration remain to be implemented/verified. No declaration proves runtime isolation or AccessCore coverage."
    },
    {
      "gap_id": "G-015",
      "type": "unresolved_semantics",
      "status": "open",
      "entity_ref": "#CTRCT:AIGMOS19:MODULES:BACKEND",
      "description": "CMM defines the common candidate manifest/operation-binding, lifecycle and fail-closed class semantics. Open: actual runtime adapter/registry, selected concrete provider/instance contracts, legacy effect parity and model-to-implementation correspondence/acceptance tests. No alternate command path or automatic dependency exception."
    },
    {
      "gap_id": "G-016",
      "type": "unresolved_semantics",
      "status": "open",
      "entity_ref": "#CTRCT:AIGMOS19:HARDCORE:STATE_ACCESS",
      "description": "The private STATE/MEM/FILE and minimal $I INPUT implementation is tested on CPython. Actual BOOT binding, CS authorization/dispatch, TER integration, shared Error integration, #I selection, concrete target filesystem and MP execution are not yet verified; source correspondence retained as scoped evidence."
    }
  ],
  "prose": {
    "summary": "73 #CTRCT, 16 #LOGIC, 10 #ABS; 118 active traced candidate requirements and 11 explicit exclusions. NodeManager serial-cs client and node-side Serial EXPOSE modeled separately; OSC out remains outside EXPOSE. Common module manifest external communication declaration added.",
    "notes": "UNLOCKED. No official validation or implementation correspondence. Reload is a source-derived cross-component responsibility, not a new Hardcore mechanism. A single logical replacement does not prove atomic execution. Event condition expected_value is explicit candidate project metadata, not a proven executable CW rule. Existing per-owner definitions remain semantic authority. OSC direction correction supersedes the earlier mixed ownership and selection. OSC out has a role identity in contract navigation only pending exact architectural placement; not a new mandatory mechanism. NodeManager is a host-side role in contract navigation pending actual implementation location. No serial protocol or extra access authority is inferred."
  },
  "metadata": {
    "created_date": "2026-11-27",
    "source_documents": [
      "developer/canonical/AIGMos_1.9_Errors_Logging_CTRCT_First_v0.1.0.json",
      "developer/contracts/AIGMos_1.9_Decision_Baseline_v0.3.0.json",
      "developer/contracts/AIGMos_1.9_Config_Ownership_Parity_Delta_v0.1.0.json",
      "developer/contracts/AIGMos_1.9_Build_CodeMarkup_Integration_v0.1.0.json",
      "developer/contracts/AIGMos_1.9_ESP8266_OSC_Out_Delta_v0.1.0.json",
      "developer/contracts/AIGMos_1.9_OSC_Direction_Boundary_Delta_v0.1.0.json",
      "developer/contracts/AIGMos_1.9_ESP8266_Configuration_Expose_Delta_v0.1.0.json",
      "developer/contracts/AIGMos_1.9_NodeManager_Serial_CS_Delta_v0.1.0.json",
      "developer/contracts/AIGMos_1.9_Module_Manifest_External_Communication_v0.1.0.json",
      "developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json",
      "developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json"
    ],
    "source_requirements": 139,
    "excluded_source_decisions": [
      {
        "id": "A19-046",
        "status": "historical_reference",
        "reason": "AIGMos 2.0 REST reference semantics; v1.9 divergence is modeled elsewhere."
      },
      {
        "id": "A19-048",
        "status": "superseded",
        "reason": "Earlier source-header wording; revised header/markup are versioned separately."
      },
      {
        "id": "A19-069",
        "status": "versioned_prior_header",
        "reason": "Prior MP/CP header model, later target migration to MP/CP/BOTH is UNLOCKED and must not rewrite previous interpretation."
      },
      {
        "id": "A19-076",
        "status": "recommended_not_confirmed",
        "reason": "Activation rollback on atomic-write failure not explicitly adopted."
      },
      {
        "id": "A19-077",
        "status": "reconciliation_pending",
        "reason": "Historical config projection to #SYSTEM conflicts with more recent protected config policy; need precise visibility model."
      },
      {
        "id": "A19-079",
        "status": "legacy_observation",
        "reason": "Observation about 1.8 implementation, not a 1.9 normative requirement."
      },
      {
        "id": "CLEAN-009",
        "status": "future_out_of_scope",
        "reason": "Encrypted direct instance link is a future concern outside current 1.9 implementation."
      },
      {
        "id": "A19-014",
        "status": "superseded",
        "reason": "Superseded by OSC-DIR-001: only OSC in belongs to EXPOSE; output does not."
      },
      {
        "id": "ESP8266-001",
        "status": "superseded",
        "reason": "Superseded by ESP8266-002: OSC out-only deployment is not an EXPOSE selection."
      },
      {
        "id": "ESP8266-002",
        "status": "superseded",
        "reason": "Superseded by ESP8266-003: at least one EXPOSE configuration interface is required; exact selection remains open."
      },
      {
        "id": "ESP8266-003",
        "status": "superseded",
        "reason": "ESP8266-004 selects Serial EXPOSE for configuration."
      },
      {
        "id": "A19-022",
        "status": "superseded",
        "reason": "BEM-001 replaces Output with Backend in the five primitive set; historical source retained."
      }
    ],
    "prior_draft": "developer/canonical/AIGMos_1.9_Errors_Logging_CTRCT_First_v0.1.0.json",
    "source_classification_status": "COMPLETE",
    "selected_specification_set": "CW_CORE_v1.6.0 (UNLOCKED opt-in)",
    "updated_date": "2026-12-18",
    "implementation_evidence": [
      {
        "report_ref": "developer/audits/AIGMos_1.9_Hardcore_State_Implementation_2026-12-18_v0.1.0.json",
        "scope": "first CPython-tested MEM/STATE/FILE/minimal INPUT implementation; not full Hardcore"
      }
    ]
  }
}
