# Prompt Editor

Independent local View composition selected by the ordinary CS host.
Original view: `views/view.tmpl`.
After explicit System Library provisioning, use `install metamodule prompt_editor`,
then `/prompt <exact library name>`. For a system original, use
`/prompt system:<name>` (read-only). List via `ls #P` or
`ls #P:system`. F2 / Ctrl-S saves a user definition, not an
installed routine; Esc returns. The shared editor uses selected CS and
the existing text library; no inference.
The install command selects a snapshot using the shared v2 plan.
For a separate installation root, explicitly provision the matching
System Library and copy the complete package directory into library/metamodules.
The standalone local REST projection uses the same Symbol Editor, exact snapshot reads and native text library publication. Studio/Chat/TUI consumer cutover remains outstanding.
Owner tests pending.

## Package boundary

`install.json`, `views/index.tmpl` and `views/view.tmpl` are required. Copy the complete directory. The view and installation relationships are local package definitions; shared CS, STATE, ViewEngine and other named runtime capabilities are external platform dependencies, not copied implementations. No unused routine or prompt is declared.

## Local REST SITE (fresh instance)

Select structured STATE, #SITE, #MM, #REST, EXP and the normal base library
bindings (#P user text RW and #P:system text RO). Then:

```cs
install metamodule prompt_editor
run.start prompt_editor:rest_save
run.start prompt_editor:rest_delete
```

Configure the ordinary local REST Expose with
`{"type":"rest","mode":"#","port":8888,"site":"#SITE:prompt_editor","rest_modules":["prompt_editor"]}`.
Start that selected instance via the existing expose.start command.
Existing installed package snapshots are not implicitly replaced; this is a fresh-instance increment.
System prompts remain read-only; user prompt text is not edited as JSON syntax.
The current native text adapter, STATE reservation, selected snapshot, CS and TER receipt own publication and completion. No new backend.
