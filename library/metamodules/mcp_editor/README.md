# MCP Editor

Independent MetaModule. `install metamodule mcp_editor`, then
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

## Package boundary

`install.json` and `views/view.tmpl` are both required. Copy the complete directory. The view and installation relationships are local package definitions; shared CS, STATE, ViewEngine and other named runtime capabilities are external platform dependencies, not copied implementations. No unused routine or prompt is declared.

## Shared WebEngine editor

`views/site.tmpl` declares the reusable interactive #SITE panel; the
existing `view.tmpl` remains the Studio/console layout. Jeeves embeds
the same JSON editor and command validators. Its selected chat defines
the owned #MCP:jeeves_chat:<name> namespace.
The standalone panel only exposes its own definition operations and
does not gain chat or arbitrary CS access. Authoring is restricted to
local/trusted LAN sessions, with the extended library mounts selected.
Explicit discovery returns tools/list schemas; selecting discovered names only edits the draft until Save. No tools/call.
The matching System Library view is a provisioning copy, not a second
authoritative definition.
