> **Superseded architecture (2026-12-28):** Read JIT_SYMBOLIC_MEMORY.md for the latest owner decision. The BOT-owned lists and automatic stage composition below describe historical implementation, not the target. QC explicit scopes, Q dynamic systemprompt, shared typed JIT resolution. Preserve authorization independently of prompt data.

# Native and MCP tool subroutines — 2026-12-28

## Source correction

Baseline 8fd3f5bed888f9896e8f87c3f77db57d51cef8cd. AIGMos.py previously chose tool capability by scanning selected system prompt text for #T/#MCP tokens. Merely saving a connection or setting an editor scope did not activate tool schemas; prompt text was incorrectly acting as the selection mechanism. Replace that scan with explicit owner fields on the existing SQLite BOT declaration:
- `tools`: exact #T:<BOT>:<leaf> references, within the instance scope and intersected with the pinned role's tool_grants.
- `mcp`: exact #MCP:<BOT>:<connection> references, within the instance scope. The existing connection definition selects exact remote tool names. Empty selected MCP catalogs fail closed.
- Absent fields mean no tool capability. No prompt-based fallback; prompt references and model output are data. Total selected refs <= 32; existing dispatch and ToolTask bounds remain. Existing prompt selection may be empty; its exact snapshot is checked without attempting to read an empty symbol.
- The already existing ToolTask.flow handles Q and ordered QC; ToolDispatch performs restricted native execution or admitted MCP calls. No new loop, worker, dependency, transport, or locked contract changes.

## Reusable routines

`#R:system:bot:toolstage` (existing) and `#R:system:bot:mcpstage` (new) each contain one QC command. TER waits for the bounded shared tool loop and propagates completion or error. Stages are independent SQLite BOT identities with stateless QC result publication (no conversation history append). The selected E4B model alias is distinct from the main conversation model. System prompts are provided separately under #P:system:bot:systemp.

Owner setup: provision/update the System Library using the existing library import workflow and configure alias e4b with the exact installed Nemotron Bolt E4B model using the existing offline owner command (`python3 AIGMos.py --q-alias e4b <installed-model> --q-provider-name ollama`), then restart. No endpoint or model is selected automatically.

Example literal CS, for the confirmed 9997 MCP endpoint only (choose actual tool names from discovery before enabling):
```
mcp.save {"symbol":"#MCP:mcpstage:fs","definition":{"endpoint":"http://127.0.0.1:9997/mcp","tools":["list_files"]}}
mcp.discover #MCP:mcpstage:fs
set #BOT:mcpstage {"alias":"e4b","root":"#BOT:mcpstage","input":"$mcpstage:input","role":"#ROLE:system:coder","mcp_scope":"#MCP:mcpstage","mcp":["#MCP:mcpstage:fs"]}
set #BOT:mcpstage:system "#P:system:bot:systemp:mcpstage"
set $mcpstage:input "List files using the selected MCP tool."
run #R:system:bot:mcpstage
get #BOT:mcpstage:result
```
To include port 9999, save and discover its own #MCP:mcpstage leaf, explicitly select its actual allowed names, then add that exact connection to the declaration's mcp list. Do not assume its offered names. For the native stage, save an existing valid #T:toolstage:<leaf> descriptor, create a plain #ROLE:toolstage with the corresponding exact tool_grants, and:
```
set #BOT:toolstage {"alias":"e4b","root":"#BOT:toolstage","input":"$toolstage:input","role":"#ROLE:toolstage","tool_scope":"#T:toolstage","tools":["#T:toolstage:shared_list"]}
set #BOT:toolstage:system "#P:system:bot:systemp:toolstage"
set $toolstage:input "List shared memory using the selected native tool."
run #R:system:bot:toolstage
get #BOT:toolstage:result
```
This native example presupposes the named approved descriptor and role exist. The existing local #T read-only literal handler restrictions are not expanded. A parent CS routine can invoke either stage using run and consume its result through existing symbol references/cp; use distinct per-composition stage identities or serialize access to fixed input/result addresses. Direct chat BOTs may select their own tools/mcp fields without a separate stage; in that case their own model runs the shared loop.

## Acceptance and remaining work

- Regression source exercises inert prompt refs, native selection and sibling rejection, native QC routine, MCP QC routine with two mocked endpoints and actual Session.tools/call dispatch, returned output and no history append. Python AST validated; no tests executed. Owner runs the existing regression suite locally and verifies actual endpoints and Ollama tool calls before acceptance.
- The standalone system routines are now available; automatic per-chat binding of a parent routine on q.send is not implemented. q.send captures private immutable input directly into the Q queue; invoking nested QC inside that worker risks deadlock/slot conflicts. Do not add a second scheduler or copy input to shared slots automatically. The Chat Editor can edit the BOT declaration JSON; a dedicated routine selection UI and chat ingress composition remain to be designed against existing TER admission, clear cancellation, per-job input and history ownership before claiming automatic E4B delegation.
- No historical locked contract changed, no autonomous tests.

## Provisioning correction — 2026-12-28
Owner regression reported `METAMODULE.chat_composition: TER_ROUTINE_MISSING`. Fresh temporary installations copy only `system/library/manifest.json` entries. The MCP routine and both stage prompts existed in the checkout but were omitted from the selection. Add all three exact paths and assert both imported stage routine/prompt resources before exercising TER. Existing native routine already selected. No TER/runtime change, fallback or autonomous test execution.

## Implementation increment — explicit parent conversation routine

- Selected BOT declaration may name an exact existing & or #R routine in optional routine field. q.send now delegates that explicit parent to the existing TER once-mode execution, with nested run stages. The parent must end in q #BOT:<owner> $<owner>:input (or its selected q.alias). This final Q receives the original immutable literal; no second scheduler and no automatic fallback to direct Q if the selected parent is missing or malformed. Unbound BOTs continue their ordinary direct Q admission.
- Ordered QC under this parent receives the original literal for its explicitly named stage BOT input reference in the existing queue envelope. Ordinary stage references remain existing CS symbols. Stage aliases must match the stage BOT, and a stage cannot mix native and MCP selections. Stages independently execute their existing ToolTask flow and publish their selected results via existing QC; owner routines decide how to consume results using ordinary cp and admitted system-prompt references. No automatic copy into shared input slots, no inferred tool grant. The local queue serializes a composed turn against other Q/QC ingress while it runs, to avoid shared stage result races. The existing clear fence cancels the parent and its current child; real child live request and actual nested TER trace remain projected. No claim that real endpoints work before owner acceptance.
- Jeeves package backup verified: source 9fdc388e202e0d75114d3f048d6808d380e7e436, destination Th3Hypn0tist/AIGMos-metamodules main f3eb090af8c5b665f7fa55974c201c65fe62fea0; 14 complete package files, exact blob comparison, zero differences. Explicit site upgrade needed after pull. No changed package in this parent-runtime increment.
- Regression source exercises actual native/MCP stages and composed Q with unchanged stage input symbols; no autonomous runtime tests. Remaining legacy removal and event-runner trace, plus real MCP/Ollama owner acceptance.

Example parent routine (after stage BOTs/aliases/selected MCP and native tools exist):

```cs
run #R:system:bot:toolstage
run #R:system:bot:mcpstage
cp #BOT:toolstage:result #BOT:jeeves_chat:tool_result
cp #BOT:mcpstage:result #BOT:jeeves_chat:mcp_result
q #BOT:jeeves_chat $jeeves_chat:input
```

Save the ordered array through the existing Routine Editor, then select that exact & routine in the BOT declaration's routine field using Chat Editor. A selected system prompt can reference the two own BOT result symbols. The user prompt is carried by the private existing Q queue, not persisted in the stage input slots. Do not select or claim endpoints not actually discovered.


## Chat-owned stream presentation and compact BOT context — 2026-12-28
Owner clarification supersedes preceding transient-only debug decision. Actual Q thinking and QC routine thinking/output are captured by the same Q Live mailbox and existing bounded ToolTask/Ollama NDJSON transport, including native and MCP tool stages; ordered chat QC selects streaming regardless of the display mode. Exact single-call/tool schema and authority checks remain. No synthetic thinking or second tool loop. QC output is published only to the selected CS target; debug from completed parent stages and final Q thinking is additionally metadata of the existing completed `#BOT:<identity>:chat` turn, alongside the actual epoch-second timestamp. Q answer exists once in canonical history. No intermediate history write. Failed/cancelled turns retain only their existing current-receipt debug projection where available. Prior turns without a timestamp remain valid and are not given fabricated timestamps. Existing 1 MiB history bound and 32-stage debug bound remain; excess complete debug stages are explicitly counted as omitted, without deleting prior data or truncating text silently. 
- Model-facing BOT history is now one compact text projection: `timestamp >Q< prompt >A< response`, then current `>Q< prompt`; system/role prompt remains separate. Only historical timestamp, prompt and answer participate. No debug, JSON field names, done flags or tool trace are fed back as history. QC still reads only explicit CS inputs.
- Per-chat `stream_view` in the existing BOT declaration: response live/after; thinking and QC live/after/hidden; independent automatic close switches for thinking and QC. Settings are persisted via ordinary validated BOT publication; changing presentation does not alter tool admission. Model transport and think remain model settings. Q transports use selected model stream flag; QC in parent chat routines always selects native streaming. The live endpoint serves admitted prompt and stream projections independently of the canonical history endpoint; completed debug is rendered from the canonical JSON and not duplicated by terminal live receipts.
- No MetaModule package change, no new dependencies, no new CS commands, no locked contract changes, no autonomous tests executed. Regression source extended; local acceptance pending. Pull/restart; existing Model settings popup is the chat_settings panel and now includes Chat streams. Verify QC stages, direct Q thinking, storage metadata and actual inference payload separately.


## MCP runtime visibility and explicit composition — 2026-12-28
Source-confirmed: Jeeves' packaged `routines/chat.cs` contains only Q; installed `chat.json` does not select MCP or a parent routine. Mere MCP save/discover is not binding, and direct BOT binding is not separate QC composition. Local owner state and actual endpoints are not available in the development connection, so the model's NO_RUNTIME_TOOLS text cannot diagnose the failure. FS-MCP main source implements loopback /mcp, initialize/notifications, tools/list and tools/call; its R profile includes list_files/read_file/search_files. Do not select endpoint or tool authority from that fact alone; confirm actual local inventory.
- Existing Chat Settings projector now lists the canonical routine inventory and selects the parent through the existing validated BOT writer. The same parent admission checks final Q target at publication and execution. Routine Editor remains the authoring path; no generated/parallel routines or silent grant.
- The existing Q Live mailbox records actual native model request tool wire/ref pairs, including empty request inventories, plus actual dispatch start/ok/error. Both streaming and nonstreaming local Q use this trace (not generated reasoning). It is projected and persisted in the existing chat debug metadata; no arguments or tool output duplicated into diagnostic fields or model history. Existing ToolTask/ToolDispatch remains the only loop. MCP initialize/list/call failures identify the selected symbol, no retries or fallback.
- Owner acceptance: get #BOT:jeeves_chat, get #BOT:mcpstage, get &jeeves_chat:chat, ls #MCP:*; discover each explicitly selected connection; select the actual MCP tools in the stage BOT, configure e4b alias, select parent routine with QC stage and final Q. For final Q to consume result, explicitly copy it to its own payload and include that exact symbol in the chosen system prompt; no implicit grant or automatic result injection. Existing user routines/bindings are not overwritten. Source regressions extended; no autonomous tests or real endpoint calls in development. No MetaModule package change.
