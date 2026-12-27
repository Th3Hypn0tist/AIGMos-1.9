# Local BOT systemprompt / Q-QC tool acceptance

Owner-run only. First pull the branch, stop AIGMos, run `python3 AIGMos.py --setup-editors` in the installation checkout, and restart. For a separate install root restore the newly selected System Library files through the existing owner procedure before mount setup. Never overwrite local histories or user prompts. Fresh chat setup includes the paired prompt mounts.

## System prompt
```cs
ls #P:system:bot:systemp*
set #BOT:jeeves_chat:system "#P:system:bot:systemp:jeeves"
set #P:bot:systemp:my_prompt "Answer briefly."
set #BOT:jeeves_chat:system "#P:bot:systemp:my_prompt"
q jeeves_chat hello
set $qc.input "hello"
qc #BOT:jeeves_chat:result $qc.input
get #BOT:jeeves_chat:result
delete #P:bot:systemp:my_prompt
qc #BOT:jeeves_chat:result $qc.input
set #BOT:jeeves_chat:system ""
```
Check chat history changes only for Q; QC stores only text at the explicit result. Deleted/missing/empty prompt is legal. Reject invalid selector text, a selector outside the two mounts, selector deletion and BOT-origin selector changes. In Studio Chat Editor select both system and user library prompts; the shared Prompt Editor edits only user-owned text. No requirement to bind a prompt before using Q.

## Model / MCP stage
Use the actual installed Ollama model name (from `--q-models`), not an assumed tag:
```sh
python3 AIGMos.py --q-alias e4b ACTUAL_NEMOTRON_BOLT_E4B_TAG --q-provider-name ollama
```
Restart. Declare the independent BOT and selected connections:
```cs
set #BOT:toolstage {"alias":"e4b","root":"#BOT:toolstage","input":"$toolstage:input","role":"#ROLE:system:jeeves","tool_scope":"#T:toolstage","mcp_scope":"#MCP:toolstage"}
set #MCP:toolstage:fs {"endpoint":"http://127.0.0.1:9999/mcp","tools":[]}
set #MCP:toolstage:other {"endpoint":"http://127.0.0.1:9997/mcp","tools":[]}
mcp.discover #MCP:toolstage:fs
mcp.discover #MCP:toolstage:other
```
The empty allowlist intentionally admits no calls. Inspect the returned inventories, then use MCP Editor to select only the actual owner-authorized tool names on each server. Do not select arbitrary write/destructive capabilities. Set a prompt containing the exact connections and select it:
```cs
set #P:bot:systemp:toolstage "Use admitted tools when useful. #MCP:toolstage:fs #MCP:toolstage:other"
set #BOT:toolstage:system "#P:bot:systemp:toolstage"
set $toolstage:input "Inspect the authorized resources and summarize the result."
run #R:system:bot:toolstage
get #BOT:toolstage:result
```
Verify each actual server receives initialize/list and, if model requests an admitted name, tools/call. Verify collision routing (same advertised name on both servers), no unselected tool invocation, failure on missing selected tool, and no retry. For a native #T reference, first admit the exact descriptor in the BOT's selected role tool_grants; existing native local scope only supports fixed read-only get/cat/ls over own payload/shared memory. MCP entries are not copied into #T. Model-facing schema and routing are from the merged array.

For a parent oneshot, using the same fixed symbols:
```cs
set &jeeves_chat:tool_assisted ["cp $jeeves_chat:input $toolstage:input","run #R:system:bot:toolstage","cp #BOT:toolstage:result $jeeves_chat:input","q jeeves_chat $jeeves_chat:input"]
run &jeeves_chat:tool_assisted
```
This example replaces the transient Jeeves input with the tool-stage result; it is not an implicit feature for all turns. Ensure two consecutive runs use fresh results and a deliberately failed stage prevents the subsequent cp/Q. Existing TER awaits deferred routine outcomes.

## Verification
- Run source validation and `test all` locally; specifically `test metamodule`, `test chat`, `test qc_service` (use the actual native test catalog names if they differ).
- Check old #CHAT migration and existing BOT histories, two independently selected BOTs, UI selection after deletion, both LIB mount modes, protected import, memory isolation and a real Q/QC native + MCP round trip.
- Current implementation is the explicitly selected AC-free local BOT path, not an AC-active extension. Existing structured Q/QC/legacy non-local admission is preserved; do not activate tools there based on prompts without the equivalent selected authority path.
- Agent performed syntax checks only; no native suite, live model, HTTP service or browser acceptance executed.
