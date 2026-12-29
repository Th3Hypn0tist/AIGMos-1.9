# Routine Editor

Independent local View composition selected by the ordinary CS host.
Original view: `views/view.tmpl`.
After explicit System Library provisioning, use `install metamodule routine_editor`,
then `/routine <exact library name>`. For a system original, use
`/routine system:<name>` (read-only). List via `ls &` or
`ls &system`. F2 / Ctrl-S saves a user definition, not an
installed routine; Esc returns. The shared editor uses selected CS and
TER run.validate for command-head validation; no execution.
The install command selects a snapshot using the shared v2 plan.
For a separate installation root, explicitly provision the matching
System Library and copy the complete package directory into library/metamodules.
Protected web projection and full Studio composition remain outstanding.
Owner tests pending.

## Package boundary

`install.json` and `views/view.tmpl` are both required. Copy the complete directory. The view and installation relationships are local package definitions; shared CS, STATE, ViewEngine and other named runtime capabilities are external platform dependencies, not copied implementations. No unused routine or prompt is declared.
