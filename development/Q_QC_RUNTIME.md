# AIGMos 1.9 — Q/QC development build

Status: UNLOCKED / implementation worklist, not a canonical contract or release.
Base: c8fcff4b5be6f589c4b08b28178b5622d95f7a32; Model 0.6.4.
Canonical authority remains Model/model.cw and its pinned CW_CORE 1.6.0
specification context. No new specification reference or LOCKED claim.

## Objective

Produce an executable CPython development composition of AIGMos 1.9 for
external CS clients exercising Q/QC, without waiting for all optional modules,
device targets or the graphical UI. This is a feature-selected 1.9 development
build, not a new independent AI runtime. Full 1.8 parity remains a separate
release criterion across the union of valid compositions.

## Execution order and acceptance

- [ ] P0 — Identify the exact 1.8 source revision and inventory reusable
  Q/QC, backend, state, registry and command handlers; reconcile with Model
  and registered development decisions. Do not equate public README with
  implementation evidence. Record source paths and revisions.
- [ ] P1 — Implement the necessary Hardcore closure: INPUT, STATE, TER,
  CS, EXPOSE. Keep Hardcore MP-compatible and zero external dependencies;
  use one CS authority. No public raw STATE API or direct INPUT read/CS access.
  Provide MEM as default and explicit FILE persistence per contract.
  No mandatory external listener, UI, IAM or AC dependency.
- [ ] P2 — BOOT and configuration: config.json root; protected component-owned
  config; Q configuration validated by Q. A Q-containing build fails BOOT
  if q.default is absent or invalid; a Q-free build requires no Q config,
  code, validators or exclusive dependencies. Resolve actual config schema
  and CodeMarkup header revision before claiming conformity.
- [ ] P3 — CS, unified Error and CSo: registry, parse, dispatch, tagged internal
  result and external unwrapped reply; OK without payload, original payload
  with payload, actual ERROR as hard failure of originating execution.
  Test literal ERROR/OK and false/null/zero/empty success separately from
  real failure. No whole-instance shutdown implied. Resolve external
  transport status framing separately.
- [ ] P4 — Recover Q/QC semantics from source and accepted decisions;
  implement shared backend invocation, stateful q, structured qc with
  explicit output target, alias/role separation, backend queues and
  lifecycle, role/prompt composition. Keep model outputs inert until
  validated; no partial target writes on failure. Confirm exact command
  syntax, role registry shape, target symbol semantics and backend adapter
  API before freezing them. No bot training.
- [ ] P5 — Tool registry and authorization: descriptors are declarative,
  not grants; tools map to CS commands. Model tool requests are inert
  until authorized and dispatched by CS. Q/QC must not bypass CS or
  structural write restrictions. If AC is included, use its existing
  optional CS chokepoint; no additional authorization path. Test absence
  of grant, invalid arguments, unknown commands and unauthorized targets.
- [ ] P6 — External client integration: test via library/CS boundary first;
  select a transport only if needed. No separate inference implementation
  per client; external orchestration owns its own sequencing, schemas
  and application-specific decisions. Provide a fake backend for offline
  regression and a configured real backend smoke test.
- [ ] P7 — Build and verify: CP development composition with Q and the
  required structured data and command facilities; compare Q-free
  composition. Verify dependency closure, zero external AIGMos package
  dependencies, physical pruning and repeatable boot. Run CS/Q/QC tests
  and report actual output with source revision and target. MP Hardcore
  compatibility and full 1.8 parity remain separate outstanding checks.

## First vertical acceptance scenario

A client submits a CS command to a configured local inference backend.
The role declares the expected structured response. QC validates the
decoded result and stores it only in the explicitly selected compatible
target through the governed state operation. The client can retrieve it
through CS and use deterministic commands to compare or aggregate it.
Malformed output, unknown role/alias, denied access, invalid target or
backend failure must not be reported as a successful classification.
A second invocation can run against the same backend without violating
the accepted queue/concurrency contract.

## Existing source constraints

- Model/CTRCT/HARDCORE/HARDCORE_SET.cw (A19-005)
- Model/CTRCT/HARDCORE/INPUT_STATE_GATE.cw (A19-006, A19-054)
- Model/CTRCT/HARDCORE/STATE_ACCESS.cw (A19-007)
- Model/CTRCT/HARDCORE/TER_EXECUTION.cw (A19-008)
- Model/CTRCT/HARDCORE/CS_EXECUTION.cw (A19-011)
- Model/CTRCT/SECURITY/AC_CS_CHOKEPOINT.cw (A19-012, A19-072)
- Model/CTRCT/HARDCORE/EXPOSE_BOUNDARY.cw (A19-013)
- Model/CTRCT/CONFIG/ROOT_CONFIG.cw (A19-016)
- Model/CTRCT/CONFIG/PROTECTED_CONFIG_ACCESS.cw (CLEAN-005)
- Model/CTRCT/Q/OPTIONAL_Q_BOOT.cw (CLEAN-006)
- Model/CTRCT/BUILD/PRUNE_OPTIONAL_Q_AND_AC.cw (CLEAN-008)
- Model/CTRCT/CS/UNWRAPPED_CSO.cw (CSO-02/03)
- Model/CTRCT/ERROR/HARD_FAIL.cw (ERROR-01/06)

Open G-001 through G-013 remain in Model. Official CW validation,
runtime correspondence and release readiness are not established by this
worklist. ESP8266 and other hardware work remains in development/TODO.md.
