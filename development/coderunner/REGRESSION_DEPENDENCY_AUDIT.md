# Regression dependency audit — legacy removal

Evidence baseline: `6650af505a2220fc92ce8dac299c87bd6ee83d03`. Source inspection only; no tests executed. Status: partial, not an implementation authorization. Blob identifiers below refer to inspected source at the audit baseline. Historical locked contracts remain unchanged.

## Constraints
- Chat persistence: #BOT SQLite only. Q/QC share system prompt and tool loop; QT leaves active command surface.
- Preserve valid authorization, ordering, cancellation, provider and structured-output behavior; remove obsolete fixtures and active compatibility paths rather than weakening assertions.
- No new dependencies, parallel mechanisms or legacy fallback.

## Content-level map

Paths in this section are under `tests/system/`.

| File / evidence blob | Source dependency and required disposition |
|---|---|
| native_catalog.py / 23b6025d8d948d9bea64e2948402adaf536d83c9 | TEST.QT, _qt imports QT_CASES, register_native qt group. Remove group/metadata only after positive coverage is transferred. |
| test_chat.py / 91a63ebc9585a15d1f74f04d3c3d38b077d042a4 | Imports test_qc_service fixture/advance/REF, test_tools definition. Static Chat and $Q:ch to canonical BOT fixture. Preserve AC, deferred resolution, ordered turn append, no tool/format on plain path, no history update on failure/revocation/pin/reasoning/length. Preserve canonical BOT binding, system prompt order/immutability, SM reservation, rejection of root/legacy history/descendant, exact own/SM local tool scope and sibling/history/system/root denial. |
| test_q_composition.py / bbbebd4f37bce70e5748423b95b4d15368e07e3b | Protected IAM/AC SQLite, but static Chat and MEM $Q:ch; #ROLES .role. Move chat fixture to BOT SQLite and exact grants. Preserve QC ordered typed output, Q-free configuration, preflight no calls. Exports PROFILE/Provider to live harness. |
| test_q_profiles.py / 48fbc8d654951f3fba159db6068bb777277819ed | #ROLES, #PROMPTS nested resolution, Roles.from_roots .role fixtures; existing local model override, remote gating, pin immutability, exact grants, duplicate/wildcard/recursive rejection. Do not equate role format or stateless Q/QC with chat legacy without separate evidence. |
| test_q_queue.py / 12320e84075a2f4f4d5c7f5bcc9804f64ff8a6f4 | QT participates in priority, independent alias and cancel cases. Replace positive QT with QC while preserving Q priority, QC FIFO, capacity, raw context, forged/stale completion and terminal metadata cleanup. Add real command rejection once replacement contract applies. |
| test_qc.py / 25432704bb04a09c9dda867a8dae99dc0cd9f119 | Standalone worker, #ROLES reference. Preserve structured false/0/null/ERROR/array, invalid schema/JSON, authorization, correlation and deadline. |
| test_qc_service.py / b29f142f68d4b06900f163e3e14d39f0a5f47832 | Shared fixture tool_tasks and QT permission registration; chat_tools/qc_tools/tool_setup retained through common path. Static chats/MEM restore and runtime_chat_admission ($Q:one, $Q:two, shared history) must move to canonical SQLite. Preserve shared-history serialization, queued rebind and start snapshot, multiline/literal input, no accidental sibling history. Preserve stateless QC, AC ingress/revocation, TER PendingOutcome/failure/cancel and cleanup. |
| test_qt.py / e7c2589707404e41dc8cc7092efedb1b9f05b715 | TOOL/reply/bind imported by shared_tool, cancel, concurrent. Relocate to existing shared fixture owner, update catalog/build mapping. Transfer deferred input, audit start/ok, correlation, token budget decrement, empty vs missing grant, unknown/invalid/revoked tool, round limit final no-tool request, duplicate, exhausted budget and no failed result publication to Q/QC before deleting active QT suite. |
| test_shared_tool.py / 8b9752334cb2be9b5a32b8f15c07247ecb115656 | Depends on test_qt helpers, test_qc_service fixture/advance/REF, test_tools definition. Convert $Q:ch fixture to BOT. Preserve Q user/final-only history, structured QC bool vs 0, AC revoke before dispatch, no audit/unchanged output on denial. |
| test_cancel.py / 629c9081b37a83969488c5f40c67358b36925051 | fixture, concurrent.pump, shared_tool.setup, qt.reply/bind. Active cancellation drains backend slot until provider completes; cancel completed future before owner resumes, runner stop, dispatch fence. Foundation for /clear tests. |
| test_concurrent.py / 0aeed6517740db3a6e77df857858e33ae0a8e7ff | QC fixture, shared setup, qt.reply/bind. Provider I/O off owner thread; preparation/validation/dispatch owner thread; alias/backend capacity, revoked queued before I/O, close discards active/waiting. Preserve. |
| test_stream.py / 6341ddfda1b7fdcb9d88a9fd557cddc4a9b8df3b | chat.setup/concurrent.pump, Q $Q:ch. SSE plain rejects unexpected tool_calls; transient overlay authorized, popped on cancel/revoke/incomplete; history only on final. Preserve; no implicit streaming tool protocol expansion. |
| test_live_harness.py / 3c1eb59e0e109af97339690f591fcca5a87b8ec1 | tests.q_runtime_live.run and Q composition PROFILE/Provider; generate/chat/compatible/q/stream modes. Harness source itself pending. |
| test_tools.py / 9fac42e0b8eda95ff466981ba9f9260474759822 | definition reused by chat/qt/shared/build. Preserve ToolDispatch exact AC/pins/scope/limits/dry-run/revocation and project read tools. |
| test_build.py / 3ab4ddcff94faa67932025bc7feafef94df1c123 | PARTIAL source inspection. METAMODULE.chat_composition seeds unmounted $Q:jeeves_chat:ch, installed q $Q:jeeves_chat $jeeves_chat:input, model overlay, later #CHAT/BOT migration. Replace fresh fixture with BOT SQLite; separate explicit migration acceptance if authorized, no boot fallback. Preserve independent Coder, prompt selector guard, empty deleted user prompt, QC not history, actual tools/usage and shared memory isolation. BOT.command_scope denies declaration, selector, history, sibling, mount mismatch, cross-prefix and arbitrary nesting; human ingress distinct. BUILD.real_closure preserves optional Q/AC and MP closure. Reopen middle sections and exact owner/allowlist mapping. |
| test_cs.py / 1b25ffd30e62cb4b25ceb0c147b7def152a9b394 | Parser/registry/lazy native groups/test all alias dedup and summary/diagnostics. Preserve. QT negative checks at actual registry, not synthetic parser. |
| test_panel.py / ff966d40d365ce57457aea74ffa4c75181cb394a | test_cs_view_session /clear clears console display only, not chat history, no CS execution. Preserve distinction. Ten historical 1.8 geometry .tmpl fixtures are evidence, not live chat/command paths. |
| test_classifier.py / acbf77d5ed8193f39520bd6e285b33a7896318aa | QC fixture, #ROLES, typed classifier/native System1 scores, projected completion ports; preserve. |
| test_review.py / 45b10d602e7c7cccb52466e763419131357fbf85 | QC fixture, actual #ROLES:system:evidence_review.role; preserve anchor, proposal-only, target restriction and revocation. |
| test_ollama.py / 7c7b9b9a2f0b973559266fb161d09a824887ffe2 | QC fixture, native adapter scripts, pin drift, plain/tool_turn, presence penalty 0, usage and unknown call rejection. No direct QT command dependence. |
| test_openai_compatible.py / 12725fec35a5eefa57f595a48f96df4732db32b6 | QC fixture, exact envelopes, remote admission/transport/pin drift. No direct QT command dependence. |
| test_model_catalog.py / a73c489f6727cc67d04f43257816eef390d2e913 | QC fixture, q.models permissions distinct from inference; malformed/unknown/no hidden inventory. Preserve. |

## Foundation tests
Source keyword scan found no target #BOT/#CHAT/#ROLES/qt/tool_task/chat_roles/tool_tasks//clear dependencies in the following group; some source display was truncated, so this is not a complete semantic review. Preserve unrelated invariants.

| File | Blob | Relevant behavior |
|---|---|---|
| test_accesscore.py | 78dc42aacf6d6e2d2072b9263f9bba8ec5bf1058 | Direct/nested authorization, persistence, assignment, TER actor, revocation |
| test_adapters.py | 471b3a8aeafcfc5cb1fd97081aaa7d7016ff0754 | Typed mount strictness, no fallback |
| test_auth_expose.py | b4c2f747efe8243752eb22bbd3e6fe081e6fe054 | REST deny, explicit event, Studio no arbitrary CS |
| test_boot.py | 9973c4cc4295061c41d4c77ce3f015c713400c04 | Minimal Q-free CP/MP state/CS/TER |
| test_cw.py | 0bb400f7c3c00a8bbc006226d1b36383eaf5954f | KE scoped adapter, not canonical model proof |
| test_cw_sql.py | 2d1354b0a0f36547d2c346cf386c8209ad08dc4b | Scripted pins/transactions, not actual spec contents |
| test_dwh.py | 200a9c6f53d0af807de5eb61d41323b2dc328b60 | Exact authority; #PSQL chats unrelated |
| test_expressions.py | 7c783404300dfd324e11f05897b0643dd20f2c23 | Read-only nesting/effect fences |
| test_file.py | 69f76cce81afbeab271f9dd634ee30e380288945 | FILE valid for other mounts |
| test_hardcore.py | 7b6dd4841bc755845abce1452136510f983a73dd | State/TER/input/expose, atomic trees |
| test_psql.py | 5ca2d9942eb16c99183d07454179c44752f8260f | Unrelated PSQL domain |
| test_rest.py | 31662bb23419648fabfb9c087334f92272f7f258 | REST literal JSON/path/authority |
| test_security_composition.py | 9822e5bc48fe2f52a4d42ab47113a3df77cfebf9 | IAM/AC private store |
| test_sqlite.py | bd58d5ec4a0b8da92c87f28306bae05a94ee8827 | Generic legacy KV schema is not chat legacy; preserve atomic rollback/siblings |

## Remaining audit and worklist gates
1. Read test_system1.py, tests/coderunner_expose.py, coderunner_vertical.py, foundation_live.py, ollama_live.py, psql_live.py, q_runtime_live.py, test_web_layout_projection.py, individual historical layout fixtures; finish test_build.py and system/lib/build/local_profile.py. Reconcile against complete tracked test inventory.
2. Inspect canonical model Entity/Link files and owner relations. Verify actual CCF/NodeTypes/Dependency Rules contents: supplied CCF 2.4.2 / NodeTypes 1.15.1 / Rules 3.11.0 versus repository model-pinned 2.6.0 / 1.19.0 / 4.4.0; distinguish version from verified contents.
3. Define versioned replacement applicability for locked QT contracts without modifying history; positive behaviors move to Q/QC before runtime removal.
4. /clear: console display clear is distinct. Chat clear must honor exact canonical history owner, authorized ingress, shared-history identity, active and queued cancellation/fencing. Existing history equality alone cannot fence an empty-history clear or queued work. Cancellation cannot publish a stale turn; preserve backend drain and no duplicate mechanism. Exact implementation and applicability require remaining source inspection.
5. Consolidate WORKLIST/HANDOVER with source-specific removal and manual regression acceptance. Runtime changes only after audit closure. No autonomous test execution.

Additional prior runtime findings to cross-check: local setup_editors lacks BOT provisioning; setup_chat provisions BOT; boot contains #CHAT/unmounted seed compatibility; remove runtime fallback rather than introduce new persistent structure; migration, if authorized, must remain explicit/offline and collision/rollback safe using existing SQLite adapter. WebEngine chat send currently treats /clear as literal input; no arbitrary slash-to-CS dispatch.
