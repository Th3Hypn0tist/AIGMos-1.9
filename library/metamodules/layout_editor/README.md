# Layout Editor

Independent System Library original: `views/view.tmpl`.
The same existing installer supports `install metamodule layout_editor`, using the
explicit v2 plan. This selects the view snapshot, not new runtime code.
The existing /layout host selects the installed snapshot when available.
The explicit published studio.tmpl override and pre-install bootstrap
retain their existing behavior.
No System file is modified by publishing a #SITE candidate.

## Package boundary

`install.json` and `views/view.tmpl` are both required. Copy the complete directory. The view and installation relationships are local package definitions; shared CS, STATE, ViewEngine and other named runtime capabilities are external platform dependencies, not copied implementations. No unused routine or prompt is declared.
