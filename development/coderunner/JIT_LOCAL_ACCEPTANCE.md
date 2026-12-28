# JIT implementation and local acceptance — 2026-12-28

## Native scope projection regression (reported local METAMODULE.chat_composition Q_CONFIG)
LIB list_symbols intentionally includes dotted array member projections, including native descriptor .scope_contract.resources and MCP .tools. Earlier scope expansion filtered only MCP's specific .tools suffix, so a native directory scope fed derived refs into exact role grants and descriptor admission. Both families now exclude dotted projections and retain exact segment boundaries. Added explicit fixture checks for projection presence and exact provider tool inventory. Admission errors now identify the fixed phase and exception type without exposing descriptor/provider values. Python source AST checked; owner regression run still pending. No runtime tests executed.

Source parent: 9dc50b945ce1f2dd87453dd39eaed845443e3d62 (coderunner).
No runtime tests, no autonomous local MCP/model calls. Source Python AST and JSON syntax parsed only. Existing historical contracts unchanged.

## Delivered source
- BASIC dispatch reads an exact string $ selection and # JSON action map, invokes one CS line through existing TER.run_once, preserves PendingOutcome and rejects absent/unmatched/malformed selections. Source ownership, module binding and system-library manifest included. No TER changes.
- Ordered QC separates explicit #MCP/#T scopes from prompt references at ingress/dequeue. Output is independent of BOT and exact. No stage chat creation or history write. Parent invocation supplies original input only when the parent input reference appears in the stage command. Structured QC remains selected separately under the existing family.
- Local Q and ordered QC share exact-boundary scope expansion, discovered selected remote names, live definition recheck, ToolTask and ToolDispatch. Derived .tools members excluded. Native tool descriptors retain exact role grants and original restricted read-only policy. Q only expands capability symbols in selected prompt definitions, not interpolated memory/user/history/tool/model data. Parent QC can use its existing role grants. Standalone QC without an admitted role fails closed for nonempty native #T scopes; MCP-only stateless QC is supported. AC ordered scope selection remains fail-closed.
- Profile stream setting controls provider IO. Nonstream parent QC captures actual completed response and tool trace in the existing receipt. Streaming tool flow requires explicit provider capability. Fixed diagnostic distinguishes provider turn rejection from other bounded tool-loop errors. No retries, no fabricated thinking.
- Removed GUI stage generator, BOT selection actions, corresponding REST handlers and projector metadata. Removed separate active QT registration, queue family, worker code, setup options and standalone QT fixture; retained shared Q/QC coverage and extended local arbitrary-output fixture. Historical locked queue artifacts unchanged; delta referenced in source (formal CW verification and owner acceptance pending).

## Existing local data: migration is explicit
No SQLite content was modified or deleted. Existing BOT declarations with nonempty tools/mcp lists are deliberately rejected for inference with a migration diagnostic; lists are not runtime grants. Empty lists may remain in stored declarations until owner reconciliation. Old generated *_mcp BOT/routines and copied MCP definitions are user data, not automatically removed. Inspect first, preserve history and narrower allowlists; authorize scope expansion explicitly. Replace generated routines with direct explicit scopes, then remove redundant declaration lists from the existing BOT JSON via existing owner writer. Do not copy connections, replace history or change model/role implicitly. Do not use a broad scope if only a subset is intended: specify exact leaves.

## Local manual acceptance
1. Pull coderunner, restart. Inspect: ls #MCP:jeeves_chat and get #MCP:jeeves_chat:AIGMos (actual connection/name may vary). Confirm selected remote tools and endpoint.
2. Direct MCP-only QC, no new BOT:
   set $mcp_input "List the files available via the selected MCP. Use the actual tool."
   qc.e4b $mcp_result #MCP:jeeves_chat $mcp_input
   get $mcp_result
   If alias e4b is not available, select an existing configured alias. Exact leaf instead of scope is valid.
3. For Q, use System prompts editor to select an owner-approved prompt containing #MCP:jeeves_chat (or exact connection leaf), plus the intended role/instructions. For example create #P:bot:systemp:jeeves_local containing a reference to the existing Jeeves system prompt and a separate capability line. Select it with existing #BOT:jeeves_chat:system. Reconcile any old nonempty mcp/tools lists first; never overwrite existing prompt text or broaden a previous selection unintentionally.
4. For a separate parent QC stage, use e.g. qc.e4b #BOT:jeeves_chat:mcp_result #MCP:jeeves_chat $jeeves_chat:input, followed by final q #BOT:jeeves_chat $jeeves_chat:input. Q prompt may read the stage result as data. This uses the real parent input, no auxiliary BOT.
5. Native role grants remain required. For parent #T stage validate exact grant and existing descriptor. No standalone role authority is inferred from a target symbol. Check sibling scope isolation, missing/malformed selection, output preservation and live selection edits.
6. Verify dispatch direct command, routine and deferred QC through TER trace; where AC is enabled, verify nested authorization on actual actor and fail-closed behavior. Run existing regression suite manually. Source fixture updates have not been executed. Check real model thinking/response and tool call status independently from model text.

No MetaModule package directory changed in this commit; shared implementation and system library routine templates changed. No package backup operation needed. Full canonical entity/link verification and local data reconciliation remain open.
