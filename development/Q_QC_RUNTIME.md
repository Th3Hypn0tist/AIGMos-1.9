# AIGMos 1.9 — Q/QC development build

**Current applicability (2026-12-29):** only Q and QC are active. Dated entries below are historical development checkpoints, not current command or configuration instructions. The active queue contract is `developer/contracts/AIGMos_1.9_Q_QC_Queue_Applicability_Delta_v0.1.0.json`.

Status: UNLOCKED / implementation worklist, not a canonical contract or release.
Base: c8fcff4b5be6f589c4b08b28178b5622d95f7a32; Model 0.6.4.
Canonical authority remains Model/model.cw and its pinned CW_CORE 1.6.0
specification context. No new specification reference or LOCKED claim.

## Objective

Produce an executable Linux CPython development composition of AIGMos 1.9
for a native Expose/domain integration. The consumer must reuse shared CS,
TER/Runner, inference, identity, authorization, resolution and presentation
capabilities rather than retain parallel runtime infrastructure. Host-callable
CS is the first test boundary, not the final integration architecture.
This is a feature-selected 1.9 development build, not a new independent AI runtime. Full 1.8 parity remains a separate
release criterion across the union of valid compositions.

## Owner scope correction — 2026-12-04

Deliver the usable AIGMos 1.9 foundation ASAP. Q/QC is the development
subject, not a prerequisite for handing over the foundation. The following
six components are to be refined jointly with the KnowledgeEngine project:
Q/QC, Role Registry, #T Tool Registry, Ollama adapter, OpenAI adapter, and
the new native System1 adapter. Retain existing usable implementations as
development material; do not make completion of these six workstreams a
blocking condition for the foundation delivery. Do not remove them merely
because their final behavior remains unlocked.

Prioritize boot, HardCore, CS/STATE/TER/Runner, trusted command and adapter
extensions, IAM/AccessCore, DWH, PostgreSQL and Expose infrastructure.
The six joint development targets remain within the eventual KE capability
closure. Their detailed integration requirements and acceptance tests below
remain applicable to the completed KE composition, not the initial foundation
handover. No bypass of access enforcement or implicit cloud fallback.

## IAM integration target — owner clarification (2026-12-04)

The initial KE deployment selects the existing IAM deployment at
https://aigm.fi/iam as its local IAM parent. The local runtime uses the local IAM identity
boundary, not a direct dependency from each CS command to the remote
website. The binding must preserve canonical user identity; do not create
an independent KE identity authority or conflicting user identities.
Reference: Th3Hypn0tist/IAM, DEPLOY.md and php-light/README.md (iam.light 1.1).
The documented remote domain-aware session endpoint is
GET /iam/api/me.php?domain=<domain>.
IAM establishes identity; user rights belong to the user and AccessCore
decides authorization at the actual protected boundary. IAM membership and
management tiers are not application permissions. Local IAM availability
does not by itself imply an offline authentication or authorization grant.
Existing architectural source contracts in AIGMos_docs (do not redesign):
- canonical/json/universal/platform/05_IAM.json, locked,
  blob c1dbc69eb290ff6857e49d205a589e29b5ac6078.
- canonical/json/platform/access/00_IAM_AccessCore_Relation_Topology.json,
  unlocked, blob f631ffe729b7eb049e086ecb370588084bf85a7a.
- canonical/json/platform/00_IAM_AC_DWH_EXT_Master.json,
  unlocked, blob 7cb604477854847c678b3b008f65563d49b2ef48.
- canonical/json/security/01_Capability_Permission_Model.json,
  locked, blob e4084f0ce2ea5b77ebbace1a158b169c551be090.

Use the configured iam_parent identity mapping for the aigm.fi binding.
The IAM topology supports local IAM without a parent, identity origin at
either endpoint and missing counterpart materialization on first sync.
iam.update propagates the public #HOME projection through iam_parent;
private Identity data stays local. Parent linkage does not inherit rights.
ac_parent is separate and optional; ancestors may narrow/veto existing
grants but cannot create missing capabilities. Local registration is atomic
with required local Identity and Portfolio records under the configured
identity model. Resource-specific reauthentication does not raise global
session assurance; successful reauthentication rotates keys and final
rejection invalidates the current keys. Use existing operation families.

Source contracts establish behavior; exact local-to-live PHP integration,
selected 1.9 CW Link Ruleset resolution and implementation correspondence
still require verification. Do not equate an unlocked source with a locked
1.9 model or claim live authentication has been tested.

## IAM Expose and deployment roles — owner clarification (2026-12-05)

IAM is a local identity authority and can additionally be exposed as a
network IAM server through HC.EXPOSE. A selected IAM server binding exposes
the canonical /iam/api namespace; it is not a second IAM implementation or
an unrestricted CS proxy. Parent selection and server exposure are independent:
an instance may operate standalone, bind to a parent, serve child instances,
or both bind to a parent and serve children.

At provisioning ask whether an IAM parent is used. If yes, ask for its IP
address or DNS host, and the domain context required by the selected IAM
protocol. The API path is fixed to /iam/api. The selected parent is not
hardcoded to aigm.fi. Current CP adapter uses authenticated HTTPS, no redirect
or implicit fallback. Current development authentication scope is Level 3
only, distinct from IAM management tier.

AccessCore evaluates local IAM IDs and group IDs only. A child IAM may create
a local identity, binding to an existing verified parent identity or creating
the counterpart in the parent as part of registration. When a parent exists,
group management belongs to the parent; the child binds local groups to
parent groups. Parent group/membership removal propagates downward.
Local AccessCore grants concern its own instance only; parent grant bindings
retain target instance identity and parent revocation propagates downward.
Resource permissions inherit downward through the authoritative structure.
All means authenticated local IAM subjects.

Candidate server registration name: >iam. Use HC.EXPOSE lifecycle and an
explicitly selected transport binding. No listener merely from including IAM.
Server endpoints, enrollment, session lifecycle, group synchronization,
revocation, TLS configuration and native tests remain implementation work;
no server transport or live integration is claimed by this note.

## AccessCore Expose — owner clarification (2026-12-05)

AccessCore may also be exposed as a network service through HC.EXPOSE.
As with IAM, local authority, parent binding and server exposure are
independent deployment choices. IAM and AccessCore topology links remain
independent; exposing one does not automatically expose the other.
A parent AccessCore may serve child AccessCore instances while itself
being bound to another parent. The network surface uses the same local
AccessCore authority, not a second decision engine or arbitrary CS proxy.

The protected instance remains part of every remote grant binding and
revocation operation. A child cannot grant rights to the parent or to
another child. Parent control may narrow or revoke existing descendant
rights; no network call, parent connection or Expose registration
implicitly creates a grant. Remote subjects and group identities must
resolve through IAM; remote management and synchronization operations
require explicit authorization. Parent decisions must not bypass the
local grant, structural restrictions or actual execution boundary.

Candidate registration name: >ac. Candidate API namespace: /ac/api.
Both names and the concrete transport/API contract remain UNLOCKED.
Provisioning should ask independently about AC parent binding and AC
Expose. Server transport, authenticated peer binding, instance-scoped
policy synchronization, revocation and tests remain open. No listener
is enabled merely by including AccessCore.

## AccessCore network trust — owner clarification (2026-12-05)

- [ ] AC.29: CPython decision transport: verified HTTPS + HMAC-SHA256,
  standard library only, zero third-party package dependencies.
- [ ] AC.30: MicroPython decision transport: verified HTTPS only in this
  development scope; HMAC is not required on MP. Verify TLS capability on
  the actual firmware. Never silently downgrade CP to the MP profile.
- [ ] AC.31: provision per-parent/child binding identity and private key
  material separately from ordinary config; no key exposure via STATE/CS.
- [ ] AC.32: decision endpoint returns allow/deny only (plus necessary
  protocol correlation/authentication metadata), not resource content,
  group membership, credential or physical storage location.
- [ ] AC.33: authenticated management/synchronization remain separate from
  read-only decision queries. No decision is a bearer authorization token.
- [ ] AC.34: verify source, target instance, exact query correlation,
  freshness and fail-closed behavior; native tests on the target.

Implementation interpretation (UNLOCKED): CP messages use a per-binding
32-byte secret, direction-separated MACs and a fresh random nonce for each
query. A response authenticates the exact request, not just its verdict.
No decision caching or unsigned CP fallback. HTTPS is required in both
profiles. HMAC authenticates possession of a shared secret, not a public-key
signature. Neither transport profile changes the local CS enforcement or
the independent IAM boundary. A parent needs no physical resource access.
Network protocol and key rotation details remain candidate design.

## AccessCore execution boundary — candidate implementation (2026-12-05)

- [ ] AC.11: selected synchronous AccessBoundary wraps the sealed command
  registry used by the unchanged shared dispatcher. Denial precedes handler
  and redactor execution. Credential remains outside diagnostic context.
  Candidate implemented; owner reported native tests passing.
- [ ] AC.12/13: guarded storage facade resolves mount/key and requires an
  authoritative canonical resource mapping; read/write checks and filtered
  navigation implemented for trusted selected handlers. Delete denied pending
  action semantics. Raw STATE remains private; general domain coverage open.
- [ ] AC.14/15: invocation-scoped nested CS and selected volatile TER actor
  propagation implemented. Every queued routine command rechecks live rights.
  No implicit system identity. Owner confirmed 90/90 PASS.
- [ ] AC.18/19: selected BOOT composition and one-way ac.activate implemented.
  CP durable config writer available through trusted persist_activation binding.
  Missing authority fails closed; uncertain write latches CS closed.
  Owner confirmed 86/86 PASS, including CP activation tests. MP writer and
  production composition open.
- [ ] AC.24: five new native cases registered under test ac: commands,
  resources, revocation, ancestor ceiling, required-AC boot rejection.
  Owner reported existing suite passing. Three additional cases now cover
  activation/restart, persistence failure and stale config. Run test ac on
  target; owner confirmed 86/86 PASS. Four new cases cover nested scope,
  nested activation denial, TER actor separation and mid-routine revocation.
  Owner confirmed 90/90 PASS.
  No full integration acceptance.
- [ ] AC.08/10: candidate resource/action declarations, grant/revoke and membership management implemented; eight new native cases passed (98/98 total, owner report).
- [ ] AC.16/17/20/21/22/23/25/27/28: remaining
  EXP, adapters, protected configuration, audit identity, topology, build
  pruning, end-to-end integration and synchronization work.
- [ ] AC.29–34: network trust work remains open.

The facade is a candidate selected composition, not a second CS engine.
Selected BOOT uses the guarded facade; TER commands omitted when unavailable.
Selected active AC accepts TER only with a trusted explicit actor context.
UNLOCKED interpretation: volatile jobs retain an opaque session credential,
not a grant snapshot; trigger actor is bound at reload by trusted composition.
Control checks use write on canonical event/runner resources, rechecked at
admission and execution. Runner start never lends its actor to queued work.
No durable service identity, credential persistence, or automatic refresh.
Initially disabled AC requires restart with active AC before selecting TER.
Expose and boot scripts remain blocked. Nested CS depth limit 16 is
provisional; nested activation denied. Session credentials must not be
reassigned to another principal during their lifetime.
CP writer assumes exclusive ownership of the trusted installation directory. The current storage
fixture uses exact resource identities, not a proof of CW lineage or alias
resolution. No generic resource resolver or structural write authority is
inferred from address syntax. Headers and model correspondence remain
UNLOCKED. Execute tests only on the Linux development target.

## KE domain registration — owner clarification

KE owns registration of its domain commands, Expose bindings and the
domain-specific resource/action surface presented to AccessCore, including
#KE branches that can be subject to access control. KE does not own user
permissions. Rights belong to the user; AccessCore evaluates the authenticated
user's rights against the requested action and resource. KE registration
only declares commands, Expose bindings and controllable resources; it does
not assign rights to itself or to users. AIGMos provides the generic
registration and enforcement mechanisms; it must not hardcode KE commands,
Expose declarations or KE branch names into the shared runtime.

Registering a command, Expose binding or resource scope is not by itself
an access grant. IAM establishes the subject; AccessCore owns the decision
(subject, action, resource, context) -> allow | deny. CS and the service
performing the protected operation enforce that decision at execution.
Check the actual resolved #KE resource and operation, not merely the
command name or a caller-supplied resource string. Reading, writing and
executing are separate actions as applicable. Domain handlers may not
bypass these boundaries. The exact registration schema, branch matching
semantics and policy provisioning interface remain to be resolved against
the existing contracts; no concrete permissions are granted by this note.

## AccessCore allowlist — owner clarification

AccessCore is a positive registry of allowed commands and resources.
An undefined permission does not exist. Rights use Linux-inspired
principal categories: user, group, all. Both command and resource
permissions must support these categories. IAM is the identity and
group membership authority; command or resource registration does not
grant access. Preserve the independent structural restrictions and
ancestor ceilings.

Candidate implementation interpretation (not yet locked): union of
explicit user grants, grants for verified group memberships and explicit
all grants, intersected with applicable ancestor ceilings. All means
authenticated subjects, not an anonymous access bypass. This is additive
allowlist semantics, not an assertion of POSIX owner/group precedence.
Resource grants inherit downward through the authoritative structure.
Exact operation vocabulary and final persistence schema remain open. No local negative rules in the proposed positive
registry; reconcile this simplification with historical explicit-deny
contract language before claiming canonical conformity.

## STATE and mount registry — owner corrections (2026-12-04)

Retain the existing SQLite-backed basic STATE in the CPython foundation,
as in the previous runtime. Do not remove SQLite or replace it with
PostgreSQL on account of KE's domain persistence requirements. KE's
PostgreSQL databases remain external domain storage reached through adapters;
they are not the AIGMos basic STATE backend. This supersedes the earlier
MEM-default proposal for this CPython development composition. Preserve
the MicroPython-compatible HardCore boundary; SQLite is not a mandatory
MicroPython dependency. Exact general 1.9 storage contract reconciliation
remains open; do not silently rewrite the existing canonical model.

### Owner correction — target-specific default STATE (2026-12-04)

The older CW MEM-default statement is incorrect. The default basic STATE
adapter is FILE on MicroPython (MP) and SQLite on CPython (CP).
MEM is mandatory in every build, both MP and CP, and must never be
pruned. It provides volatile storage but is not the normal target default.
FILE is prunable even on MP when the selected composition does not need
it. An explicitly selected alternative binding is distinct from the target
default. A build that prunes its normal default must have a valid explicit
basic STATE binding; no automatic MEM fallback or implicit mirroring.
Mandatory MEM inclusion is distinct from default storage selection and
does not prescribe new mount identities or permissions.
HardCore STATE remains adapter-independent; trusted BOOT/build composition
selects and binds the default adapter.

Implementation gap: the existing FILE adapter is CP-only and depends on
Linux filesystem APIs. Provide an MP-compatible FILE implementation using
the same storage interface before claiming the MP default is implemented.
A MEM fixture tests adapter-independent behavior, not MP default storage
or persistence. Verify target-specific boot binding and persistence across
restart on the actual targets. Reconcile the older UNLOCKED CW statements
(A19-007, A19-055 and HC.STATE/FILE/MEM logic) with this owner correction;
do not alter historical source provenance or claim CW validation.

SQLite, MEM, FILE and PostgreSQL are all adapter modules, not different
STATE mechanisms or mandatory HardCore implementations. AIGMos must provide
one mount registry that binds logical mount identities to configured adapter
instances. Basic STATE in this CPython composition is bound to SQLite.
Other mounts may select MEM, FILE, PostgreSQL or other registered adapters.
Adapter registration and mount registration are separate: an available
adapter does not imply a mounted instance or an access grant. Keep physical
connection details in protected configuration; route through the resolved
mount and enforce the user's actual resource rights. No silent fallback
from an invalid required mount to basic STATE.

Existing A19-058 / Model/CTRCT/STORAGE/MOUNT_BINDINGS.cw already requires
fixed standard mount identities, configurable adapter bindings, custom
mounts, inactive unbound optional modules, boot failure for missing active
required bindings and restart for binding changes. Preserve these rules.
Development ZIP 0.1.2 contains adapter discovery in system/adapters/registry.py,
legacy state.routes configuration and StateRequest.register_route with
boundary-qualified longest-prefix resolution. Reuse these where compatible;
headless BOOT currently bypasses the common registry and uses MEM plus an
optional FILE route. Unify that path instead of adding a parallel registry.
Exact mount IDs, configuration schema, adapter capability contract and
migration of legacy route definitions remain open. PostgreSQL transport is
not yet a mounted STATE adapter.

## EXPOSE transport scope — 2026-12-04

Defer OSC in and OSC out from the KE development composition. Preserve
their source and contracts for other targets; omit their exclusive runtime
dependencies from this build. Select HTTP/REST for the KE integration.
Local CS is the native command surface of HardCore, NOT an EXPOSE
binding or transport. Host-callable CS remains available independently
of EXPOSE for local execution/testing.

REST is already specified. Implement the existing 1.9 contracts, not a
new REST API or raw CS proxy:
- Model/CTRCT/REST/REST_GET.cw (A19-032, A19-033): GET /rest/<path>
  evaluates ?REST:<path> through EXP/CS; GET is read-only.
- Model/CTRCT/REST/REST_MODES.cw (A19-034–036): $ mode is GET-only
  and buildable without #; # mode supports GET and POST. POST writes
  validated JSON to the route-derived #REST:<path> and returns
  ?REST:<path> if a response is configured. POST response is optional in
  1.9, intentionally diverging from the older WEB_REST contract.
- Model/CTRCT/REST/REST_SECURITY_AND_SELECTION.cw (A19-037–038):
  deterministic symbol mapping, no dynamic route registrar, raw parser
  proxy, shell or body-selected command; $ mode must not pull in #.
- Model/CTRCT/EXP/EXP_EFFECT_BOUNDARY.cw (A19-031): restricted
  read/compute/result execution context for ordinary EXP evaluation.

Reference: AIGMos_docs/canonical/json/interfaces/01_WEB_REST.json
(locked v1, blob 6fa16536dbb603677ee7ca8df7fccf1d2f9740fe) and
canonical/json/expose/02_Port_Editor_Contract.json (locked 0.2.0,
blob 2c9fea05fcb392aa67d1dcb580e2939ec2a819b1). Reuse applicable
transport validation, request isolation and lifecycle constraints; do
not override explicit 1.9 divergences with older source material.

KE uses # mode because structured state and POST are needed for its
interaction surface. KE declares its own domain bindings, not arbitrary
HTTP handlers; use the existing deterministic REST mapping and governed
runtime operations. IAM establishes identity and AccessCore decides
the user's rights at the actual protected operation. No unrestricted
public CS, raw STATE or database access. HTTP/REST remains optional in
the general architecture (A19-013, A19-015). Implement and test the
existing semantics; precise configuration field names, deployment
binding and implementation correspondence remain open. No new REST
semantic design task is required.

## Execution order and acceptance

P4 and the tool-specific portion of P5 are joint KE development work, not
foundation handover gates. P6/P7 provider and full integration acceptance
are subsequent gates. The foundation must be independently bootable and
testable without requiring live inference. Existing Q-containing build
configuration rules remain applicable; a Q-free foundation composition may
omit Q and its exclusive configuration/dependencies.

- [ ] P0 — Identify the exact 1.8 source revision and inventory reusable
  Q/QC, backend, state, registry and command handlers; reconcile with Model
  and registered development decisions. Do not equate public README with
  implementation evidence. Record source paths and revisions.
- [ ] P1 — Implement the necessary Hardcore closure: INPUT, STATE, TER,
  CS, EXPOSE. Keep Hardcore MP-compatible and zero external dependencies;
  use one CS authority. No public raw STATE API or direct INPUT read/CS access.
  Bind basic STATE to SQLite via the common mount registry for this CPython
  composition; SQLite, MEM, FILE and PostgreSQL are adapter modules.
  Default basic STATE is FILE on MP, SQLite on CP. MEM is mandatory in
  every build and never pruned; FILE can be pruned if not required by the
  selected composition. Verify mandatory MEM inclusion separately from
  default adapter selection.
  Implement and verify the MP FILE adapter and target-specific BOOT binding.
  Do not force SQLite onto MicroPython targets.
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
  implement shared backend invocation and required stateless structured qc;
  interactive stateful q is optional for this composition. Resolve actual qc
  result/target contract, alias/role separation, request-correlated completion,
  backend queues and lifecycle, role/prompt composition. Keep model outputs inert until
  validated; no partial target writes on failure. Confirm exact command
  syntax, role registry shape, target symbol semantics and backend adapter
  API before freezing them. No bot training.
- [ ] P5 — Tool registry and authorization: descriptors are declarative,
  not grants; tools map to CS commands. Model tool requests are inert
  until authorized and dispatched by CS. Q/QC must not bypass CS or
  structural write restrictions. AC remains optional in the general build
  model but is mandatory for this composition, with IAM identity context
  and enforcement at actual protected operations; no parallel authorization path. Test absence
  of grant, invalid arguments, unknown commands and unauthorized targets.
- [ ] P6 — External client integration: test via library/CS boundary first;
  then bind native Expose/domain actions. No separate inference or scheduler
  per consumer; the domain owns authored schema, typed page compilation,
  application decisions and evidence, while shared Runner owns execution. Provide a fake backend for offline
  regression and separate configured real backend smoke tests for Ollama,
  OpenAI and native System1. OpenAI invocation requires explicit authorization.
- [ ] P7 — Build and verify: CP development composition with Q and the
  required structured data and command facilities; compare Q-free
  composition. Verify dependency closure, zero external AIGMos package
  dependencies, physical pruning and repeatable boot. Verify MEM remains
  included in every build, including FILE-free compositions. Run CS/Q/QC tests
  and report actual output with source revision and target. MP Hardcore
  compatibility and full 1.8 parity remain separate outstanding checks.

## First vertical acceptance scenario (joint KE development; not a foundation handover gate)

A client submits a CS command to a configured local inference backend.
The role declares the expected structured response. QC validates the
decoded typed result; the authorized domain action maps and writes it only
to the explicitly selected compatible target through governed operations.
The client can retrieve the result through CS and use deterministic commands
to compare or aggregate it. No implicit persistence or target selection.
Malformed output, unknown role/alias, denied access, invalid target or
backend failure must not be reported as a successful classification.
A second invocation can run against the same backend without violating
the accepted queue/concurrency contract.

## Consumer-driven capability closure (requirements v1.0.0, 2026-12-04)

The consumer input defines 47 requirements (46 MUST, 1 SHOULD), 20 foundation
requirements, 27 first-use-case requirements and 16 acceptance tests. These
counts describe requirements, not implemented or validated functionality.
The supplied reference snapshot is `Th3Hypn0tist/AIGMos` at
`20383e681dd49f3be33070dba41bbcdc4034ef63`; it is not established as the
complete 1.8 migration source. Preserve existing canonical decisions.

| Work package | Requirement IDs | Gate |
| --- | --- | --- |
| Typed state, CS/extension catalog, outcomes and correlated completion | RT-01–05, RT-10 | Foundation |
| IAM, AC enforcement, least privilege and trusted extension boundaries | AC-01–05 | Foundation |
| Tool descriptors and authorized tool selection/dispatch | T-01–02 | Foundation + first use case |
| Stateless qc, pinned roles, typed validation, providers, native System1, inventory, queue | Q-01–09 | Foundation + first use case |
| DWH routing, PostgreSQL, scoped CW operations and revision authority | DB-01–05, CW-01–02 | Foundation + first use case |
| Shared Runner lifecycle, typed pages, simulation/play, bounds and telemetry | RT-06–09, RT-11 | First use case |
| Source interfaces, schema and flowchart compilation, deterministic operators | SRC-01–02, SC-01–03, FC-01–03 | First use case |
| Native Expose, WebEngine, WebGUI, Structure editor integration | WEB-01–03 | Foundation + first use case |
| Provisioning and repeatable pinned build/test evidence | OPS-01–02 | Foundation + first use case |

Mandatory composition includes AccessCore binding, IAM identity, DWH, #T,
one canonical role authority, qc, model inventory, Ollama, OpenAI, System1
and PostgreSQL adapters, Expose, WebEngine/WebGUI, Schema/Flowchart and CW
persistence. Owner correction (2026-12-04): OpenAI adapter inclusion is
mandatory in this build; System1 is a new distinct required adapter, not an
Ollama/OpenAI generative protocol fallback. Inclusion does not grant use:
remote inference remains disabled by default and requires explicit configuration
and authorization. External transport/database dependencies remain external
adapters. Optional: interactive q, local Panel. Deferred:
parallel branches, Timeline/scheduling UI, multimodal inference, device target
integration and autonomous execution. This does not change general HardCore.

Open integration decisions: exact role namespace (#ROLE vs observed #ROLES),
actual CS/HandlerResponse and async completion contracts, provider output
constraints and native System1 transport, PostgreSQL adapter routing, Expose
registration and build-selector schema. Do not invent a second command dialect.
Use one Runner; page-specific domain compilation is not a new scheduler.

Provider acceptance: AT-10 must include separate Ollama, OpenAI and native
System1 tests before the complete KE build is accepted; no automatic fallback.
System1 must preserve native scores, stable definition IDs and bounded batching
(Q-05, AT-11); implementation and protocol correspondence remain unverified.

Acceptance sequence: AT-01–05 foundation (typed CS, authorization, pinned
inference, completion); AT-06–16 first use case (source/schema, page order,
operators, real providers, simulation/play, transactional writes, lifecycle,
Expose and migration preservation). No live service or CW validation claim.
All requirements remain open for this new build until verified. The detailed
consumer source is maintained separately; this is a trace index and worklist,
not a copy of the consumer document or a canonical contract.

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

## Security management candidate

HardCore has zero dependencies on IAM or AC. HardCore remains MP-compatible; IAM/AC MP support is optional. Management requires explicit independent mutation authority, active AC and top-level CS. Exact grant removal is not explicit deny. Parent policy mutations remain blocked pending synchronization. Uncertain persistence fails closed until restart. Production authority provisioning, identity retirement, dynamic declarations and reconciliation with older explicit-deny contracts remain open. Command grammar and CW correspondence remain UNLOCKED. Native tests run on Linux target only.


## Session handover — 2026-12-05 (latest continuation point)

**Verified runtime baseline:** `827662e928fea6f22a58ed76af76776acf93d498`
on `Th3Hypn0tist/AIGMos-1.9`, branch `dev/q-qc-runtime`.
Owner's Linux target output:
```
TOTAL 98 | OK 98 | ERROR 0 | 25.908 ms
```
This supersedes all earlier pending-test notes for the 98-case baseline.
No assistant-side test execution or official CW validation. Main untouched.
This handover commit changes documentation only.

### Working method (owner requirements)

- Implement a coherent work package, native regression tests and updated
  worklist together; publish one verified branch update. Do not stop at an
  unreferenced Git tree. Verify commit/ref success before reporting delivery.
- Use GitHub tools directly; never run executable tests in the assistant
  environment or GitHub. Owner runs `git pull && python3 development_host.py`
  then `test all` or the changed group at CS>. No redundant runs for
  documentation-only changes. Report actual owner output, not predicted PASS.
- HardCore has **zero dependencies** on IAM, AC or EXP. No optional reverse
  dependency either. Generic CS effect restriction may live in HC.CS, but
  no EXP/AC imports or feature-specific hooks there. BOOT/trusted composition
  wires optional features. HardCore always MP-compatible; IAM and AC MP
  support optional, CP required. AIGMos itself zero external dependencies;
  external adapters may use justified external drivers.
- Model remains UNLOCKED, pinned CW_CORE 1.6.0 (CCF 2.6.0, NT 1.19.0,
  Rules 4.4.0). Legacy source header dialect MP means CP+MP; candidate
  CodeMarkup MP/CP/BOTH is separate. Do not claim validation or lock.
- Foundation first: EXP, REST, DWH, PostgreSQL, authenticated Expose and
  IAM/AC integration; Q/QC, Role, #T, Ollama, OpenAI and System1 jointly
  refined with KE, not initial foundation delivery blockers.

### Last delivered security work

Exact ResourceRegistry, sealed CS declaration binding, ac.grant/ac.revoke,
iam.memberships.set, independent mutation authority, private persistence
and fail-closed uncertain writes. Eight new native cases passed, including
SQLite restart, nested management denial, command visibility and live
membership effects. See system/accesscore/{engine,boundary,resources}.py,
system/iam/engine.py, system/library/commands/security.py and
tests/system/test_accesscore.py. No implicit admin or tier-derived rights.
No automatic BOOT registration of management commands. Actual production
authority provisioning and private store wiring still open; callbacks are
trusted composition, not proven production authority. Parent policy mutation
blocked; parent group membership owned by parent. Local grant removal is
not explicit deny; older LOCKED capability contract has explicit deny
precedence, unresolved. ID retirement, atomic Identity/Portfolio registration,
parent counterpart creation/sync/revocation, topology and live session
integration remain open. No user/identity creation commands yet.

### Next work package: EXP (not published)

Canonical source: Model/CTRCT/EXP/{EXP_CLASSIFICATION,EXP_DEFINITION_SOURCE,
EXP_EVALUATION,EXP_EFFECT_BOUNDARY}.cw (A19-025..031). EXP is optional
System Lib, not HC or Core Module. Exact named definition -> shared CS ->
actual CSo data result; ? is dynamic projection, not definition storage.
No mandatory #EXP, independent parser/dispatcher, ancestor fallback or
table engine. Config selects definition source/adapter/path; shape UNLOCKED.
Only read/compute/result effects; unknown/write/control denied before
redactor and handler, nested calls cannot widen the restriction.
Preserve current authenticated actor and resource authorization, including
the expression identity itself. No separate EXP execution engine.

A first unreferenced candidate Git tree
`80ee5e2eabd8edf7bc9905dabc44d423bf02ba2d` was successfully created
against the verified baseline tree `08315ea3e6e3e27826e09f544d4ab88c3cc370b3`.
It contains candidate changes to system/cs/dispatcher.py,
system/accesscore/boundary.py, system/library/commands/basic.py:
generic restricted execution counter, AC registry effect forwarding,
restricted invocation-scoped nested executor, get ? routing and basic
command effect declarations. **Not committed or tested.** Inspect/rebase
or reconstruct from the actual current branch. A subsequent create_tree
attempt for system/boot.py and system/lib/expressions.py returned no SHA;
do not assume it exists. No EXP tests or branch update yet.

Candidate EXP design to review: Expressions(config, sources, execute,
authorize, errors), config {source,path}, selected trusted factory
returns exact lookup(name)->CS line or None. Authorize exact ? identity
before lookup. Detect cycles, provisional depth 16, propagate shared
Error, require actual payload (including false/0/null), never bool
found/executed or bare OK. Use existing CS parse/dispatch. Candidate
BOOT contextual command_setup factory would bind shared restricted
executor and selected expression source; avoid introducing a feature
dependency in HC. Do not trust caller-supplied executor/authority.
For AC composition use invocation-scoped restricted nested capability,
not a new credential or raw dispatcher. For non-AC use shared restricted
dispatcher. Review whether denied AC commands retain AC_DENIED rather
than being converted to CS_EFFECT in restricted scope. Check ls > and
other read-labelled handlers for side effects, ensure trusted handlers
cannot bypass effect checks via raw state or nested calls. All candidate
ABI choices remain UNLOCKED. No REST until EXP path is verified.

Next action: finish EXP end-to-end selected BOOT composition and native
tests (exact lookup, actual result, missing/malformed, recursion, denied
effects before handler/redactor, nested scope, live AC actor and resource
denial, no EXP build), update development_host test group and worklist,
then commit and update dev/q-qc-runtime atomically. Owner runs target tests.


## EXP candidate delivery — 2026-12-05

Implemented selected BOOT composition for optional EXP, exact configured
source lookup, canonical expression-resource authorization before lookup,
shared restricted CS execution, typed CSo payload preservation, and
recursion/missing/malformed/empty-result rejection. Generic HC.CS effect
ceiling permits read/compute/result and is inherited by nested dispatch.
AC denial precedes effect/handler/redactor resolution; guarded STATE
mutations reject restricted execution. HC has no EXP or AC imports.

Candidate ABI remains UNLOCKED: root exp {source,path}, trusted source
factory and canonical resource resolver, contextual command setup,
recursion depth 16. ls remains unclassified under the restricted ceiling
because its Expose endpoint callback has not been established read-only.
Trusted handlers and providers must honor effect declarations; this is
not a Python sandbox. Non-AC trusted handlers still receive raw STATE.
Production definition provider and canonical resource mapping remain open.
No general deployment or physical pruning claim.

Six native EXP cases registered (results, failures, effects, access,
unselected, config); expected suite inventory 104, not a PASS claim.
Owner runs git pull, python3 development_host.py, test all.
REST is next only after verification. Prior unreferenced tree superseded
by this candidate; canonical Model unchanged.


## REST candidate delivery — 2026-12-05

Owner requested continuation. No EXP target output has been supplied;
98/98 remains the latest verified baseline. EXP and REST candidates
require target regression together. This continuation does not certify EXP.

Implemented A19-032..038 deterministic mapping in
system/library/expose/rest.py and explicit loopback-only cooperative CP
HTTP binding in rest_http_cp.py. GET uses restricted shared CS to read
?REST:<path>. # mode POST validates strict JSON, writes #REST:<path>
through the fixed set operation, then evaluates the configured exact
response if present. No configured response yields HTTP 204; configured
response failure after write remains failure, without rollback.
$ mode has no write capability or structured mount requirement.
No arbitrary CS proxy or endpoint registry. Slash-separated ASCII
segments map to colon-separated symbols; traversal, percent encoding,
empty segments, query strings and injected symbol syntax rejected.
Bounded body, duplicate JSON members and non-finite numbers rejected.
HTTP JSON errors are sanitized; no raw request logging or CORS.

Selected BOOT Expose factory and generic cooperative poll steps preserve
HardCore protocol independence. Named local binding and port are distinct.
AC-selected BOOT still rejects all Expose setup: authenticated Expose
requires a later dedicated authority/lifecycle package. Local listener is
not safe against untrusted local processes and not a production endpoint.
CP stdlib only. MP transport, total request deadline, rate limiting,
production configuration/response presence source, build pruning,
authenticated Expose, TLS and official CW correspondence remain open.
Response presence callback must be trusted and exact; not a new route
registry. HTTP status framing and factory ABI remain UNLOCKED.
Five native REST cases added, including owner-target loopback lifecycle.
Expected inventory 109 (98 baseline + 6 EXP + 5 REST), no PASS claim.
Next: owner runs test all; correct failures before DWH/PostgreSQL.


## Verified EXP and REST baseline; local DWH candidate — 2026-12-05

Owner target output for runtime commit `edddb6d6fd0ec4e3da5600d4f3efc2225be3da84`:
```
TOTAL 109 | OK 109 | ERROR 0 | 31.318 ms
```
This supersedes previous pending EXP/REST test notes. No assistant-side
test execution or CW certification.

DWH references inspected: AIGMos_docs platform master
7cb604477854847c678b3b008f65563d49b2ef48, DWH module
f757245d9acb60c5a4f09eaabcebf93af04474d8, dwh.members projection
661058fed726ac9c3888064bb2c7a4e1eedb614b; current 1.9 A19-058 and
consumer DB-01/02, CW-01/02. Historical canonical pins are provenance,
not replacements for the current CW_CORE 1.6.0 closure.

Implemented optional local DWHState boundary in system/dwh/state.py.
Selected BOOT state_setup composes it before AccessCore; HC.STATE still
uses the single actual mount registry. Exact owner-supplied declaration
(mount,key) -> (canonical_id, profiles, actions) or None determines
structured path admission and read/write/delete/navigation capability.
No prefix-inferred canonical identity, implicit lineage or alternate
adapter routing. AccessCore grants cannot override structural denial;
navigation filters structurally inadmissible children and then AC
filters unauthorized children. Basic dollar operations retain existing
STATE semantics; AC canonical identity still requires explicit provider
declaration. Raw STATE remains private for trusted INPUT/restore.
Generic BOOT adapter_interfaces registers selected interface profiles
before factory registration/sealing; no DWH dependency in HardCore.

Four native cases in test_dwh.py use independent tracked MEM adapters
at #PSQL:index:chats and #PSQL:knowledge:chats (fixture only, not a
PostgreSQL implementation), exact resource declarations, AC intersection,
unbound nested mount rejection, malformed/missing declarations and
unselected/basic STATE compatibility. Expected test inventory 113.
Candidate ABI UNLOCKED. Provider must be stable during synchronous
operations and own alias equivalence; atomic value read does not imply
field-level projection. Actual CW-backed declaration provider, canonical
lineage/revision resolution, dwh.members projection, EXT/remote transport,
projector/action catalog and scoped CW transactions remain open.
Next foundation package: PostgreSQL adapter using actual mount and
declared interface contracts, no arbitrary SQL/implicit schema creation,
no replacement of basic SQLite STATE. Keep database and CW authority
separate. Owner runs test all on target before further acceptance.


## Verified local DWH baseline; PostgreSQL candidate — 2026-12-05

Owner target output for runtime commit `383dd91da312562e17951d151d440ced57300cf5`:
```
TOTAL 113 | OK 113 | ERROR 0 | 30.935 ms
```
Supersedes local DWH pending-test note. No assistant-side execution.

Implemented system/library/adapters/psql.py against DB-01/A19-058.
One fresh connection and explicit pre-existing table per selected mount,
e.g. #PSQL:index:entries:0001 and #PSQL:knowledge:entries:0001.
The actual mount registry selects the adapter; no separate routing.
Candidate storage profile maps a single text primary key to NOT NULL
jsonb. Checks database, relation, column types, deterministic collation
and primary key; no CREATE/ALTER/DROP, implicit migration or fallback.
Read-only by default; typed JSON, parameterized data, validated quoted
identifiers, bounded navigation, explicit transactions. Failed operation
rolls back; uncertain commit or failed rollback invalidates connection.
Never retries a mutation. Basic CP STATE remains SQLite by default.

Only the selected external adapter factory imports psycopg (version 3
API); protected DSN supplied via explicitly named environment variable.
Driver and actual database are external dependencies, not mandatory
AIGMos/HardCore dependencies. Database transport/TLS/role configuration
is operator-owned; use least-privilege roles and explicitly configured
libpq security. No connection credentials in CS or diagnostics.

Five native PSQL cases use scripted DB-API doubles; expected inventory
118. These do not establish live driver/server compatibility. Opt-in
owner live smoke is separate from test all:
```bash
python3 -m tests.psql_live --dsn-env AIGMOS_PSQL_SMOKE_DSN \
  --database aigmos_smoke --schema public --table entries \
  --key-column item --value-column payload
```
If module resolution conflicts with an installed tests package, run
`PYTHONPATH=. python3 tests/psql_live.py` with the same arguments.
Use only an explicitly provisioned disposable test database/table,
with text primary key item and payload jsonb NOT NULL. Add --write
only to test insert/read/delete on that disposable table. No automatic
DDL. The smoke checks absence of a fresh unique key; on uncertain
write it reports the key for operator inspection, never retries.
Actual KE CWStore/reader schemas are NOT this candidate storage table.
DB-02, bounded revision-checked CW transaction capability, source and
knowledge production bindings, CW declaration provider and live
PostgreSQL validation remain open. No implicit conversion of KE CW
data, migration, or schema invention. All ABI choices UNLOCKED.
Next: authenticated Expose, then production IAM/AC integration; resolve
DB-02 against actual KE/CWStore implementation before foundation
acceptance. Owner runs native test all and separate live smoke.


## Verified PostgreSQL native baseline; authenticated Expose candidate — 2026-12-05

Owner target output for runtime commit `5aae2d726019986d720fdee0dfb73828309285df`:
```
TOTAL 118 | OK 118 | ERROR 0 | 31.813 ms
```
This verifies native scripted PostgreSQL driver tests, not live database
compatibility. Live smoke and actual CW transaction interface remain open.

Authenticated Expose now uses separate trusted BOOT composition with
active AC required at boot. Existing unauthenticated Expose composition
remains rejected with selected AC. Lifecycle-bound ingress rechecks live
IAM identity, then shared CS performs command/resource checks; no grant
from admission. GET uses restricted CS, POST fixed set and optional
restricted get, same mapping as existing REST. Bearer credential is
request-local; no actor cache, raw command API or identity from payload.
Expired/revoked/unknown sessions denied; no disabled-AC fallback.
CP HTTPS binding uses stdlib TLS server context, TLS >=1.2, explicit
certificate/key and allowed Host values, loopback default, explicit IPv4
bind. No plaintext credential fallback or CORS. No network listener
unless selected and provisioned. Old local HTTP binding rejects
AuthenticatedRest and Authorization headers.

Candidate bearer token grammar matches existing IAMHTTPClient token
grammar. HTTP 401 admission, 403 AC denial and existing response status
framing remain UNLOCKED. No new dependencies in HardCore or AIGMos.
Three new native cases: live IAM/AC fixture admission and revocation,
POST authorization, disabled AC and missing TLS identity rejection.
Expected inventory 121; no assistant execution or PASS claim.
Actual TLS handshake/client trust and production IAM session provider
not yet validated. No production exposure claim: total request deadline,
rate limits, peer policy, server certificate provisioning and live TLS
acceptance remain open. IAM/AC server endpoints, parent topology/sync,
production persistence and credential lifecycle are separate work.
Next: production IAM/AC composition and session binding, then actual
CWStore capability closure; do not treat fixture session map as
production authentication or DB-02 as complete.


## Verified authenticated Expose; selected IAM/AC persistence composition — 2026-12-05

Owner confirmed tests OK for runtime commit
`233d57467f932a23d740e8ecd7309410201ce0f9` (expected inventory 121).
No exact output line or elapsed time was supplied. This is native
regression confirmation, not live TLS or parent IAM validation.

Added system/library/security/composition.py: explicit selected BOOT
factory joining IAM, AccessCore, private stores, canonical resource
providers and independently authorized management registration. Private
IAM/AC records must already exist and match instance identity; no default
policy, automatic user creation or implicit administrator. Unknown
persisted principals reject composition. Private adapter must be a
dedicated trusted instance outside general STATE mounts; its lifecycle
is now closed by BOOT on failure and shutdown. Opening/provisioning
physical storage and filesystem permissions remain installation
responsibilities. Existing SQLite adapter may create an empty table
on a missing file, but BOOT rejects absent security records.
Management remains opt-in and exact mutation authority is supplied
independently of command grants.

Local IAM mode requires a selected live session verifier. Parent mode
uses the existing IAMHTTPClient.me for live token validation and exact
existing local identity linkage, never parent ID/username/tier as local
identity, and never materializes a user merely from a session.
Parent membership/group authority must be explicitly supplied; the
existing PHP me endpoint alone does not provide that contract. No offline
fallback, grant inheritance or token persistence added. Parent linkage
and group synchronization, counterpart creation, atomic registration,
identity retirement, local credential provider, session rotation and
IAM/AC server endpoints remain open. No new external dependencies.

Three native SECURITY cases: private SQLite restart and management
authority, missing/wrong-instance record rejection, parent session
mapping and live membership/revocation using scripted IAM transport
and parent group provider. Expected inventory 124, not a PASS claim.
No assistant-side executable tests. Production provisioning and live
aigm.fi integration still require explicit configuration and verified
parent group interface. No claim of production-ready security.
All ABI choices UNLOCKED. Next: inspect actual KE CWStore interfaces
and implement DB-02 scoped revision/transaction capability, then
foundation acceptance and remaining live integration gates.


## Verified security composition; scoped CW capability — 2026-12-05

Owner confirmed tests passed for runtime commit
`c27cc92c1dff4cfb8f5c5ffbfd96bb1482b9ea99` (expected inventory 124).
No exact output line or elapsed time supplied. No assistant-side tests.

DB-02 implementation based on actual KnownledgeEngine
a1b0b9b588235dc1eb3963c0cb2c66f57cf749bc persistence/store.py,
persistence/postgresql/schema.sql, operations.sql and web/cw_reader.py.
Existing cw.read_entity, cw.read_property, cw.list_entities,
cw.read_revision and cw.apply remain the database authority. No schema
change, arbitrary SQL, generic STATE write, import or unrestricted model
export introduced. Shared PostgreSQL transaction lifecycle reused.

New selected psql_cw adapter binds one explicit database/model ID,
canonical identity/version and exact CW_CORE:1.6.0 specification closure
(including manifest and artifact Git blob checks). Reads require expected
live revision, use repeatable-read snapshot; atomic apply delegates
revision conflict, idempotency and Link Property projection to cw.apply.
Bounds: 1000 operations and 4 MiB encoded batch. No automatic retries.
Read-only by default. Existing table adapter and basic STATE retained.

Selected BOOT mounted_command_setup supplies the actual Mount Registry
and invocation-local authorization/effect callbacks to trusted extension.
CWAccess admits exact typed mount, requires owner-provided structural
declaration and canonical resource identity for each operation, applies
AC checks, and requires explicit semantic/evidence batch validator before
mutation. Model-wide enumeration and full entity read must be separately
admitted by the provider; no implicit field visibility. Command grammar
candidate: cw.revision <mount>; cw.entity/cw.property/cw.list/cw.apply
<mount> <JSON object> with expected revision and operation-specific
fields. Not a new CW format or second database authority.

Three new native cases cover scoped CS read, mutation authorization and
batch validation through an adapter double. Expected inventory 127.
Actual SQL adapter has not yet been executed against a driver or server
nor covered by its own scripted connection tests. Read-only static
models, CWReader tree/attachments/model inventory projection, production
declaration/semantic validator, live PostgreSQL, IAM/TLS and integration
acceptance remain open. No DB-02 completion or official CW validation
claim. Candidate ABI remains UNLOCKED. Next: SQL adapter-specific
regressions and selected foundation integration with real KE interfaces.


## Verified scoped CW baseline; secured CP foundation integration — 2026-12-05

Owner confirmed tests fine for runtime commit
`f2e57d96ee872ed2fecec59fcfe789192b547c1c` (expected inventory 127).
No exact output line or elapsed time supplied. No assistant-side tests.

Added system/library/foundation_cp.py, explicit selected composition
factory returning the existing Boot instance. CP basic SQLite/MEM,
DWH, persistent SecurityComposition, optional EXP, selected PSQL/CW
mounts and authenticated Expose bind through existing lifecycle.
Protected composition requires active AC; no automatic grants,
listener, plugin discovery or fallback. Existing BOOT remains available
for other compositions, including trusted local and MP targets.
Caller provides actual structural/evidence/identity authorities,
configuration and dependency check. CW selected mounts require exact
typed bindings and cannot use generic STATE storage.

Added four native cases under cw_sql: scripted SQL adapter pin checks,
revision-checked reads and read-only rejection, transactional apply
including idempotent retry/conflict/uncertain commit, and secured
foundation composition with actual SQLite private/basic state plus
scripted PostgreSQL connections and IAM sessions. REST mapping exercises
authenticated request -> EXP -> shared CS -> DWH/AC -> CW adapter;
POST and independent index/knowledge revision authority are covered.
Test-only synthetic artifact pins are temporarily patched in memory,
not written into production sources. Expected inventory 131.

No live TLS, PostgreSQL, IAM endpoint or real canonical semantic
validator acceptance. The composition is a library integration
surface, not a fully provisioned deployment or physically pruned
release. No changes to KE or historical canonical model. No formal
CW validation claim. Remaining foundation delivery gate: publish
explicit integration usage/configuration, live read-only smoke on
existing KE database, separately authorized disposable write smoke,
production provider bindings and operational acceptance. Q/QC and
other six joint KE targets are not foundation blockers.

## Foundation development handover — 2026-12-05

Owner verified runtime commit `b6dd800b5dfe4fe472625a286a3eae4e39d656bd`:
```
TOTAL 131 | OK 131 | ERROR 0 | 41.729 ms
```
Published development/FOUNDATION_CP_HANDOVER.md, explicit configuration
example and tests/foundation_live.py opt-in acceptance probes. No runtime
changes or new native cases in this delivery. Live probes not executed.
Both example CW bindings are read-only by default; writes require separate
explicit authority and validation. No production acceptance claim.
Foundation development library delivery is available for KE integration;
live acceptance and production provisioning remain open. Next development
phase: joint KE integration and Q/QC, Role, #T, Ollama, OpenAI, System1.


## Joint KE development: shared Q/QC/QT alias queue — 2026-12-05

Foundation development handover remains published and 131/131 is the
verified runtime baseline. Joint inference work resumes from existing
source contracts, not a new inference architecture.

Inspected AIGMos 1.8 reference 20383e681dd49f3be33070dba41bbcdc4034ef63:
system/cs/commands/qc.py, system/lib/q/{worker,roles,prompt,profile,providers}.py,
docs/contracts/q_ownership_boundary_v1.md. Existing qc queues explicit
output target and raw prompt; no chat history. KE pinned baseline
a1b0b9b588235dc1eb3963c0cb2c66f57cf749bc core/q.py and core/system1.py
remain consumer/protocol evidence, not alternative runtime authority.

Historical locked source contracts inspected in AIGMos_docs:
runtime/queue/00_Q_QC_QT_Queue_Profiles.json (blob
78ebf18df00796c00c6c0de8dfe5f12ac5341b60),
runtime/queue/01_Q_QC_QT_Runtime_Queue.json (blob
3fcb43b6e3a52faf0d07a71eae1cf369aec30fdf), runtime/prompts/03_ROLES.json
(blob 9115e16eee83bac4d0c3435c74ab3be2f97636a8), runtime/tools/03_T.json
(blob b3c9bfbe7711eb5dd010d705f62e4c8dff718cf9).
Preserve exact alias queue identity, q non-preemptive priority, FIFO
qc/qt, raw command deferred expansion and terminal slot release.

Added system/q/queue.py as private Q-owned alias queue primitive.
One active ticket per alias; explicit configured alias inventory;
no family-specific queue, no alias fallback, no symbol expansion at
enqueue. Terminal status metadata is bounded and payload-free.
Completion requires the actual active ticket; stale/forged completion
cannot release a new job. Waiting cancellation is immediate; active
cancellation/timeout must be confirmed by actual worker. Closing with
active work is rejected. Capacity counts active plus waiting; positive
history limit is required. These ABI/bounds decisions remain UNLOCKED.
No new scheduler, thread, command registration, provider invocation,
authorization bypass, target write or Q configuration requirement.
The queue is single-owner and not thread-safe.

Five native cases added under q_queue; expected inventory 136.
No assistant-side executable tests. Q worker and BOOT selection,
validated q.default, role package registry, deferred symbol resolution,
tool registry, scoped asynchronous identity context, typed QC completion,
Ollama/OpenAI/System1 adapters and live provider acceptance still open.
Next work package: exact selected profile/role resolution and Q-owned
configuration validation; then shared worker/CS ingress and provider
interfaces. Canonical Model unchanged, no official CW validation claim.


## Verified alias queue; selected Q profile and pinned role registry — 2026-12-05

Owner target output for runtime commit `014d15d96c32854ef4d11a70ea51b46fa0077d2c`:
```
TOTAL 136 | OK 136 | ERROR 0 | 42.711 ms
```

Implemented Q-owned Profiles and owner_validator in system/q/profiles.py
against CLEAN-006 (Model/CTRCT/Q/OPTIONAL_Q_BOOT.cw), Q-02/04/08/09
and existing 1.8 profile/role separation. The selected owner registers
owners["q"] with existing BOOT; config/q.json is the alias map and its
default entry is q.default. Root config remains free of Q settings.
Missing/invalid selected configuration fails before adapter startup.
Unselected BOOT never reads Q config. Explicit provider inventory,
exact model and digest for local providers, optional unknown remote
digest, positive timeout/context/token bounds, separate stream/think/
view_thinking flags. Remote disabled unless expressly selected; this is
not an inference grant. No alias fallback, role-derived model selection,
credential field or implicit provider selection. Example configuration
is illustrative only; model names/digests must be operator-selected.

Added system/q/roles.py, initial pinned structured role subset from
historical #ROLES contract blob 9115e16eee83bac4d0c3435c74ab3be2f97636a8
and KE Q-02. Inspected actual KE core/coarse.py and core/review.py at
a1b0b9b588235dc1eb3963c0cb2c66f57cf749bc: keep native System1 separate;
review instruction and response schema are distinct from source evidence.
Role definitions load as inert .role JSON from explicitly selected
system/user roots, map to exact #ROLES paths and snapshot a deterministic
SHA-256 of canonical JSON content. Reject symlinks, reserved system
namespace, casefold identity collisions and duplicate JSON fields.
No alternate role if missing or pin mismatches. Output schema supplied
once by role, appended to trusted system instruction at request build,
and returned unchanged for later provider constraint/worker validation.
Whole-prompt symbol references resolve only at request construction
through trusted resolver, max 16 passes and no missing/cyclic fallback.
Tool references are inert metadata, never grants or automatic dispatch.

UNLOCKED subset/decisions: CP role file loading, normalized SHA-256
role pin, explicit output_schema field, exact profile field set and
budget maxima. Historical field-by-field system/user overlay, granular
reload, inline/nested token expansion beyond whole-prompt references,
legacy role preset import, metadata/secret policy validation and full
schema validation remain open. No claims of complete #ROLES contract
parity or filesystem protection against a hostile concurrent installer.
Q BOOT worker composition, live model pin checks, async actor handling,
typed completion, providers and #T are not implemented by this package.

Five native cases added under q_profile, including actual BOOT selected
and unselected owner configuration paths. Expected inventory 141;
no assistant-side execution. Next: shared worker, typed structured
output validation and live invocation authority, then provider and
tool registry integration. Canonical Model unchanged.


## Shared QC worker and strict structured validation — 2026-12-05

Owner repeated the previous exact 136/136 result (42.711 ms).
That is the verified alias-queue baseline, not evidence that the five
new profile/role cases ran. Owner requested continuation. Profile/role
and QC tests remain pending together.

Added system/q/structured.py and system/q/worker.py. Q-01..04/08/09
and RT-10 implementation increment, based on the existing alias queue,
selected profile registry, pinned role registry and HC.CS outcome.
Worker consumes the actual private job ticket, resolves input only
after dequeue, keeps TEXT and DEFINITION separate from the system
instruction, checks the exact role schema before invocation, checks
provider model pin before/after, correlates model/digest/request ID,
and validates typed JSON before a single publication. Rechecks live
authority at start, submit and completion through explicitly selected
trusted callbacks. Domain ID/evidence validator must explicitly approve
the result. No implicit chat state, tool execution, provider fallback,
raw STATE write, retry or separate scheduler. Failure releases the slot
and yields a shared Error outcome. Publication callback must use actual
authorized CS and the originating actor; this package does not yet
bind that callback to AccessBoundary or BOOT.

Candidate JSON subset: object, array, string, boolean, integer,
number, null, enum, const, required/properties/additionalProperties,
items, lengths, numeric bounds, uniqueItems. Unsupported schema
keywords fail closed; duplicate JSON keys, nonfinite values, trailing
text and type coercion rejected. Integer requires exact int (not bool
or float). JSON bound 4 MiB, depth 64, schema depth 32, unique array
bound 1024. These are UNLOCKED development choices. No full JSON Schema
compliance or actual token budget enforcement claim.

Provider interface is synchronous (check_pin and invoke), no actual
Ollama/OpenAI/System1 implementation in this package. Deadline checked
around invocation and completion; cannot interrupt a blocking provider.
Trusted provider must enforce its own transport deadline and confirm
terminal completion. q/qt jobs currently reject as unsupported rather
than simulate chat/tool semantics. Queue remains single-owner.
Actual CS ingress, live asynchronous actor capability, completion
projection by request ID, guarded result-target publication and Runner
await integration remain open. No user-reachable QC command enabled yet.

Four new native QC cases added (typed values, malformed results,
authority/correlation/deadline and schema subset). Expected inventory
145 (136 verified + 5 pending profile/role + 4 new QC). No assistant-side
tests. Next: selected live actor/CS ingress and completion integration,
then provider adapters and #T. Canonical Model unchanged.


## Verified QC baseline; selected QC service and deferred completion — 2026-12-05

Owner target output for runtime commit `9d326540580c950719f0c1486d98701397db1370`:
```
TOTAL 145 | OK 145 | ERROR 0 | 50.331 ms
```
Confirms all profile, role and worker native cases.

Added generic BOOT deferred service selection and lifecycle, with active
AC required. HardCore has no Q-specific imports. Selected service uses
the existing cooperative scheduler; no extra worker thread or scheduler.
QCService registers exact configured qc alias commands, qc.default and
qc.status. Admission returns PendingOutcome with a request receipt,
not an inference result. The trusted host and existing TER Runner poll
the exact private completion capability. Runner does not advance until
terminal success; terminal error stops the routine. Waiting cancellation
on stop/close prevents publication. Active cancellation requires actual
termination; no claim that a blocking provider can be interrupted.

Selected AccessBoundary captures an opaque volatile credential and the
original local IAM principal and command. Live checks at dequeue,
inference and completion reject revocation and changed principal.
QC service requires model infer, role read, target write and originating
command plus actual set permission; resolves symbols via restricted CS
get and publishes exactly one typed value via normal CS set. No raw
STATE access, generated grant or credential projection. The trusted
resource resolver must return canonical identities, not inferred grants.
Status is scoped to the originating local identity and contains no
payload. Terminal records are bounded; host-held private completion
capabilities remain usable after history eviction. Host is trusted and
must not serialize/expose these capabilities to other subjects.

Four native cases cover actual BOOT/AC/CS integration, deferred input
resolution, typed result publication, revocation/rebinding, Runner
await/failure and waiting cancellation/close. Expected inventory 149.
No assistant-side execution. PendingOutcome and receipt/status grammar,
volatile completion retention and generic deferred_setup are UNLOCKED.
Only $/# targets and exact read symbols supported in this increment;
& references, Q chat, QT/tool loops, alias collision reconciliation,
production domain compiler, actual transport deadlines and native
provider adapters remain open. Provider invocation still synchronous
within scheduler step; no live parallel backend execution. Next:
Ollama adapter, actual model inventory/pin checks and structured
request transport, then OpenAI and System1. Canonical Model unchanged.


## Verified QC service baseline; native Ollama adapter — 2026-12-05

Owner target output for runtime commit `a107e980a9528a2b59382b9af064799a8ad04ea2`:
```
TOTAL 149 | OK 149 | ERROR 0 | 52.331 ms
```

Implemented selected system/library/adapters/ollama.py against Q-04/08/09
and actual KE reference a1b0b9b588235dc1eb3963c0cb2c66f57cf749bc:
adapters/ollama.py, core/q.py, core/model_manager.py and its tests.
LocalHTTP uses CP standard library, explicit IPv4 loopback and port,
fixed GET/POST routes, no proxy, redirect, remote host or download.
Ollama supports selected non-streaming structured /api/generate or
/api/chat with native schema, separate trusted system instruction and
TEXT/DEFINITION data, explicit num_ctx/num_predict and think. No chat
history, tools, fallback, reasoning projection or automatic model
residency action. view_thinking is not a provider request field.
Streaming is rejected, not silently disabled.

Installed inventory /api/tags is separate from runtime /api/ps.
Exact model name and normalized digest are checked before/after
inference through existing Worker. Remote/cloud records excluded.
Installed duplicate name with differing digest is rejected; old
resident digest is kept separate. Unavailable runtime data remains
unknown, not zero. VRAM is provider-reported telemetry, not free VRAM
measurement. Inventory is a trusted adapter interface, not yet an
AC-filtered user-facing CS catalog.

Request correlation is the local synchronous call identity, not a
native Ollama wire request ID; returned digest reflects selected pin
plus live tags checks, not cryptographic proof of actual model execution.
Response must be completed and match exact model; truncation and
unexpected tool calls in chat rejected. Limits: request 4 MiB,
transport reply 16 MiB, structured result 4 MiB, inventory timeout
default 10 seconds. Deadline checks and socket timeouts are best effort
at transport boundaries, not a guaranteed wall-clock interruption or
proof of server-side cancellation. No active timeout/cancellation
protocol implemented; provider remains synchronous in scheduler step.
Physical local-only inference also depends on trusted daemon configuration
(e.g. disabling cloud delegation). No remote inference grant from
profile or installed model visibility.

Five native cases added under ollama, including actual selected
BOOT/AC/CS QC path with scripted transport and pin drift rejection.
Expected inventory 154. No assistant-side tests, live daemon/GPU test,
or canonical lock claim. Existing Q-free builds unchanged; no new
external dependencies. Next: OpenAI adapter, native System1 adapter,
#T registry and AC-filtered inventory projection. Model unchanged.


## Shared OpenAI-compatible protocol — 2026-12-05

Owner directed protocol-oriented adapter architecture: Ollama and OpenAI
share the same compatible inference protocol implementation; native
Ollama remains available for inventory, residency, digest checks and
native-only capabilities. No automatic fallback between protocols.

Added system/library/adapters/openai_compatible.py with explicit selected
provider and transport bindings. Fixed /v1/chat/completions and /v1/models,
local credential-free IPv4 loopback or remote verified HTTPS with named
environment secret and explicit remote_enabled profile. No SDK, redirects,
proxy, download or retries. Local pin uses existing native inventory;
remote model availability is checked by exact ID with unknown digest.
Strict structured response uses a wire-only object envelope preserving
the original typed value. Separate system instruction and TEXT/DEFINITION.
Reject incomplete responses, refusals, tools, wrong identity, malformed
JSON and budget telemetry violations. Explicit max_tokens versus
max_completion_tokens capability, context capacity and reasoning-effort
mapping; no silent substitution. Context capacity must match selected
profile and is not a request-time num_ctx setting. Usage validation is
post-inference, not proof of actual context configuration. Streaming and
full provider-specific schema/feature parity remain open. No remote
request was executed. Wire envelope and selected capability ABI UNLOCKED.

Five new native cases (compatible). Expected inventory 159 = 149 verified
+ 5 pending native Ollama + 5 compatible. Live Ollama available on owner
host per owner statement; actual inference result still not supplied.
Prior attempted live probe tree was not committed; consolidated live
probe delivered with this work package. No assistant-side tests.

### Updated execution worklist

1. Shared compatible protocol and native Ollama inventory: published
   candidate; native and live owner acceptance pending.
2. Native System1 adapter: preserve actual KE /v1/systemone protocol,
   stable definition IDs, native scores and bounded batching.
3. #T registry: exact declarative tool mapping to CS, independent AC
   exposure and execution checks, no grants from descriptor presence.
4. AC-filtered model catalog: installed/resident/editor/infer distinction.
5. Generic classifier and evidence review contracts: typed separate
   input/output ports, allowed IDs, anchor validation, no automatic feedback.
6. Q/QT selected chat/tool runtime and bounded worker concurrency:
   actual completion/cancellation, no alternate scheduler or dispatcher.
7. KE integration: explicit production authority providers, selected
   local model pins, native/live tests, then canonical validation.
Foundation live PostgreSQL, IAM/TLS and production provisioning gates
remain open. Main and canonical Model unchanged.


## Verified compatible protocol baseline; native System1 — 2026-12-05

Owner target output for runtime commit `645cbea4bd3d5eca4de08221cc901773359e852b`:
```
TOTAL 159 | OK 159 | ERROR 0 | 55.272 ms
```
Confirms native Ollama and shared OpenAI-compatible regression cases.
Live inference remains unverified.

Implemented system/library/adapters/system1.py against Q-05/06 and
pinned KE a1b0b9b588235dc1eb3963c0cb2c66f57cf749bc core/system1.py,
core/coarse.py, core/list_definitions.py and tests/test_system1.py.
Native /v1/systemone noul protocol reuses the existing loopback
transport; no generative fallback or model-name heuristic. Preserves
KE definition shape, stable IDs, native numeric scores, threshold
and zero/one/many selected results. Bounded batches (max 12 questions,
3200 question bytes), 1600-character state, max 256 definition items.
Reject oversized input rather than silently truncate. The owning
consumer handles longer text excerpt coverage. Role digest explicitly
selected; native compiler defines wire instructions rather than
interpreting the generative system prompt. Output remains subject to
the selected role schema and existing domain validation before publication.

Worker supports trusted invoke_authorized hook, enabling live actor
checks between native batches without separate queue or scheduler.
Each batch checks authority and model pin before/after; failure yields
no partial publication. Existing CS/AC and typed result lifecycle
retained. Native endpoint does not supply cryptographic request/model
attestation; local call correlation and installed pins remain the
verification boundary. Threshold/batch and role binding are trusted
configuration, not model output. No automatic keep_alive override.
No raw provider trace in canonical results.

Five native cases added under system1, including actual selected
QC service with scripted native transport, stable IDs, order/batch
mapping, invalid scores, authority/pin/deadline and partial-result
rejection. Expected inventory 164. No assistant-side tests, live
System1 quality/discrimination or model compatibility claim.
The configured role output schema must admit the actual definition IDs;
generic classifier port projection and dynamic definition-aware schema
binding remain separate work. Token/context settings are not native
System1 wire parameters. Candidate ABI and bounds UNLOCKED.

Updated worklist: native System1 candidate published; next #T registry,
then AC-filtered inventory, generic classifier/evidence review,
Q/QT and concurrent execution, KE integration. Existing live Foundation
and inference acceptance gates remain open. Canonical Model unchanged.

## Core Module source relocation — 2026-12-05

Owner requested one source root system/cm/. Moved 13 Python files from system/{accesscore,iam,dwh,q}/ to system/cm/{accesscore,iam,dwh,q}/; all current Python sources and tests inspected for old qualified paths and updated where needed. No compatibility copies, behavioral changes or new tests. HardCore, BOOT, shared System Lib and adapter/command composition paths unchanged. Earlier entries record historical paths. This is physical grouping, not a dependency-class validation or permission change. The optional structured STATE implementation is not extracted in this pass. Expected suite remains 164 (159 verified; System1 five pending). Run test all on owner target after pull. Next #T registry.

## HardCore source relocation — 2026-12-05

Owner requested system/hc/ as the shared HardCore source root. Moved all eight Python files belonging to CS, STATE, INPUT, TER and EXPOSE from direct system/ subdirectories to system/hc/. Updated qualified imports and source path references in current Python sources and tests. No compatibility copies or behavioral changes. BOOT, config, scheduler, System Lib and CM layout unchanged. Canonical Model unchanged. Expected native inventory remains 164 (159 verified; System1 and layout migrations pending owner regression). Next #T registry.


## #T initial read-only tool registry — 2026-12-05

Owner verified 164/164, 60.617 ms at f54746b4d402a42a3f7ee302352c253152e88e83. Shared schema
implementation moved from Q into system/lib/structured.py. Initial
physical #T loader in system/lib/tools.py, selected dispatch gate in
system/library/tool_dispatch.py. Source authority: historical locked
#T contract blob b3c9bfbe7711eb5dd010d705f62e4c8dff718cf9 and T-01/T-02.
Registry supports exact path-derived IDs, system namespace, branch
locks, closed schemas and fixed CS tokens plus one final JSON value.
No arbitrary CS string supplied by the model. Trusted composition pins
the whole descriptor; explicit selection is not authorization. Actual
restricted CS dispatch rechecks originating actor, command, tool execute
and fixed resource read permissions. Output validation, redaction hook,
volatile rate limit, synchronous elapsed deadline, audit hook and dry-run.
No model/tool loop or public registry command added. Only read-only
descriptor subset enabled. Mutation, confirmations, provider tool-call
encoding, active cancellation and complete historical contract coverage
remain open. Four new tests; expected total 168. No assistant-side test run.
Next: AC-filtered model catalog, classifier, evidence review, Q/QT.


## Verified #T baseline; AC-filtered local model catalog — 2026-12-05

Owner target output for runtime commit `6b668e2e5e5f1b626b7f37c64a2c33e3baaf09fe`:
```
TOTAL 168 | OK 168 | ERROR 0 | 66.689 ms
```
Confirms #T initial read-only registry and dispatch gate plus shared
schema-library relocation.

Q-08 increment: system/cm/q/catalog.py and optional selected QCService
catalog binding. Source reference KE a1b0b9b588235dc1eb3963c0cb2c66f57cf749bc
core/model_manager.py and existing AIGMos Ollama inventory. Catalog
consumes independently selected trusted local inventory callbacks,
including native inventory with a compatible inference provider.
No query for a provider whose inventory read permission is denied.
Provider read permission and each exact model identity read permission
are independently checked; only visible rows are returned.
infer_allowed is the AC inference decision for that identity, NOT
proof of runnable alias, selected profile, provider capability, pin
validity or an inference admission. Installed and resident are separate
facts, including old resident digest. Unknown telemetry stays null.
Malformed/failed inventory yields inventory_available false without
backend error details. No global counts/VRAM aggregate leakage, model
loading, download, unload, inference, fallback or profile mutation.

Selected read-only CS command q.models (no arguments) through the
existing BOOT/AC/CS service. No Q-free hook or mandatory new dependency.
Trusted resource resolver must map inventory provider and exact
provider/model/digest to canonical resource identities, consistently
with existing inference admission; this package does not invent
production policy or grant permissions. Current identity is verified
before and after projection. Visibility uses read and inference
uses infer; no separate editor grant action added. No remote inventory
queries in this increment. Remote catalog, UI integration, production
resource declarations and independent runtime pin validation remain
open. ABI, field names and resource action mapping UNLOCKED.

Four native cases (model_catalog): permissions, unknown/malformed
inventory, actual native adapter with scripted transport, selected
BOOT/AC/CS integration and revocation. Expected total 172. No tests
executed by assistant. No live daemon acceptance claim.

### Updated execution worklist

- Verified native baseline: foundation, HC/CM layout, alias queue,
  profiles/roles, QC worker, typed validation, CS/AC, Runner completion,
  Ollama/compatible/System1, initial #T read-only registry/dispatch.
- Published candidate: AC-filtered local model catalog.
- Next: generic classifier contract (Q-06), then evidence review (Q-07).
- Open: Q/QT actual chat/tool loops, broader #T policy, concurrent
  backend execution, cancellation, live inference, KE integration,
  production authority, live PostgreSQL/IAM/TLS and canonical validation.
Main and canonical Model unchanged.


## Verified Model Catalog baseline; generic classifier contract — 2026-12-05

Owner target output for runtime commit `e8b432ec99585bd9add7fa08cd314f5ef1cfb916`:
```
TOTAL 172 | OK 172 | ERROR 0 | 67.341 ms
```

Q-06 increment: shared inert definition normalization in
system/lib/classification.py, extracted from existing System1 and
KE list_definitions. system/cm/q/classifier.py binds an exact role
and digest and selected decisions/native_scores protocol to a QC alias.
No model/role selection from input ports. TEXT and DEFINITION remain
separate. Existing Worker optionally selects trusted task bindings
by alias, normalizes inputs, verifies the pinned role schema, validates
raw provider output, applies the existing domain validator and projects
the result before the original live AC/CS publication. No separate
classifier inference engine or scheduler.

Generative decisions require exactly one typed boolean per definition ID.
Native scores require exact ID coverage, finite scores in [0,1], pinned
threshold and consistent accepted IDs. No duplicate/unknown/missing IDs.
All successful results project ACCEPTED and REJECTED lists in definition
order, with raw native score or null for a generative boolean decision;
ERROR is null. A failed correlated completion projects ERROR only,
with ACCEPTED/REJECTED null. Pending is not a result. Technical failures
do not write the target or route as negative classifications. Trusted
consumer uses completion_ports on its own PendingOutcome; no stale
STATE reads. This is a logical port envelope, not separate graphical
node routing or three independently writable state targets.

Role schemas, protocol binding and port ABI are UNLOCKED. Native scores
use a dynamic ID map verified by domain validation; strict generative
wire uses the closed decisions schema. No inferred generative scores.
Input normalization is provider-neutral; native System1 still enforces
its narrower transport bounds. Longer source coverage belongs to the
consumer. No automatic retries, profile selection, link writes or
list revisions. Production task composition and live provider acceptance
remain open.

Four native cases (classifier): decision coverage, native score validation,
actual selected QC completion and error isolation, native System1 QC
projection. Expected total 176. No assistant-side tests executed.

Next: evidence-grounded review (Q-07), Q/QT actual tool/chat loops,
concurrent backend execution, KE integration and live acceptance.
Main and canonical Model unchanged.


## Verified classifier baseline; evidence-grounded review — 2026-12-05

Owner target output for runtime commit `d6bb3543cf4857d21d722deca690931c500c7a0a`:
```
TOTAL 176 | OK 176 | ERROR 0 | 69.522 ms
```

Q-07 increment: system/cm/q/review.py and selected system role
system/library/roles/evidence_review.role. Based on pinned KE
a1b0b9b588235dc1eb3963c0cb2c66f57cf749bc core/review.py and
tests/test_review.py. Existing QC task binding, provider, queue,
role pin, schema, live AC and CS publication retained. TEXT carries
the exact evidence text; DEFINITION carries candidate and source
address. ACCEPT/REJECT/UNRESOLVED/NEW_PROPOSAL are distinct semantic
decisions. Non-unresolved answers require a unique exact nonempty
substring. Offsets are Unicode code-point offsets relative to the
supplied TEXT; address is supplied evidence metadata, not model
output. Anchor verification is not proof of interpretation or
independent verification that the source address contains that text.
Unresolved has no quote or proposal. Only NEW_PROPOSAL carries a
nonempty name and definition. No identity discovery or tool calls.

Review requires a trusted explicitly selected volatile-target
predicate before inference and again at projection. Dollar syntax
alone does not guarantee RAM storage. Worker now passes its original
target to task preparation and rejects target substitution. Actual
installation must bind the predicate to the resolved MEM capability;
the native fixture explicitly uses MEM. Existing AC still decides
write permission. Feedback is an inert proposed append-only list
revision; revalidates the original evidence/plan and projected
anchor, rejects duplicate name/ID and invalid revision, and does
not mutate the base list or perform persistence. Operator approval,
live revision compare and write authorization remain separate.
No claim of authenticity from the proposal's authority label.

Four native cases (review): all decisions, malformed/ambiguous
evidence, feedback and actual selected QC completion including
invalid quote, denied target and revoked actor. Expected total 180.
No assistant-side tests executed. Review ABI, bounds (2400 characters
TEXT, 500 quote, 256 name, 1600 definition) and role package UNLOCKED.
Live model quality and production source/volatile-target bindings
remain open.

Updated worklist: generic classifier verified; review candidate
published; next Q/QT actual chat/tool runtime, bounded concurrent
backend execution, cancellation, KE integration and live acceptance.
Main and canonical Model unchanged.


## Review fixture correction — 2026-12-05

Owner reported REVIEW.qc_review: Error ('AC_DENIED', 'QC execution rejected')
at system/lib/contracts/errors.py:77 for commit `801810d7d4e03331d3a334896eae49407da30708`. Source inspection:
the shared test fixture granted read only to #ROLES:review.role, but the
new Review test selects #ROLES:system:evidence_review.role. QC's exact live
role-read authorization correctly denies that mismatch before inference.
Corrected test composition to explicitly select the exact role resource
grant for principal a. Existing fixture default remains unchanged.
Added a missing-role-grant negative scenario to REVIEW.qc_review, asserting
AC_DENIED, zero provider calls and unchanged target. Revocation continues
to assert AC_DENIED. No runtime, AC policy semantics, production grants,
or canonical Model changes. No additional test case count; expected 180,
last confirmed complete baseline 176. Owner rerun pending; no assistant-side
execution. Q/QT remains next after clean baseline.


## Verified review baseline; selected stateful Q chat — 2026-12-05

Owner target output for runtime commit `51b8a8963b843fc310b2528db2cb59cba478dc8e`:
```
TOTAL 180 | OK 180 | ERROR 0 | 76.918 ms
```

Q/QT first increment: explicitly selected Q chat binding on the existing
AliasQueue, Worker, QCService and BOOT/AC/CS completion lifecycle.
Reference AIGMos 1.8 commit 20383e681dd49f3be33070dba41bbcdc4034ef63,
system/cs/commands/q.py, system/lib/q/session.py, state.py, worker.py
and docs/contracts/q_ownership_boundary_v1.md. Historical locked
Q/QC/QT queue contracts retain nonpreemptive Q priority.

Selected q[.alias] <root> <prompt> supports explicit dollar Q roots,
with the existing :ch history shape (numbered prompt/response/done).
Trusted composition supplies unique root and pinned plain chat role.
History must already be initialized by the owner; no implicit missing
history reset, no partial turns or reasoning metadata. Whole-symbol
prompt resolution occurs at dequeue. Reads and one completed history
publication use existing guarded CS with the original actor. Pin,
authority, deadline and unchanged-history checks precede publication.
The comparison is not a transactional CAS against external writers;
exclusive ownership of chat storage is a production composition
requirement. Completion carries chat symbol/key/message. No renderer
or layout ownership added. QC remains stateless.

The selected OpenAI-compatible protocol adapter now implements plain
non-streaming chat with the same endpoint, pin selection and budget
policy. No tool definitions, structured QC format, tool calls or
reasoning traces in the plain chat result. Unknown/unsupported response
or profile fails closed. Native Ollama chat/generate QC unchanged.
Streaming, live overlay, full role/sampler/inline prompt compatibility,
native chat capability, QT tool rounds and cross-alias concurrency
remain open. Q command/target ABI UNLOCKED. No claim of complete
historical Q ownership conformance or live provider acceptance.

Three native cases (chat): actual selected chat turns and guarded
history, failure/revocation/pin isolation, malformed history.
Expected total 183; no assistant-side tests executed.

Next: QT bounded tool-call loop on shared worker, explicit selected
tool exposure, then concurrent backend execution and cancellation.
KE integration, live acceptance and canonical validation remain open.
Main and canonical Model unchanged.


## Verified Q baseline; bounded QT tool loop — 2026-12-05

Owner target output for runtime commit `0ff51c6ca590d251732618feb37f857aaa377c30`:
```
TOTAL 183 | OK 183 | ERROR 0 | 80.666 ms
```

Selected QT command qt[.alias] <output> <prompt> uses the existing
queue, worker, deferred actor, role pin and CS publication. Historical
queue contracts 78ebf18df00796c00c6c0de8dfe5f12ac5341b60 and
3fcb43b6e3a52faf0d07a71eae1cf369aec30fdf supply the shared queue and
three-round default. The initial stateless QT grammar is UNLOCKED.
Trusted per-alias ToolTask selects exact relevant leaves intersected
with the pinned role references and live ToolDispatch authorization.
No tool definitions if none are selected/authorized. No model-selected
grants. Wire names map deterministically to selected registry leaves.
One tool call per round, maximum three, then final completion without
new tool exposure. Each round checks live actor/role/model/target
authority, model pin, deadline and cumulative completion token budget.
Tool authority changes during a run fail closed. Existing restricted
CS dispatch validates arguments, command effects and resource access,
returns typed inert result. No tool call directly executes model text.
Tool result is provided to the model as data. Only final text is
published to the selected target. No chat history or reasoning trace
is stored by QT. No retry/fallback, new scheduler or dependencies.

Compatible adapter supports nonstreaming single function call turns,
strict correlation and argument JSON decode; no SDK. Three native
cases (qt): actual CS round trip, empty selection/role restriction,
unknown tool/argument/revocation/round limit/duplicate/budget rejection.
Expected total 186, owner execution pending. No live model claims.

Remaining: tool loops for Q and QC as explicitly selected capabilities,
multi-call/provider parity, effectful tools and confirmation policy,
concurrent backend execution, active cancellation, streaming/live
overlay, KE integration, live acceptance and canonical validation.
Main and canonical Model unchanged.


## Verified QT baseline; shared Q/QC/QT tool loop — 2026-12-05

Owner target output for runtime commit `1e92d70085e3fc4a90116f8247ec9cfd36a52447`:
```
TOTAL 186 | OK 186 | ERROR 0 | 92.615 ms
```

The existing ToolTask loop now supports selected Q and QC bindings as
well as QT. Explicit per-alias chat_tools/qc_tools configuration, exact
role pin and role tool selection; no implicit enablement from descriptor
presence. Q supplies completed conversation history and publishes only
the final turn through the existing guarded chat commit. QC supplies
separate TEXT/DEFINITION data in its user payload, retains the pinned
output schema, typed validation, domain validation, task projection
and final CS publication. Tool history is transient for all families.
The compatible protocol maps structured final values through the same
strict object envelope used by QC. No duplicated tool loop or dispatcher.
All original authorization, model pin, deadline and completion token
checks remain. Non-tool Q/QC and native System1 paths unchanged.
Three new native cases: Q history, QC typed output, revocation isolation.
Expected total 189. No assistant-side execution.

The selected compatible provider must support simultaneous tool
definitions and structured response constraints for QC. No live
provider validation or automatic fallback. Initial read-only,
nonstreaming, one-call-per-round restriction retained. Configuration
ABI remains UNLOCKED. Next: bounded concurrent backend execution,
active cancellation, streaming/live overlay, KE integration, live
acceptance and canonical validation. Main and canonical Model unchanged.


## Verified shared tool baseline; bounded provider concurrency — 2026-12-05

Owner target output for runtime commit `771fa74ed06d6b7ffb7a875ca3f2d1e6cba02213`:
```
TOTAL 189 | OK 189 | ERROR 0 | 99.099 ms
```

Shared worker and tool loop now suspend at trusted provider operations.
System1 batching uses the same provider-operation flow. Synchronous
execution remains the default and drives the identical flow.
Explicit parallelism=1..32 selects the CP standard-library executor.
Existing scheduler remains the sole owner of queue, actor authorization,
tool dispatch, result validation and STATE publication. Only provider
callables and detached arguments enter the pool. No HC threading change.
Backend groups can combine providers sharing physical resources; group
capacity defaults to one active job and is explicitly configurable.
One active job per alias, global bounded slots, backend slots held for
whole job. Trusted provider implementations must support the configured
concurrency and terminate within their transport bounds. No guarantee
of actual hardware parallelism or provider-side cancellation.

Close stops submission, drains current provider operations, closes
suspended flows without publication, and cancels outstanding queue
entries. Active individual cancellation remains open; waiting
cancellation remains unchanged. No forced thread termination.
Legacy authorized callbacks without suspendable flow are rejected
in concurrent mode. Configuration ABI UNLOCKED.
Four native cases: parallel aliases, backend limit/revocation, shutdown
discard, tool dispatch owner. Expected 193. No assistant-side test run.
Next: individual active cancellation and late-response isolation,
streaming/live overlay, KE integration, live acceptance and canonical
validation. Main and canonical Model unchanged.


## Verified concurrent baseline; active cancellation and late-response fence — 2026-12-05

Owner target output for runtime commit `fd522f407d987cd1262b67e5a1670b7e8f581e0e`:
```
TOTAL 193 | OK 193 | ERROR 0 | 292.478 ms
```

Active cancellation in the selected concurrent Q service now fences
the suspended owner flow immediately. The current provider future is
cancelled if not started; otherwise the local operation drains and its
reply is discarded without resuming the flow. Alias, group and global
capacity remain occupied until drain. Cancellation can also discard
an already completed future before owner publication. No provider-side
abort, remote rollback or forced thread termination is claimed.
Previously executed read-only tools are not undone.

Private PendingOutcome cancellation retains the host/Runner capability
even after actor revocation. An explicitly registered qc.cancel command
requires normal CS execution authorization and current owner identity;
it returns cancelling or cancelled, not a claim of remote termination.
Only terminal drain produces Q_CANCELLED and releases capacity. Waiting
cancellation remains immediate. Terminal requests cannot be cancelled
again. Synchronous execution remains non-interruptible during a provider
call. No HC modifications.

Four native cases (cancel): active drain and group capacity, completed
future fencing, Runner stop during inference, late tool request isolation.
Expected total 197. Owner execution pending; no assistant-side tests.
Cancellation command name and receipt ABI are UNLOCKED.
Next: streaming/live overlay, KE integration, live acceptance and
canonical validation. Main and canonical Model unchanged.


## Verified cancellation baseline; streaming / live overlay — 2026-12-05

Owner target output for runtime commit `bdb0190ed039805f8fe1069df967c01fddf6f3db`:
```
TOTAL 197 | OK 197 | ERROR 0 | 416.741 ms
```

Selected plain Q streaming on the shared compatible protocol and
concurrent worker. Bounded SSE parsing, exact stream identity,
terminal stop/usage/[DONE] validation, transient response and optional
thinking mailbox. Thinking visibility requires both think and
view_thinking. No durable reasoning or partial chat turns. Provider
threads append only to the bounded mailbox; the existing owner flow
validates and publishes the completed chat through guarded CS. The
read-only q.live command is owner-scoped and rechecks live authority.
Cancellation immediately drops the mailbox and fences late publication.
No renderer implementation, streaming tools, QC/QT streaming, or live
provider validation in this increment. Strict SSE subset requires
usage telemetry; provider compatibility is not assumed. ABI UNLOCKED.
Four new native cases, expected total 201. Owner execution pending;
no assistant-side tests.

## Scope correction — explicit owner decision, 2026-12-05

KnowledgeEngine integration is outside this project's implementation
scope. This supersedes every earlier worklist item proposing KE
integration. KE requirements and existing implementation references
are input evidence for general AIGMos capabilities only. No KE
repository changes, KE-specific runtime bindings, migration,
consumer-side integration or KE deployment are part of this work.
AIGMos remains independently usable and consumer-neutral.

### Remaining AIGMos worklist

- Validate the streaming increment with the native suite.
- Review remaining AIGMos Q/role/tool contract coverage and explicitly
  selected provider capabilities; close gaps or document unsupported
  variants without introducing application-specific logic.
- Validate standalone AIGMos live provider and foundation interfaces
  (local inference, PostgreSQL, IAM/TLS as selected).
- Complete standalone configuration/composition and documentation.
- Canonical validation and dependency/build boundary verification.

Main and canonical Model unchanged. No KE repository modifications.


## Verified streaming baseline; standalone selected Q composition — 2026-12-05

Owner target output for runtime commit `7f3b668f0482dee2e043f833bc977b13174aed43`:
```
TOTAL 201 | OK 201 | ERROR 0 | 497.216 ms
```

Q-owned SelectedQ composes the existing QCService, Boot and protected
CP foundation with explicitly selected command families. QCInputs binds
each selected QC alias to an exact pinned role and a DEFINITION STATE
reference. TEXT and DEFINITION are read through original actor CS
at dequeue, never treated as authority or configuration. No application
binding. The existing generic compiler interface remains available.

Selected configuration preflight validates alias presence, role pin,
structured schema, selected task/role compatibility, distinct chat
targets, provider method availability, explicit tool selection and
supported streaming combinations. Unsupported variants fail BOOT
before provider inference. Method availability is not live capability
attestation. No model selection, secret provisioning, authorization
grant, connection, retry or fallback is created by preflight.
Only explicitly selected QC aliases register commands in SelectedQ.
Direct QCService retains its all-alias default for existing callers.
Reserved command suffix collisions fail closed. Model authorization
now passes exactly provider/model/digest to the canonical resource
resolver, the same shape as the local catalog. This UNLOCKED callback
ABI adjustment must be reflected in any deployment resolver.

New development/Q_STANDALONE.md documents deployment composition and
remaining unsupported variants. config.q.json.example is local-only;
add other profiles and selected providers explicitly when required.
Four native cases on actual foundation_cp.build, private SQLite
IAM/AC, file config/role registry, selected Q and guarded STATE:
Q_COMPOSITION.boot, denied_definition, config, selection. Q-free boot
without Q configuration is covered; physical code pruning is not.
Expected total 205. No assistant-side tests executed.

Next: standalone live acceptance and exact dependency/build and
contract coverage audit, followed by canonical validation. No KE
integration. Main and canonical Model unchanged.


## Verified standalone composition; owner live acceptance harness — 2026-12-05

Owner target output for runtime commit `a1535ba7503e6c31a9c687690266fd049870e3a8`:
```
TOTAL 205 | OK 205 | ERROR 0 | 549.757 ms
```

Added tests/q_runtime_live.py, an opt-in isolated local Ollama acceptance
probe running the actual SelectedQ/protected CP foundation, private
SQLite IAM/AC, scheduler, queue, provider and guarded CS publication.
Explicit installed model name and digest required. Modes generate/chat
(native structured QC), compatible (structured QC), q (plain compatible
chat), stream (plain compatible SSE). Synthetic data only, temporary
installation, no remote access, model downloads, application bindings,
or retries. Test fixture only provisions the isolated policy. Denied
admission and cross-user status checks included. Streaming observation
is opportunistic; absence of a sampled partial frame is not proof of
nonstreaming. No claim of live model acceptance without owner evidence.
One native scripted harness regression, expected 206. No assistant-side
tests. Existing foundation probes remain opt-in with explicit independent
test resources; no KE integration.

Next: owner live result and dependency/build boundary audit. Full
contract coverage, physical pruning and canonical validation remain
open. Main and canonical Model unchanged.

## Verified native baseline; foundation restoration scope — 2026-12-05

Owner target output for runtime commit `8276991d6023f588fe737d2f68d33955ddbdbc04`:

```
TOTAL 206 | OK 206 | ERROR 0 | 623.753 ms
```

This verifies the native suite, including the scripted live harness, not
actual live providers, PostgreSQL, IAM/TLS, MicroPython hardware or CW.
Owner scope: preserve existing Q/QC/QT mechanisms; all further Q-system
development follows KE use cases in a separate workstream. No Q-specific
implementation changes or KE integration in this foundation increment.
The active foundation worklist is now development/FOUNDATION_19.md.
Earlier Q completion/integration priorities are superseded for this scope.

Recovered the unpublished local system-tree snapshot/build increment.
Added eight native build cases: pinned header dialects; declaration
errors; closure/cycles/forbidden routes; imports/target constraints;
snapshot inventory; selected actual source closure; isolated artifact
BOOT; emission rejection. Test-only explicit minimal ownership and
interface selection. No assistant-side test execution; expected 214.
This is ordinary-source whole-owner selection only, not complete source
snapshot compliance, CodeMarkup pruning, runnable installation generation
or device validation. The CP-hosted MP selection test uses explicit MEM,
not persistent FILE or real MicroPython. Main and canonical Model unchanged.
