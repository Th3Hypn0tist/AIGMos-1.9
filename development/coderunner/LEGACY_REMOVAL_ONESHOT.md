# Legacy removal — integrated OneShot worklist

Audit checkpoint: 05ee532959dff313144d9d3671060b334c011489. See [REGRESSION_DEPENDENCY_AUDIT.md](REGRESSION_DEPENDENCY_AUDIT.md) and [WORKLIST.md](WORKLIST.md). Owner requests implementation after audit; no autonomous tests. This is a staged worklist, not a claim that the audit is closed.

## Additional regression source evidence

The recursive coderunner tree contains 37 Python files under tests/system (catalog included), seven Python scripts/modules elsewhere under tests, and ten historical .tmpl fixtures. Reconcile against actual tree if it changes. Additional tracked tests under system/library/WebLayoutMONO are component tests; developer/tests contains manifest/error-log contract fixtures. Their scope must not be conflated with native Q runtime, nor assumed fully inspected.

| Path | Blob | Source dependency and disposition |
|---|---|---|
| tests/system/test_system1.py | a2c6b99e6121315acfd4a622849858f001c378bb | QC fixture + #ROLES:review.role; real CS/AC integration, native scoring, order/batches, invalid answers, pin/deadline/revocation. Preserve stateless structured QC and failure leaves output unchanged. |
| tests/coderunner_expose.py | 45d6f44430e6ee1a885911e3c98abb544b07349a | Imports development.coderunner.expose initialize/compose/authoring_chats etc.; accesses $Q:coder:routine:ch, prompt:ch, jeeves:ch on restart; migrate all to BOT and keep independent histories, auth REST, draft validation, restart persistence and review flows. This is an actual separate legacy consumer. |
| development/coderunner/expose.py | d52a3f029bceeb2486e366fe21eb34de2a69f925 | authoring_chats constructs $Q:coder:<kind> / :ch and static Chat; legacy flow flag also present (review scope separately); composition initializes protected policy and service. Must change with fixture, not merely main BOOT. |
| tests/coderunner_vertical.py | bff4e08b571a6e72430cba599e09593c14eaa493 | SelectedQ, Roles, Profiles; #CODERUNNER SQLite + #MCP:filesystem FILE; structured QC via TER and AC. Preserve stateless role, pin, event and runner authorization, restart publication, rejected output and read-only source. |
| tests/foundation_live.py | 4a395bf835693603c886dece0c10ca39bb081c2a | IAM HTTP, CW PostgreSQL and HTTPS REST live probes; no chat-specific target in inspected source. Preserve. |
| tests/ollama_live.py | 39faf1c9ebbbd1e5158ecca031d24ba64a361af1 | Direct adapter structured generate/chat/compatible with model digest and pin verification; preserve independent provider acceptance. |
| tests/psql_live.py | b12e56cfe81c880ea73eb586dfc197f3bd01e0fb | Direct PSQL adapter probe, no chat target. Preserve. |
| tests/q_runtime_live.py | 7009711b95b01f59fce01bae872a622ff1e60d39 | imports test_q_composition installation/resource/ROLE/CHAT, SelectedQ, Chat. Q command q $Q ping and reads $Q:ch incl stream mid-turn absence. Move Q fixture to BOT; preserve QC, provider and streaming checks. |
| tests/test_web_layout_projection.py | d4369dff93f79676517ccd0b89bfc6f947c2ac2c | ViewFrame and selected SITE resolver; layout order, derived tree, duplicate identities, bounded include and rejection of unsafe/cyclic paths. Preserve single hierarchy. |
| system/lib/build/local_profile.py | 227bfc778b8f528fd5f3f74e198b7a4226287f22 | Existing explicit source selection, includes tool_task.py; preserve shared owner, audit exact test source closure and dependency metadata when removing QT. |

Remaining source review: test_build.py middle sections, individual .tmpl source and external component tests/contract fixtures as relevant. No test execution.

## Source-verification gate
- Project-provided source JSON read locally: CCF 2.4.2 (locked) SHA-256 4fa11d24f7908deca63041cc8e69cfde57430f602f35d120218c0afc2e48a897; NodeTypes 1.15.1 SHA-256 7ec8d337674f01b41fe3534d008904c8842e55bf8e0912e4c8933a1a44c84696; Dependency Rules 3.11.0 SHA-256 6a8ccd8fc1a1272f864f6e6503feff6f1adde61e9a80401dca39f433a90fb6ec.
- Actual project CCF bootstrap prohibits retroactively substituting a later/current format for an artifact's declared format/version and immutable specification_ref. NodeTypes require explicit mandatory Link attachments, not inferred ordering or names. Dependency Rules explicitly prohibit inferring implementation or call relations from code proximity, filenames or naming; event_handler and function_call Links are canonical.
- Repository tree contains Model/model.cw, Model/ABS/CoreModules.cw, Model/CTRCT/Q/OPTIONAL_Q_BOOT.cw, Model/CTRCT/BUILD/SOURCE_DEPENDENCY_AUTHORITY.cw, state/ownership contracts and other ABS/CTRCT/LOGIC .cw sources. Actual entity/link inspection and resolution of pinned spec content remain open; the pinned spec versions must not be replaced with project copies. Do not claim conformance from version numbers, tests or prose.

## Ordered implementation (after audit closure)
- [x] A1 Finish test/build dependency audit and canonical Entity/Link plus pinned source content comparison. Record exact source references and discrepancies.
- [x] A2 QT replacement applicability: add a new explicit versioned active contract that excludes QT, records applicability and supersession of historical command surface, preserves shared queue/ownership/ordering/authorization/tool limit semantics; preserve historical locked files byte-exact. Determine actual contract ownership and registry before writing.
- [x] A3 Finalize /clear semantics and authorization: selection resolves exact BOT history owner; cancel/fence matching active and queued chat work before it can republish; shared history aliases included by resolved owner not alias string; other histories/stateless QC unaffected. Cancel uses existing queue and worker drain, no new scheduler. Clear uses existing STATE gateway; no direct GUI write or arbitrary slash execution. Decide failure/atomicity order and tests after source review.
- [ ] B1 Provision required BOT SQLite through existing owner setup paths. Preserve Q-free and stateless Q/QC configuration. Explicit offline migration under existing core owner only, with backup, validated source/target, collision rejection, atomic destination publish, safe config switch and retry. Remove implicit BOOT migration, #CHAT mount/registry/writer and unmounted seed fallback. No silent data loss.
- [ ] B2 Canonicalize Chat declaration/binding/history and admission across local/protected compositions and development/coderunner/expose.py. Same persistent SQLite path, exact ownership. Preserve legitimate $Q alias selection and structured stateless QC; no legacy history fallback. Keep invalid-instance diagnostics controlled and isolated.
- [ ] B3 Converge Q and QC onto existing systemprompt and ToolTask.flow/ToolDispatch; explicit granted #T/#MCP, SM scope, pins, budgets, authorization, structured-vs-plain publication. Retain one queue and worker. Drop qt configuration, registration, queue family, worker dispatch and separate task execution route together. Keep active Q/QC command semantics.
- [ ] B4 INSTALL existing prepare_chat hook and package declarations/routines become canonical BOT-only. Retain staging and rollback, selected chat authority, sibling isolation and package upgrade explicitness.
- [ ] B5 WebEngine SITE selection/send/clear/export/history/usage routes use canonical instance ownership. Preserve human Run separation and console-only /clear. Retain exact literal input handling and synchronous clear vs PendingOutcome send distinction.
- [ ] B6 Rewrite regression fixtures per audit; extract shared test_qt utility helpers before retiring test_qt suite/catalog metadata, transfer positive coverage to Q/QC; add actual registry rejection. Build source ownership and selected component closure aligned. Preserve manual live scripts.
- [ ] B7 Review source for surviving active legacy paths; historical contracts/fixtures retained only as historical evidence. Static inspection only; no tests invoked by agent. Update WORKLIST/HANDOVER; commit implementation on coderunner. Back up full changed MetaModule definitions with exact source provenance if packages changed.
- [ ] B8 Owner-run test all and actual Ollama / MCP 9999/9997 acceptance, setup/upgrade/restart, shared histories, /clear active/queued/empty history, denied actions, independent instances; report actual results before declaring accepted.

Status: A1–A3 not yet closed. B1–B8 not started. No runtime edits and no tests executed in this checkpoint.

## Pinned specification content comparison — exact source retrieval

Repository model root `Model/model.cw` blob 6c98cabb327f6004eb671b71df8b80b659777b11 is unlocked v0.6.10, format_version 2.1, immutable specification_ref `git-blob:Th3Hypn0tist/CW/spec_sets/CW_CORE_v1.6.0.json@3b712798e8a21a15c4981119188f340a335334b7`. Fetched that exact bundle and its three exact content blobs:
- CCF 2.6.0 `e6bc90a1d06542862296ff46ec3c8dc4dacb6fa0`
- NodeTypes 1.19.0 `773db9e7bb1cfb2a9cadfe02741d077b18817e38`
- Rulesets 4.4.0 `70524fa9c7e3c23fd0650dd0a5a317208b7e06a6`

Compared parsed JSON values, not filenames. The pinned bundle is opt-in UNLOCKED CodeMarkup candidate, not equivalent to the supplied locked/project baseline. Never switch model pin or rewrite historical contracts to resolve this difference.
- CCF: unchanged top-level bootstrap, contract_shape, representation, dependency_rules, property_type_model, event/effect models, traceability, model_implementation_correspondence, version_identity_coherence and reference compatibility. Changed fundamental/core invariants, lifecycle, canonical_core, reference resolution, validator, identity/link model and semantic reference resolution. New property_address_model. Pinned format adds deterministic generic navigation when specialized semantics unavailable, without canonical mutation.
- NodeTypes: old registry has 17 NodeTypes, pinned 22; retained IDs, added topology_entity/code/abs/doc/contract. Old detailed mandatory required-link/readiness, binding, specification and resolution sections no longer appear as top-level sections; pinned registry explicitly limits NodeTypes to ID/inheritance/available sections, Rulesets own interpretation. Do not equate missing sections with removal of all semantics; they are reorganized.
- Rulesets: same seven property ruleset IDs, changed contents; link registry adds RULESET_LINK and RULESET_LINK_CONTRACT_AFFILIATION, removes RULESET_LINK_RELATION (17 -> 18). Includes new generic_link_model, node_ruleset, contract_scope, core_topologies, canonical_reference_model, interpretation_capability_resolution and code_markup. Old detailed readiness, function/event semantics and validation test-oracle top-level sections reorganized/absent. Generic links distinguish canonical topology identity versus literal relation label; topology edges do not confer dependency, ownership, authority, causality or implementation. Reference mode preserves canonical identities, owner and fields and cannot hide conflicts. Contract membership and implementation affiliation are distinct. CodeMarkup applies registered targets; CP/MP examples not universal restrictions.
- Model root has 101 unique shard references and all 101 artifact paths exist in the recursive repository tree; root entities empty and explicit gap list remains. This checks file closure only, not all shard contents.
- Model/ABS/CoreModules.cw `ea395fb0c4035bb983476f4d4b0457a7ea20897b`: abs Entity, empty Properties. No Q/CHAT/BOT/QT semantic ownership edges declared there.
- Model/ABS/AIGMos.cw `74a3cc27403bc87ffea79956821c3034d4679ed3`: 22 generic topology Links stored under root abstraction, including CORE_MODULES and HC.STATE. No implicit Q ownership/authorization or tool/queue semantics from hierarchy.
- Model/LOGIC/HC_STATE.cw `274bdf2e67de76b73ee567484100c3bd879743d7`: code Entity, data address/value, read/write functions (CS-only with restricted INPUT exception; default MEM, no implicit FILE mirror); generic default/explicit routes to MEM/FILE. Normalized logic and runtime symbols explicitly UNRESOLVED. Does not authorize a new BOT storage path outside STATE.
- Model/CTRCT/Q/OPTIONAL_Q_BOOT.cw `5970e5ed78659273a7463594f93572caebb2cadb`: Q optional at build time; Q-containing build requires valid default profile, Q-free requires no Q code/config/validators/deps. Contract members empty; implementation_member_status unmapped. No QT-specific requirement in this shard.
- Model/CTRCT/BUILD/SOURCE_DEPENDENCY_AUTHORITY.cw `794a37cb5b122e1e2a9a27779375372629990269`: direct dependencies/libs separate, actual imports/closure/CS references/target/permissions independently validated, source headers authoritative, no competing requires list; unmapped implementation.
- Model/CTRCT/STORAGE/MOUNT_BINDINGS.cw `c8f61e24ee956f11c101f0c1863ac04f2038389a`: fixed standard mount identities, config selects adapter, active module missing required binding fails boot, changes require restart.
- Model/CTRCT/SYSTEM/DATA_OWNER_ISOLATION.cw `ab71b1d52a3c38cdd67762a98fe1ea504fd729d3`: Q owns its profiles, queues, tasks/history; STATE storage service not semantic owner. Use canonical BOT owner without transferring ownership to presentation. Both contract shards are unlocked development evidence, not locked proof of implementation.

A1 source version and top-level content comparison completed; relevant entity samples inspected. Full 101-shard semantic review, exact active contract ownership and field-level compatibility review remain not closed. No validator or tests run. 


## QT applicability and clear source checkpoints
- Versioned 1.9 delta: [AIGMos_1.9_Q_QC_Queue_Applicability_Delta_v0.1.0.json](../../developer/contracts/AIGMos_1.9_Q_QC_Queue_Applicability_Delta_v0.1.0.json) (commit 95b5eea20cc3498a275e7a365b2c4673385bff31). Original historical locked sources fetched in full by exact paths and blobs 78ebf18df00796c00c6c0de8dfe5f12ac5341b60 and 3fcb43b6e3a52faf0d07a71eae1cf369aec30fdf. Existing queue.py docstring directly references them; Q group in local_profile owns queue/worker/service/ToolTask, no separate QT module or dynamic contract loader evidenced. Delta is unlocked development evidence, owner direction applies only to coordinated 1.9 activation; reference source in existing queue header when implementation lands. Historical files unchanged. A2 applicability drafting done, canonical correspondence/activation pending.
- [CLEAR_HISTORY_AUDIT.md](CLEAR_HISTORY_AUDIT.md) specifies source-backed owner identity and cancellation/drain semantics. A3 behavior defined; exact protected authority integration remains implementation gate. In particular AIGMos.py inventory resolves history, service's latest per-instance job is insufficient, queue metadata must capture private ownership, existing Concurrent refuses cancel while advancing and must not resume a cancelled future.
- test_build.py: full source keyword extraction located target hits only in test_metamodule_chat_composition and test_bot_command_scope; reviewed actual closure (128–175), native test selected registry (1820–1853), export scope (2735–2803), boot/queued model and legacy upgrade (3185–3291). The old positive assert that legacy history survives active boot must become explicit migration source preservation outside runtime; do not keep mounted/accessible legacy source for this reason. Existing test closure asserts minimal CP/MP and no Q or AC leakage, plus explicit selected Q without AC. Other test_build sections still require semantic review; lexical extraction alone is not proof.
- Locked backend source fetched again (c77f98e7db84f896cc72e38748d59e37782b5233); backup/version/core gateway/atomic command constraints unchanged. No runtime edits and no autonomous tests.

## 2026-12-27 — legacy-removal implementation gate CLOSED

Owner approved change-impact audit scope. [Audit closure](AUDIT_CLOSURE.md) at f4796c406273e1d9287e6035e2aa3f3ca38ca21f supersedes earlier open A1–A3 status for this OneShot. B1–B8 in [integrated worklist](LEGACY_REMOVAL_ONESHOT.md) remain the implementation and acceptance gates. Implement B1–B6 together before activation; B7 review and B8 operator-only acceptance. No full CW certification, no runtime acceptance yet. Preserve locked history, no new dependencies or legacy fallback.


## 2026-12-27 — implementation checkpoint

Scoped source audit CLOSED (f4796c406273e1d9287e6035e2aa3f3ca38ca21f); implementation started. [Implementation checkpoint](IMPLEMENTATION_CHECKPOINT.md) records 3f84c7592ef9438eb9e5d63b4e9e5ed5d021c994 (canonical local /clear and queue owner fence) and 0572e29929ea86d2526e74bc6480759c7174f3e1 (shared Q tool regression transfer). B5/B6 PARTIAL; B1–B4 and coordinated QT applicability activation remain open, B7/B8 pending. Historical open-audit wording below is superseded by the scoped closure. AST syntax only; operator runtime tests not executed. No new dependencies or locked-contract edits.


## 2026-12-27 — B1 offline migration slice

Runtime/source commit 6c5b49f51b4dc6b3e2aedcd7d611bb639c8f1a2f. New explicit stopped-runtime owner operation:

```sh
python3 AIGMos.py --migrate-chat-storage --root /path/to/installation
```

- Validate original and destination owner config, including distinct physical SQLite paths. Snapshot the original config, basic STATE, old #CHAT (if selected) and preexisting BOT DB (if any) into a private .chat-migration-* recovery directory. Run existing conversion/admission against staged STATE mounts, then atomically replace destination BOT file and publish config last. Refuse collisions; close adapters before publication. Source databases/keys remain unchanged. No general CS migration command, new dependency or runtime database path.
- Ordinary BOT BOOT no longer imports seeds or history from legacy. Existing simultaneous BOT+CHAT selection is rejected, with explicit migration required; setup refuses to silently convert an existing legacy selection. Already selected BOT-only existing database is treated as an idempotent no-op, not overwritten with stale old history.
- Native fixture now calls explicit migration while stopped, checks archive and unmounted #CHAT, checks collision leaves destination and owner config intact, checks idempotent retry and exact preserved history. AST parse only, no tests executed.
- Limitations: operator must stop all runtime/SQLite users; no cross-process lock or cross-file atomic transaction. Recovery archive intentionally retained, including on failure. Legacy prompt selections are preserved in original/archived basic DB, not automatically translated to new BOT system-prompt selector; owner reselects an admitted prompt where needed. Existing legacy-only/unmounted runtime, basic-store history and model-selection keys, package normalizer and other legacy consumers remain until coordinated B1/B2/B4/B5/B6 cleanup. No QT applicability activation or locked-contract edit. B1 PARTIAL, implementation not runtime-accepted.

Owner acceptance: stop runtime; pull; run migration on a backup installation first; inspect archive/config/turns; start runtime; run native tests manually. Do not remove old files before acceptance.

## 2026-12-27 — canonical local chat admission slice

Source commit 1fc92cdf3e1219b834a50d20497658b47ce12f1d. Local runtime rejects #CHAT bindings and interactive SITE selection without BOT SQLite before mounting. Stateless Q/QC and Q-free profiles remain selected independently. Local chat inventory admits only persisted #BOT declarations; no unmounted package seeds, automatic BOOT migrations or #CHAT owner writer. Explicit stopped-runtime migration is the only reader of legacy declarations/history. New owner declarations require canonical BOT root and ROLE reference. Local Q/QC system selector path is BOT-only. Existing $Q selector alias remains selection-only; no legacy history lookup.

Jeeves package now declares #BOT:jeeves_chat and #ROLE:system:jeeves; native routine selects #BOT root. Chat Editor package target #BOT; Q-free Studio omits chat editor, retaining its existing independent memory/editor behavior. Existing separate installation roots need updated package sources before ordinary explicit install/upgrade. Native regression source now starts with BOT SQLite, uses canonical Q history and current system-prompt names; historical migration fixture constructed offline from exact data instead of starting removed runtime. AST syntax checked, no runtime tests executed.

B1/B2/B4/B5/B6 remain partially complete: old basic-store model overrides and earlier history keys still exist (not used as chat-history fallback), protected/static Chat/service routes and development/coderunner/expose.py remain, QT is still active pending coordinated removal. Source review and operator acceptance pending. Historical contracts unchanged.

Package backup: complete changed package source identities at 1fc92cdf3e1219b834a50d20497658b47ce12f1d; target Th3Hypn0tist/AIGMos-metamodules main. Attempt to synchronize complete Jeeves Chat and Chat Editor package directories plus provenance was rejected by approval enforcement for cross-repository disclosure; no backup write performed. Requires explicit operator approval. SSOT remains this repo, backup is not runtime dependency.
