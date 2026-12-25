# Studio — composite development MetaModule (UNLOCKED)

The existing layout authoring host is the Layout Editor, independently
reusable through the existing ViewEngine. Studio composition and the
remaining editors are being integrated; this is not full-suite admission.

## Local setup

Select the existing #SITE SQLite binding, with a distinct storage path and
structured STATE enabled. Start normally with `python3 AIGMos.py`.

Original protected templates:
- `system/library/views/studio/index.tmpl`
- `system/library/views/layout_editor/view.tmpl`

They are in the existing System Library import selection. The local
checkout's trusted View host reads the selected bundled originals; no
editor is loaded to create them. To provision an **empty** #SITE tree, use
the existing import command:

```text
site.tree
import.code system/library/views/studio/index.tmpl #SITE
site.tree
/layout index.tmpl
```

Do not repeat import.code on a populated site: it replaces the selected
tree. Existing installations are not automatically migrated. On a
separate installation root, explicitly import the matching System Library
before using its physical source path. Existing conflicting copies require
operator migration.

The /layout command opens the Layout Editor; historical /studio remains a compatibility entry. The
existing published studio.tmpl override is retained for compatibility;
otherwise its protected Layout Editor seed is used. It is not a dependency
of the composite Studio.

## Layout Editor controls

Up/Down select; R row; C cell; A panel; +/- resize; [ ] reorder;
E parameter; M mark/V move; D delete; U undo; O open; N new; S save;
P twice explicit publication; Esc return.

Each path has its own existing STATE draft, addressed as
`$studio:drafts:<relative path with slash replaced by colon>`, including
the .tmpl suffix. E.g. `$studio:drafts:index.tmpl`. The previous
`$studio:draft` value is not read automatically; if it is needed,
inspect it and explicitly save its text under the intended path.

```text
state.copy #SITE:index.tmpl $studio:drafts:index.tmpl
site.preview index.tmpl draft
/site index.tmpl draft
/site index.tmpl
/cs
```

`site.save {"path":"index.tmpl","raw":"..."}` validates the complete
candidate, then writes only that path's draft. `site.publish` accepts
the path or exact JSON source; it does not read other drafts or write
System Library files. Path isolation is not yet a multi-operator session
or stale-version check. No browser write exposure is introduced.

Static WebEngine: select site:true on the existing >webengine Expose
instance, with explicit trusted local/private LAN bind and port. Restart
the Expose after publication to refresh its detached geometry snapshot.
Public HTTP is read-only and carries no private bindings. Protected
OTP/TLS interactive actions remain unselected.

Owner verification: `test build`, `test boot`, `test all`. No runtime
tests have been executed by the coding bot.

The old `site/` package templates are historical migration sources, not selected originals.


## Development workbench (not the finished Studio)

With matching System Library provisioned, explicitly install in this order:

```text
install layout_editor
install routine_editor
install prompt_editor
install tool_editor
install mcp_editor
install symbolic_memory
install studio
/workbench index.tmpl example example
```

The two `example` names select independent #R and #P definitions. Existing
`/layout`, `/routine`, and `/prompt` still work independently.
F6 changes editor focus; the active editor's status is marked >. F2 saves
the focused Routine/Prompt definition; Layout Editor keeps its own S/P
controls. Esc closes the workbench, with confirmation if any editor has
unsaved changes. This is a local TUI vertical increment; do not treat it
as the complete Studio or protected browser interface.

**Import only the index.tmpl file**, not this System views directory:
workbench.tmpl resolves against installed component views rather than #SITE.

## Extended local authoring workbench

The additional three packages are selected explicitly in the install plan.
New onboarding provisions extended mounts. For an existing installation,
stop it, provision protected system/library/tools and user library/tools
and MCP directories, then add these exact bindings to the existing
state.bindings without removing other data:

```json
"#T:system": {"adapter":"lib","config":{"directory":"system/library/tools","mode":"R"}},
"#T": {"adapter":"lib","config":{"directory":"library/tools","mode":"RW"}},
"#MCP": {"adapter":"lib","config":{"directory":"MCP","mode":"RW"}}
```

The explicitly selected local workbench can open all six editors:

```text
/workbench index.tmpl example example analysis:compare filesystem:FS demo:architecture
```

F6 changes focus, F2 saves the selected definition or project memory,
F5 manually discovers the saved MCP instance. The original 3-editor
entry is retained. Changed installed Studio plans need explicit migration;
no reinstallation overwrites existing snapshots. Role/Bot/Chat and
protected browser integration remain pending. No owner tests run here.

## Package boundary

Copy the complete `studio/` directory, not just install.json. Its selected `views/` files are package-owned; `site/` and `web/` retain the existing migration/projector assets. The six other editor packages must be installed individually. System Library view copies remain provisioned bootstrap/compatibility originals, not the source read by `install`. No new package runtime or implicit imports.

## Web-first local authoring

See [setup and limits](../../../development/coderunner/WEB_FIRST_INCREMENT.md) in AIGMos-1.9. Explicit loopback-only authoring uses existing local REST, selected package web.json documents, installed .tmpl snapshots and shared CS/TER. Public SITE remains read-only. This is a fixed-document local authoring increment; no remote authentication or bot chat selected.
