# CS composition / MCP subroutine — handover 2026-12-26

## Owner decisions
- Tool capability is also a chat-instance composition feature. Implement it by binding a reusable subroutine, not a Jeeves-specific Python path.
- Use Nemotron Bolt E4B for the MCP tool loop, independently of the conversation model.
- Routines remain oneshot externally; a routine may call a routine. Bounded tool iterations belong to the selected Q execution mechanism.
- Desired acceptance: express the composition as a literal list of existing CS commands (.cs, one command per line). Audit missing primitives before implementation; do not invent syntax or parallel dispatch.
- Local MCP test endpoints: ports 9999 and 9997. Verify transport, endpoint path and actual adapter schema; /mcp and generic mcpServers JSON were suggestions only.
- #T is tools, #MCP is MCP, #BOT is SQLite. Shared #BOT:SM. Preserve runtime authority, explicit grants, resolved resource boundaries and existing ToolDispatch.

## Verified source finding
AIGMos.py on coderunner, local_tool_rows and attach_local_q: local grants originate from roles.resolve(binding.role,binding.digest).get("tool_grants", []). local_tool_rows accepts only exact #T:<identity>: leaves, active get/cat/ls handlers, one literal argument, empty input properties, resolved own non-history BOT payload or shared SM, exact resource contract. MCP and model-selected resources are explicitly outside this subset. attach_local_q constructs ToolTask and SelectedLocalTools only when grants exist; rechecks live BOT definition and tool rows. This does not establish general Q command semantics.
Operator chat returned NO_RUNTIME_TOOLS after previously hallucinating a catalog. Model output is not transport evidence. Owner suspects routine. Exact routine root cause remains unverified.

## Worklist (ordered)
1. Read current HANDOVER, WORKLIST, SYSTEM_ROUTINES, ROUTINE_COMPOSITION, STUDIO_COMPOSITION and current source. Audit actual Jeeves input -> routine -> CS parser/registry -> Q/QC alias dispatch -> symbol resolution (#T/#MCP) -> ToolTask -> ToolDispatch -> MCP discovery/invocation -> Ollama tool schema and tool result loop -> return to parent routine. Record file/function and exact supported syntax at each edge. Inspect manifests and dependency boundaries.
2. Determine whether Q accepts explicit symbol arguments and expands them to authorized tool schemas. Distinguish scope, registration, selection, grant and invocation. Verify existing MCP adapter transport and discovery output. Do not equate prompt instructions with tool exposure.
3. Derive the minimal existing CS command sequence for model alias, two MCP definitions, tool prompt, reusable subroutine and chat-instance binding. Use actual installed E4B model name; alias mcp and temperature 0 were proposals, not locked decisions. Presence penalty 0. No new Python if existing primitives suffice.
4. If blocked, document the exact missing primitive and propose minimal contract-compatible repair. No broadening existing local read-only grant path by accident, no direct network bypass, no new dependencies, no locked spec changes. Preserve BOT actor across subroutine/loop or deny unsupported execution.
5. Define owner-run acceptance: actual tools/list on both endpoints, one explicitly authorized read-only tools/call each, actual Ollama tools and tool_calls/result round trip, parent routine receives result, errors bounded, no fabricated success, no history/authority leakage. No autonomous runtime tests.
6. Commit worklist/notes and approved implementation to coderunner. AIGMos-1.9 is SSOT. One-way complete package/source backup with exact commit/blob provenance after changes. Previous backup writes were blocked by auto-review; do not bypass; obtain explicit destination/branch approval if needed.

## Outstanding UI / previous session
Prior session reported settings/memory and shared GUI fixes committed, syntax checked; operator runtime/visual acceptance not done. Existing SITE snapshots require explicit stop, install jeeves_chat site, restart. Studio editor relocation and backup completion remain open; verify branch state rather than assume completion.

## Operating constraints
KISS, conserve tokens, no autonomous tests, no invented commands, no new dependencies or locked contract changes. Continue to concrete audit evidence and CS sequence, not generic architecture discussion. Report blockers and actual commits. 
