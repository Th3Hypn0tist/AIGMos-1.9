# AIGMos 1.9 — session handover 2026-12-04

## 0. Read this first

**Immediate objective: deliver a usable AIGMos 1.9 CPython development runtime ASAP, so KnowledgeEngine (KE) can develop Q/QC and associated AI functionality against it.** This is an implementation task, not a new architecture design exercise. The documentation already exists across the repositories and the supplied runtime source. Search it before declaring a specification gap. Reuse working source; implement missing mechanisms; run tests; produce the next versioned build. Do not repeatedly stop at documentation updates.

Status: **UNLOCKED**. Latest executable archive is **0.1.2**, not a completed KE integration. Subsequent owner corrections below are recorded in the repository worklist but have not yet been implemented in that archive.

## 1. Sources and repository state

| Source | Reference / purpose |
|---|---|
| `Th3Hypn0tist/AIGMos-1.9` | Main baseline `c8fcff4b5be6f589c4b08b28178b5622d95f7a32`, Model 0.6.4 |
| `dev/q-qc-runtime` | Development branch; latest confirmed worklist commit `a12e4b49b9ea9ba94ab29103da648706d76ff558` |
| `development/Q_QC_RUNTIME.md` | Updated implementation worklist; blob `2836c0a05aea39b33659f987460f04c47d79c3f9` |
| `Model/model.cw` | Canonical 1.9 model entry point; 98 shards plus root, unlocked |
| `Th3Hypn0tist/AIGMos_docs` | Existing detailed architecture, runtime, REST, IAM, AC, DWH and module contracts. Search here when 1.9 shards summarize behavior. |
| `Th3Hypn0tist/AIGMos` | Earlier inspected reference `20383e681dd49f3be33070dba41bbcdc4034ef63`; not verified as exact 1.8 source revision |
| `Th3Hypn0tist/KnownledgeEngine` | KE requirements baseline `a1b0b9b588235dc1eb3963c0cb2c66f57cf749bc` (repository spelling is intentional) |
| `Th3Hypn0tist/IAM` | PHP light implementation, `DEPLOY.md`, `php-light/README.md` |
| `Th3Hypn0tist/AccessCore` | Reference `605a6c002e55cc0401138bd584ff54e182bcfdfd`, `Contracts/01-decision-contract.json` |
| `Th3Hypn0tist/DWH` | Existing DWH contracts and implementation; README establishes ownership |
| `Th3Hypn0tist/WebEngine` | Reference `5b65a61169cd2df1751abe91eab2cec9aef5c0aa`, `Contracts/07-actions-contract.json`, `Contracts/12-accesscore-preflight-contract.json` |

Pinned CW specification: `CW_CORE:1.6.0`, manifest `spec_sets/CW_CORE_v1.6.0.json`, Git blob `3b712798e8a21a15c4981119188f340a335334b7` (CCF 2.6.0 / NodeTypes 1.19.0 / Rulesets 4.4.0). Do not silently substitute the older project-attached CCF 2.4.2 / NodeTypes 1.15.1 / Rulesets 3.11.0. No official CW validation or immutable 1.9 release claim.

## 2. Files to bring into the next session

- `AIGMos-1.9-dev-0.1.2.zip` — actual latest runtime source archive; SHA-256 `3014e7dba9aee4fe459d36df65128d39e4d419d0053e99de5cf6b580d4bfbd27`.
- `AIGMos-1.9-foundation-0.1.2.md` — implementation and previous test report.
- `KE-AIGMos-requirements-v1.json` — full original consumer requirements v1.0.0, dated 2026-12-04; SHA-256 `95711b274bd235f252e247fdbc125ac5da49628bf4425a06429d33e37cba7a96`. Read it together with the later corrections in this handover, not as the only current specification.
- Original supplied `new(1).zip` remains historical migration source (SHA-256 `9c4d1a0223549f501eca64e3cc35b01d9cb00cabee2710ee608504f5df5145f9`). Not included in the handover bundle because 0.1.2 is the current pruned source and the original has local runtime/config artifacts.

## 3. Owner decisions — current, supersede conflicting earlier proposals

### Scope

- KE is a native AIGMos domain/Expose integration, not a second runtime. Do not finalize Q/QC before handing over the foundation.
- Joint development in KE: **Q/QC, Role Registry, #T Tool Registry, Ollama adapter, OpenAI adapter, System1 adapter**. Retain existing usable implementations; don't remove unfinished AI code merely because it's the development target. OpenAI adapter inclusion is mandatory for eventual KE composition, not optional; actual remote invocation is explicitly authorized, disabled by default, never automatic fallback. System1 is a new distinct native adapter.
- Focus the immediate runtime work on BOOT, HardCore, CS/STATE/TER, generic command/adapter extension registration, local IAM, AccessCore, mount registry, DWH, PostgreSQL and REST/Expose. Do not confuse initial foundation handover with eventual full KE acceptance.
- AIGMos itself has zero external dependencies; adapter integrations may have their own justified external dependencies. HardCore always MicroPython-compatible. CPython development target Linux/Debian 13. No parallel runtime or new command dialect.

### STATE and mounts

- **SQLite remains basic STATE on CPython, as previously.** KE's PostgreSQL storage is not the basic AIGMos STATE backend.
- **SQLite, MEM, FILE, PostgreSQL are all adapter modules.** STATE is the common mechanism. Provide one Mount Registry binding logical mount identities to configured adapter instances. Adapter Registry declares available modules; Mount Registry binds instances. Multiple mounts can use one adapter type with distinct configuration. No authority follows from a mount or adapter registration.
- Keep existing fixed standard mount identities, configurable adapter bindings, custom mounts, inactive unbound optional modules, whole-boot failure for missing active required binding/dependency, restart on mount changes (A19-058 / `Model/CTRCT/STORAGE/MOUNT_BINDINGS.cw`). Do not invent new standard namespace names based on examples.
- Actual 0.1.2 legacy `system/adapters/registry.py` already provides discovery, `create_adapter`, `build_state_request`, config `state.backend` (defaults to sqlite) and `state.routes` with `prefix`, `adapter`, `config`; standard legacy routes include `$MEM`, `#OSC`, `#REST`, `#UM`. `system/state/request.py` implements route registration and resolution. Reuse/reconcile these rather than introduce duplicate routing. `development_host.py` currently bypasses common boot routing and directly constructs MEM plus optional FILE; this is the specific correction needed. PostgreSQL transport is not yet a mounted adapter.
- Current CW `STATE_ACCESS.cw` / `HC_STATE.cw` still describe MEM default. This is a known mismatch with latest owner direction. Reconcile explicitly while UNLOCKED; don't silently change semantic source, and don't force SQLite into MicroPython builds.

### IAM and AccessCore

- **Local IAM in AIGMos, bound to aigm.fi/iam.** Not a direct cloud authentication request per command, not KE's own identity system. Local AccessCore is separate. Use existing `iam_parent` semantics, not an invented hierarchy or identity model.
- Rights belong to the **user**, not KE. KE registers its commands, Expose bindings and controllable resource/operation surface (e.g. actual `#KE` branches); it does not own or assign user rights. Registration is not authorization. IAM establishes identity; AccessCore evaluates `(subject, action, resource, context) -> allow | deny`. CS and actual protected operation enforce. DWH resolution is not an access grant. Check actual resolved target and action, including nested and asynchronous execution. No automatic authorization from IAM membership or management tier.
- Existing IAM model: optional parent, identity can originate at either endpoint, missing counterpart may materialize on first sync; configured identity mapping. `iam.update` propagates only public `#HOME` projection through parent chain; private profile data stays outside it. `iam_parent` does not inherit AC rights. `ac_parent` independent, optional, ancestor ceiling/veto only, cannot create missing grants. Local registration atomic with required local Identity and Portfolio records. Resource-specific reauth does not elevate global assurance; successful reauth rotates keys, final rejection invalidates active keys. See sources rather than reinvent these rules.
- Live IAM deployment documented as `https://aigm.fi/iam`; `iam.light 1.1` repo documents `/iam/api/login.php` and `/iam/api/me.php?domain=<domain>`, opaque revocable sessions. Actual local-to-live binding, KE domain registration and authentication integration unverified. Do not assume offline grant or invent a remote endpoint. Existing documented initial domains `iam` and `lmts` do not prove actual KE domain absent/present.

### HardCore and EXPOSE

- Exactly five mechanisms: INPUT, STATE, TER, CS, EXPOSE. Local CS is **not EXPOSE**, works independently of all transports. STATE is private; general operations through CS; INPUT only restricted write gateway, no general STATE read or CS execution. Preserve config-selected `$I` / `#I` and explicit native IO contracts.
- REST/HTTP selected for KE; OSC IN and OSC OUT excluded for now (OSC OUT is not EXPOSE). No need for Serial/Telnet/WebSocket for immediate build. Preserve source/contract for other compositions; physically prune exclusive dependencies. REST remains optional generally. Do not add KE-specific commands to HardCore.
- REST already specified in 1.9. `$` mode GET-only, no `#` dependency. `#` mode GET+POST, selected for KE. `GET /rest/<path>` -> `?REST:<path>` via restricted EXP/CS evaluation, read-only. `POST /rest/<path>` -> validated JSON written to deterministic `#REST:<path>` -> optional `?REST:<path>` response. POST response optional is explicit 1.9 divergence from older WEB_REST. Not dynamic route registrar, raw parser proxy, shell, arbitrary command selector or raw DB/STATE gateway. KE declares own bindings using existing mechanisms. Enforce request isolation and actual authorization. Existing REST implementation and tests are already present in ZIP; adapt them rather than reimplement from scratch.

## 4. Primary source contracts to open before implementation

### 1.9 CW model

- `Model/CTRCT/HARDCORE/HARDCORE_SET.cw` (A19-005)
- `Model/CTRCT/HARDCORE/INPUT_STATE_GATE.cw` (A19-006, A19-054)
- `Model/CTRCT/HARDCORE/STATE_ACCESS.cw` (A19-007), `Model/LOGIC/HC_STATE.cw`
- `Model/CTRCT/HARDCORE/TER_EXECUTION.cw` (A19-008)
- `Model/CTRCT/HARDCORE/CS_EXECUTION.cw` (A19-011)
- `Model/CTRCT/SECURITY/AC_CS_CHOKEPOINT.cw` (A19-012, A19-072), `AC_ACTIVATION_BOUNDARY.cw`, `AC_CONFIG_EXCEPTION.cw`
- `Model/CTRCT/HARDCORE/EXPOSE_BOUNDARY.cw` (A19-013), `EXPOSE_TRANSPORT_PRUNING.cw` (A19-015), `EXPOSE_OSC_OWNERSHIP.cw`
- `Model/CTRCT/CONFIG/ROOT_CONFIG.cw` (A19-016), `PROTECTED_CONFIG_ACCESS.cw` (CLEAN-005)
- `Model/CTRCT/STORAGE/MOUNT_BINDINGS.cw` (A19-058)
- `Model/CTRCT/REST/REST_GET.cw` (A19-032–033), `REST_MODES.cw` (A19-034–036), `REST_SECURITY_AND_SELECTION.cw` (A19-037–038)
- `Model/CTRCT/EXP/EXP_DEFINITION_SOURCE.cw` (A19-027), `EXP_EFFECT_BOUNDARY.cw` (A19-031)
- `Model/CTRCT/Q/OPTIONAL_Q_BOOT.cw` (CLEAN-006), `Model/CTRCT/BUILD/PRUNE_OPTIONAL_Q_AND_AC.cw` (CLEAN-008)
- `Model/CTRCT/CS/UNWRAPPED_CSO.cw` (CSO-02/03), `Model/CTRCT/ERROR/HARD_FAIL.cw` (ERROR-01/06)

### Detailed existing documentation (`Th3Hypn0tist/AIGMos_docs`)

| Path | Status / pinned blob from session |
|---|---|
| `canonical/json/interfaces/01_WEB_REST.json` | locked v1, `6fa16536dbb603677ee7ca8df7fccf1d2f9740fe` |
| `canonical/json/expose/02_Port_Editor_Contract.json` | locked 0.2.0, `2c9fea05fcb392aa67d1dcb580e2939ec2a819b1` |
| `canonical/json/runtime/io/00_Native_IO_Contracts.json` | locked, `2c0e632e7a803ff44a4873c1d950e7205286b4a1` |
| `canonical/json/universal/platform/05_IAM.json` | locked, `c1dbc69eb290ff6857e49d205a589e29b5ac6078` |
| `canonical/json/platform/access/00_IAM_AccessCore_Relation_Topology.json` | unlocked, `f631ffe729b7eb049e086ecb370588084bf85a7a` |
| `canonical/json/platform/00_IAM_AC_DWH_EXT_Master.json` | unlocked, `7cb604477854847c678b3b008f65563d49b2ef48` |
| `canonical/json/security/01_Capability_Permission_Model.json` | locked, `e4084f0ce2ea5b77ebbace1a158b169c551be090` |

Older locked documents are source evidence, not proof of locked 1.9 CW closure. Explicit 1.9 changes take precedence. `iam_parent` and `ac_parent` source contracts require compatible explicit Link Rulesets; check pinned CW resolution, don't substitute other link types. More detailed source contracts exist: search for exact semantic identity before asserting a gap.

### Other important runtime constraints

- BOOT uses root `config.json`, component-owned protected config. Q build requires valid `q.default`; Q-free build excludes Q code/config/validators/exclusive deps. General AC optional, this protected KE composition needs it; AC-free build excludes hook/code.
- CSo OK when no result; actual payload unwrapped. Internal tagged success/failure distinguishes literal OK/ERROR, null, false, zero, empty collections from real error. Actual ERROR fails originating execution, not automatically entire instance. No new grammar.
- TER Trigger `!` → Event `@` → Runner `%`; `&` ordered CS routine. One Runner. KE owns page-specific compilation, not a second scheduler.

## 5. Actual 0.1.2 source and known status

Prior report records 366 tests: 365 pass, 1 skip, 0 fail (0.1.1: 355 pass, 1 skip). This session's handover checked the archive and report exist and inspected the source paths below; **tests were not rerun in the handover turn**. No live PostgreSQL, IAM, model-service or official CW validation evidence.

- `development_host.py`: trusted headless CPython host; actual code uses direct `StateRequest(MemAdapter())`, optional FILE route, requires Q config, starts TER loops. No network listener, no real AC enforcement, no concurrent host calls guarantee. Not a production security boundary.
- `system/adapters/{registry,sqlite,mem,file}.py`, `system/state/{request,engine,api}.py`: existing STATE source. Typed presence vs null and explicit persistence error handling were added in 0.1.2. FILE atomic replacement tested previously, not general crash durability.
- `system/cs/parser.py`: existing synchronous typed handler support; `get <output> <symbol>` first supported command, missing distinct from null. Async completion and general CS contract not finished.
- `integrations/postgresql.py`: stdlib + external psql/libpq transport, registered functions, typed parameters, read-only/write transactions, injected authorization callback, timeout/redacted errors. Fixture-tested only; not a STATE adapter or a live CW integration. No raw SQL CS command. Reuse KE `persistence/store.py` and `persistence/specification.py` contracts and CW functions; avoid new schema or unrestricted queries.
- REST source: `system/runtime/rest.py` (`RESTInServer`), `system/inputs/rest.py` (`RESTInput`), `docs/specs/REST_AND_WEB.md`, `docs/contracts/symbols_WEB_REST.json`.
- REST tests already present: `tests/modules/test_native_rest_in.py`, `test_bootstrap_rest_dynamic_integration.py`, `test_rest_dynamic_data_consumer.py`, `test_rest_expression_resources.py`, `test_shopping_rest_payload_binding.py`; `tests/contracts/test_native_io_web_rest_gates.py`. Compare against 1.9 differences.
- New foundation tests: `tests/modules/test_foundation_012.py`.
- Run prior baseline using `python3 tests/run_tests.py`. See accompanying foundation report for headless smoke commands. Those commands describe 0.1.2's current behavior, not the corrected SQLite/mount design.
- Runtime archive has not been committed to the 1.9 development branch. Branch has worklist updates only. Don't assume code is in GitHub or tested after those decisions. Original 1.8 exact revision unresolved; full parity and full feature pruning not verified.

## 6. Next implementation round — proposed sequence, not new canonical requirements

1. Extract 0.1.2; run regression baseline. Inventory existing boot/storage/REST/EXP/authorization code against existing contracts. Resolve actual source mismatches, not imaginary design issues.
2. Implement common mount registry through existing adapter discovery and state routing. SQLite basic CPython STATE, MEM/FILE as adapters; remove headless special-case boot. Preserve configured mount validation, fixed identities, fail-closed boot, restart semantics. Test same adapter type multiple mounts, boundary-qualified route resolution, missing required mount, restart/reopen and no unintended writes. Use temporary local test state.
3. Implement/reuse local IAM + AccessCore generic registration/decision hooks and CS enforcement. No KE-specific rights or invented IAM remote endpoints. Test correct user identity, unknown/denied access, actual resource scope, nested/async enforcement. No trusted headless interface exposed over REST.
4. Wire DWH and PostgreSQL using existing adapter conventions and KE persistence contracts. Test live configured PostgreSQL separately; never silently reset databases or retry unknown write outcomes.
5. Bring existing REST/EXP code into 1.9 build and test `#` mode; preserve `$` mode dependency pruning. Test GET read-only, POST deterministic root, optional response, malformed input, request isolation, unauthorized resource actions. Keep OSC excluded from KE build.
6. Produce new versioned build and factual test report, preserving existing Q/QC development sources. Report what actually works and what remains. Do not label canonical model LOCKED merely because runtime tests pass.

Exact integration sequence may change if source dependencies demand it. Do not spend a round only rewriting the worklist unless a genuine contract conflict needs owner decision.

## 7. Eventual KE acceptance (separate from immediate foundation)

Full consumer requirements and acceptance tests are in the bundled JSON (47 requirements, 16 tests). Later owner corrections above override conflicting defaults. KE registers commands, Expose, resource scopes; user owns rights. Domain uses typed pages: one page is one ordered routine step; Schema and Flowchart types; internal deterministic calculation/comparison/logic tools are CS commands; no duplicate scheduler or authorization. `#T` physical JSON descriptors declare mapping/parameters, not grants; role registry exact `#ROLE` vs existing `#ROLES` still needs source reconciliation; output format belongs in system prompt/role. Native System1 adapter must preserve noul scores and stable definition IDs, bounded batches, no generative fallback. Existing KE `core/system1.py` and `core/coarse.py` are source references. Separate real Ollama, OpenAI and System1 provider tests are eventual integration gates, not immediate foundation gates. Keep KE PostgreSQL domain data separate, use read-only roles where required, migrate only after successful shared boundary acceptance.

## 8. Recorded decisions in Git

- `92e308289a6dc51ff84e57e80918b617dbe0f431` — foundation separate from joint KE AI development.
- `c4844d4f7087b17429078dfc970a4f35fbfadd61` — existing IAM deployment reference; later clarified local IAM.
- `5218353dc6aab841a600490702a39fb0b0c881dc` — KE domain registration.
- `81c055e537dfc6f609a3f3776ca580eac7f5eb95` — SQLite basic STATE, user rights.
- `f533e72f3163ecdf92029af6cbb26c6fae51ab74` — adapter modules and common mount registry.
- `2bc2e0c132ec43fc550c117cf9554d0808bf26f8` — OSC deferred, REST selected as integration transport.
- `5b59501a2f811c3425b9410da10de3663bff22a2` — local CS is not EXPOSE.
- `81d5edbad1e7a9cf790aee1a146390eb70c77555` — use existing 1.9 REST spec.
- `9f0c3ed11bd4ce5fd401414ad80e7c2a811f1839` — local IAM bound to aigm.fi.
- `a12e4b49b9ea9ba94ab29103da648706d76ff558` — existing detailed IAM/AccessCore source references.

**Next session instruction:** Start implementing from the actual archive and existing contracts. Keep source authority clear, disclose genuine blockers, and don't invent missing architecture just because a first search did not find it.
