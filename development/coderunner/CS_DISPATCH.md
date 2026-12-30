# CS dispatch — symbolic value/action binding

Owner decision, 2026-12-28. Add one universal CS command; working name `dispatch` (not a new Switch Port entity).

```text
dispatch $selection #actions
```

The second argument is an ordinary # symbol containing a JSON object:

```json
{
  "AUDIT": "run &audit",
  "CODE": "run &code",
  "SEARCH": "run &search",
  "CHAT": "run &chat",
  "CLEAR": "delete $result"
}
```

Resolve the selection and mapping at execution time using existing STATE mechanisms. Select the matching value and delegate that single CS command string to the existing Runner. Routine invocation is explicitly `run &routine`; a direct command is equally valid. Dispatch does not distinguish the two, prepend run, or implement a second execution path.

The mapping is ordinary symbolic data, editable through the generic Symbol Editor. JIT resolution applies on every invocation. A button, sensor, QC result or routine can supply the selection. No polling, persistent state, new port/node type, adapter, runner, dependency, special editor or parallel mechanism.

Existing authorization and command validation remain in force. The selection is data, never executable text; the admitted mapping supplies the command. Do not bypass existing authority boundaries. Exact string matching: an absent key is a successful NO-OP without a payload or Runner invocation. A missing/malformed input or mapping remains an argument error. No implicit fallback. Confirm command name availability and existing registration conventions before implementation.

Example composition: QC produces a classification value, then dispatch selects an admitted command or routine. Skills routing is one possible use, not a separate mechanism.

Status: implemented using existing TER run_once for matched keys (owner-approved for monitoring); local manual acceptance pending. No autonomous tests.
