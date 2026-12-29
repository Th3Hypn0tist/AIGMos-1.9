# Symbolic Memory

Independent MetaModule. `install metamodule symbolic_memory`, then
`/memory <project>:<key>` (e.g. demo:architecture).
F2 writes an explicit JSON value using ordinary CS and persistent STATE.
No separate store or KE dependency. Exact address:
`$project:<project>:memory:<key>`. Inspect with ordinary get/ls; clear
an individual entry by explicit delete. No automatic cross-project
lookup, chat history copying or context injection. This is local operator
authoring; project membership, live AC scopes and chat resource binding
remain to be integrated.

## Package boundary

`install.json` and `views/view.tmpl` are both required. Copy the complete directory. The view and installation relationships are local package definitions; shared CS, STATE, ViewEngine and other named runtime capabilities are external platform dependencies, not copied implementations. No unused routine or prompt is declared.
