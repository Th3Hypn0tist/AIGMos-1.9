# MCP Editor

Independent MetaModule. `install mcp_editor`, then
`/mcp filesystem:FS`. F2 saves the selected definition under
`#MCP:filesystem:FS` → `MCP/filesystem/FS.json`.
Existing FS-MCP-compatible JSON: endpoint plus explicit tools list.
Only http://127.0.0.1:<port>/mcp is selected in this increment.
F5 manually discovers schemas from the saved endpoint; exact CS
`mcp.discover #MCP:filesystem:FS` returns the complete discovered list and
missing selected names. No listener startup, no tool invocation, no
implicit tool grants, no network host discovery. Discovery uses bounded
JSON-RPC initialize, initialized and tools/list; no streaming or
persistent connection/session. Requires extended local library mounts.
