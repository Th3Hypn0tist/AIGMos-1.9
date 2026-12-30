# Tool Editor

Independent MetaModule using the existing Tool V1 descriptor validator.
`install metamodule tool_editor`, then `/tool <name>` (e.g. analysis:compare).
F2 saves a validated user descriptor in library/tools, through the
selected `tool.save` CS command. `ls #T` lists existing definitions.
`/tool system:<name>` opens a protected original read-only.
The current runtime's exact #T namespace is retained; #TOOL migration is
not implemented and no alias registry is introduced. Only selected
read/compute/result CS handlers are accepted. Saving is not granting,
admitting, executing or testing a tool. Model invocation remains the
existing ToolDispatch responsibility; normal Q composition is pending.

Requires extended authoring library mounts described in Studio README.

## Package boundary

`install.json` and `views/view.tmpl` are both required. Copy the complete directory. The view and installation relationships are local package definitions; shared CS, STATE, ViewEngine and other named runtime capabilities are external platform dependencies, not copied implementations. No unused routine or prompt is declared.

## Shared WebEngine editor

`views/site.tmpl` declares the reusable interactive #SITE panel; the
existing `view.tmpl` remains the Studio/console layout. Jeeves embeds
the same JSON editor and command validators. Its selected chat defines
the owned #T:jeeves_chat:<name> namespace.
The standalone panel only exposes its own definition operations and
does not gain chat or arbitrary CS access. Authoring is restricted to
local/trusted LAN sessions, with the extended library mounts selected.
New definitions start inactive and use the exact Tool V1 descriptor. Saving does not grant model access.
The matching System Library view is a provisioning copy, not a second
authoritative definition.

## Chat integration — 2026-12-30

The existing chat popup now starts a valid inactive native shared-memory list draft. Save an active descriptor deliberately, admit its exact reference in a user role and select that role under Chat settings. The System prompts popup inserts the actual instance #T scope into an editable draft; Save and Bind are explicit. Inactive descriptors in a selected scope are inert. No grant is created by editing. See the Jeeves package workflow. Existing standalone TUI/Studio and scoped WebEngine projection retained until common REST-map cutover.
