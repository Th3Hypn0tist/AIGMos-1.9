# Routine Editor

Independent MetaModule with the shared Symbol Editor projection in command-array format.
The active page selects `&MM` routines. Every row is a CS command, in actual array order.
Owner-generated operation routines are read-only. Installed routines are updated at INSTALL
and TER, not in an editor-local copy of the runner. Deleting a selected/referenced routine
is rejected by INSTALL. The library page reads `#R` with no write operations; loading an
original into an active routine is the existing `cp #R:<name> &MM.<module>.<name>` command.

Fresh local instance: select the existing STATE, #SITE, #MM, #REST and EXP facilities.
Run:

```cs
install metamodule routine_editor
run.start routine_editor:rest_save
run.start routine_editor:rest_delete
```

Select a local REST SITE Expose through the existing configuration owner:

```json
{"type":"rest","mode":"#","port":8888,"site":"#SITE:routine_editor","rest_modules":["routine_editor"]}
```

Start the configured Expose with `expose.start >routine_editor`.
The original `views/view.tmpl` / local View component remains selected by Studio and TUI
until their transport composition is cut over. No separate execution or persistence owner
is added. The new REST SITE is not a public WebEngine editor. Non-MetaModule runnable
array discovery, execution controls, consumer composition, and dependency-driven expose
startup remain follow-up work. Owner tests pending.
