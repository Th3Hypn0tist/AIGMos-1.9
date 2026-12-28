# JIT Symbolic Memory — owner decision 2026-12-28

Status: approved target architecture; implementation and full contract audit pending. Audited source baseline 9ac68bdd6c24426de1fe978df773d1a5dd30ef3e. Supersedes BOT-owned scope/list selection and automatic MCP stage composition plans in older documents.

## Canonical composition

QC is stateless inference: `qc #out:put #MCP:jeeves_chat #T:jeeves_chat <prompt>`. Output is an explicit symbol, not a BOT identity. Q uses its dynamically resolved system prompt, e.g. lines containing #P references, #MCP:jeeves_chat, #T:jeeves_chat and result/data references. Q retains its existing chat history. These are owner-defined target semantics, not a claim that current parser supports them.

Every Q invocation resolves the current symbolic state just in time. QC resolves its supplied arguments at invocation. Both use the same typed resolver, payload composition and bounded ToolTask/ToolDispatch. #P and ordinary data become context; #MCP and #T become native provider tool schemas and dispatch mappings, not merely text. A scope selects all valid definitions beneath its exact segment boundary; MCP instance selected remote tool names remain authoritative. No copied definitions, static cached prompt, redundant BOT capability lists or mandatory auxiliary BOT/chat. No embeddings, retrieval inference or separate memory engine required. Symbols are SSOT; payload is a transient projection.

Authority remains independent of symbol references: only admitted human/configuration/routine sources may select capabilities, never model output, tool results, chat history or untrusted interpolated data. Preserve locked contracts, role grants, live authorization, bounds and endpoint restrictions. Audit provenance and typed expansion before implementation; do not blindly scan flattened prompt text for grants. Any contract conflict requires owner decision.

## Confirmed source findings
- S-013: AIGMos.py local_chat_store.publish initializes history, prompt and model selection for every BOT; inventory returns every valid BOT as chat. This explains auxiliary chat appearing.
- S-014: system/library/expose/site_projection.py _compose_mcp_stage creates alias_mcp BOT, copies MCP definitions into #MCP:alias_mcp, creates two routines and wrapper prompt, activates parent. webengine.py mountMCPStage invokes this operation. This is redundant under target architecture.
- S-015: BOT-owned scope/list validation couples resource selection to identity. Remove redundant ownership coupling, not authorization.
- Local evidence: discovery works; QC trace showed 11 actual tools and successful fsmcp:list_files. Main Q showed no direct tools; model's NO_RUNTIME_TOOLS/empty workspace text is not proof of missing transport. Default alias selection in MCP UI was unclear.
- Earlier symbol audit: S-001 lexical root/alphabet differences; S-002 flat $ semantics vs colon addresses; S-003 .tools is derived LIB projection, not duplicate storage; S-004 dotted LIB member vs atomic DWH object; S-005 raw startswith listing is not a capability boundary; S-006 assignment sugar delegates set; S-007 add array vs numeric-key object semantics; S-008 array deletion/indexing audit pending; S-009 TER ! @ % owner inventory; S-010 thin command delegation; S-011 ROLE alias vs physical library; S-012 expose owner delegation. ? and | and complete mount/consumer inventory remain open.

## Design rules
Editors edit symbolic data only. MCP Editor manages #MCP, Tool Editor #T, Prompt Editor #P, Routine Editor CS composition. Chat creation is explicit, never a side effect of MCP selection or stateless QC. Reuse existing generic Symbol Editor/Viewer. New functionality should primarily add definitions, not bespoke mechanisms. No legacy, fallback, parallel runtime, new dependencies or autonomous tests. Preserve user data; explicitly reconcile old narrower grants and generated artifacts before removing them. AIGMos-1.9 SSOT; back up changed MetaModule packages one-way with exact source identifiers after implementation.
