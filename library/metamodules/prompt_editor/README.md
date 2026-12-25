# Prompt Editor

Independent local View composition selected by the ordinary CS host.
Original view: `system/library/views/prompt_editor/view.tmpl`.
After explicit System Library provisioning, use `install prompt_editor`,
then `/prompt <exact library name>`. For a system original, use
`/prompt system:<name>` (read-only). List via `ls #P` or
`ls #P:system`. F2 / Ctrl-S saves a user definition, not an
installed routine; Esc returns. The shared editor uses selected CS and
the existing text library; no inference.
The install command selects a snapshot using the shared v2 plan.
For a separate installation root, explicitly provision the matching
System Library and copy the package install.json into library/metamodules.
Protected web projection and full Studio composition remain outstanding.
Owner tests pending.
