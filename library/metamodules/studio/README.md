# Studio — local layout preview and publication increment

UNLOCKED development, owner tests pending. One ordinary AIGMos instance.
The seed is a .tmpl composition of the currently registered console panels,
not a new renderer. The actual graphical Studio editor and authenticated
WebEngine/DWH wiring are subsequent work.

## Explicit local setup

Stop the normal runtime. In the existing owner-controlled
`config/config.json`, add this member to `state.bindings`, preserving
all existing entries:

```json
"#SITE": {"adapter": "sqlite", "config": {"path": "site.sqlite"}}
```

Ensure `state.structured` is true. Use a distinct path, not state.sqlite,
setups.sqlite, config storage or a library directory. No automatic migration
or initialization is performed. Then start normally: `python3 AIGMos.py`.

In CS, inspect `site.tree`. **Only if the selected tree is empty**, seed the
site once from the ordinary in-place checkout:

```text
import.code library/metamodules/studio/site #SITE
site.tree
/site index.tmpl
```

The existing import replaces its selected target tree; do not reimport this
seed on a populated site. On installations with a separate root, copy the
selected seed to that installation first or use the draft workflow below.
No source-file write is implied by STATE publication.

## Draft and preview

```text
state.copy #SITE:index.tmpl $studio:draft
site.preview index.tmpl draft
/site index.tmpl draft
/cs
```

Replace the draft explicitly using existing CS (JSON-encoded .tmpl text):

```text
set $studio:draft "<layout id=studio title=Studio><row h=20><label id=title input='|:title'></row><row><monitor id=monitor target='|'></row><row h=15><cs id=cs target='|'></row></layout>"
site.preview index.tmpl draft
/site index.tmpl draft
site.publish index.tmpl
/site index.tmpl
/cs
```

`site.publish` writes only after the selected candidate validates, and does
not establish permissions or admit routines. The ordinary local CP host
currently renders only its selected console panel bindings; other panel
types may parse/project but cannot yet be opened as a live View.
WebEngine public HTTP remains read-only transport.

## Owner tests

From normal CS: `test build` (includes BUILD.site_local and BUILD.real_closure),
then `test boot`. The coding bot did not run these. This is a local preview/
publication backend and TUI shell; the graphical editor is not complete.
