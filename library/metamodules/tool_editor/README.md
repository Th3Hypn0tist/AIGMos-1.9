# Tool Editor

Independent MetaModule using the existing Tool V1 descriptor validator.
`install tool_editor`, then `/tool <name>` (e.g. analysis:compare).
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
