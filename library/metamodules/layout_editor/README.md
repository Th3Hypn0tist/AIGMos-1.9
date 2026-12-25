# Layout Editor

Independent System Library original: `system/library/views/layout_editor/view.tmpl`.
The same existing installer supports `install layout_editor`, using the
explicit v2 plan. This selects the view snapshot, not new runtime code.
The existing /layout host selects the installed snapshot when available.
The explicit published studio.tmpl override and pre-install bootstrap
retain their existing behavior.
No System file is modified by publishing a #SITE candidate.
