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
