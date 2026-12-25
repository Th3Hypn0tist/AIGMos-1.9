# Studio — recursive table layout editor

UNLOCKED development, owner tests pending. One ordinary AIGMos instance.
The keyboard-operated terminal layout editor is itself a .tmpl composition.
It uses the existing View host, parser, layout planner and local CS publication.
Authenticated WebEngine/DWH wiring is still subsequent work.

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
/studio index.tmpl
```

The existing import replaces its selected target tree; do not reimport this
seed on a populated site. On installations with a separate root, copy the
selected seed to that installation first or use the draft workflow below.
No source-file write is implied by STATE publication.

## Studio editor

Start in normal CS:

```text
/studio index.tmpl
```

The left pane is the actual recursive table tree; a layout contains rows,
rows contain cells, and a cell contains panes or nested rows. The middle pane
uses shared `plan_layout` geometry (non-executing placeholders); the right
pane lists selected panel types and their declared parameters.

| Key | Action |
| --- | --- |
| Up / Down | Select tree node |
| R | Insert row into layout/cell, or after selected row; type panel type and Enter |
| C | Insert cell into selected row, or after selected cell; type panel type and Enter |
| A | Insert panel into selected cell, or after selected content |
| + / - | Adjust selected row height / cell width by five percentage points |
| [ / ] | Reorder selected sibling |
| M / V | Mark selected panel, then select target cell and move |
| E | Edit parameter as `key=value`; empty value removes optional parameter |
| D / U | Delete selected subtree / undo last structural edit |
| O | Open selected template by root-relative path |
| N | New template: `path.tmpl explicit-page-id` (omit ID for fragment) |
| S | Save and validate the single draft slot, not publication |
| P, P | Explicitly validate and publish to selected #SITE |
| Esc | Return to CS (twice if edits are unsaved) |

Use `/studio path.tmpl draft` to explicitly reopen the single saved draft
as that selected path. The current palette contains only the actual selected
console bindings and Studio panes; arbitrary new symbol binding behavior is
not implemented. Syntax of other existing panels remains intact but they
cannot be added or their undeclared parameters changed. Source templates
containing includes are not flattened or edited in this first editor;
open the included fragment source independently. Preview is geometry,
not live target execution.

The editor bootstrap is `site/studio.tmpl`. The loader uses the selected
published `#SITE:studio.tmpl` when present, otherwise the bundled seed.
Studio can open its own source with `/studio studio.tmpl` when selected;
its live host requires exactly the five declared Studio parts. Existing
sites are never reimported automatically. If an old site needs the editor
seed explicitly, copy its exact source into the draft slot and publish
`studio.tmpl` via the existing commands; the bundled fallback works without
that publication.

## Draft and preview through CS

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

From normal CS: `test build` (includes BUILD.studio_layout, BUILD.site_local and BUILD.real_closure),
then `test boot`. The coding bot did not run these. This is the first terminal graphical layout editor. Browser rendering and
authenticated editing over WebEngine remain open.

## Shared authoring projection

Normal local CS: `site.edit {"raw":"<layout><row><monitor id=main target=\"|\"></row></layout>"}`
returns a private editor projection without saving anything. The optional
action object modifies the supplied draft, not #SITE. See the latest
GUI_ARCHITECTURE.md for exact operation fields. Save/publish still use
the existing $studio:draft and site.publish.

The selected browser renderer candidate is web/renderers/layout.js, at
the normal WebEngine module URL /app/studio/renderers/layout.js when
explicitly selected by a protected host. It is not yet a live browser
route. It uses the same seed and draft projections and shared WebEngine
layout mounting. There is intentionally no anonymous write endpoint.

The same private `site.open <path.tmpl> [draft]` payload now drives TUI
and the selected browser renderer. Save uses `site.save <JSON>`, with
exact path/raw fields; invalid candidates do not overwrite the draft.
`site.publish <JSON>` publishes the exact confirmed text without
reading or replacing the shared draft slot. The older path-only command
still publishes the saved draft. The selected StudioActions bridge is
ready to be composed with live authenticated BOOT ingresses; no public
browser route has been enabled yet.


## Static WebEngine display (owner verification pending)

After publishing the root and desired .tmpl pages, stop AIGMos and edit
the existing `>webengine` entry in `config/exposes.json`, e.g.:

```json
">webengine": {"type":"webengine","site":true,"bind_ip":"127.0.0.1","port":8080}
```

Preserve the other instances and boot_order. For a trusted LAN preview,
replace bind_ip with the actual private interface address. The selected
#SITE mount is required; wildcard/public binds are rejected for this
mode. This HTTP display has no login or TLS and is not an authenticated
editor. Every published page's label, literal text and panel IDs will be
visible to clients that can reach it. Select only non-sensitive content,
restrict the port to the trusted LAN, and never forward to the internet.
Protected panel actions will require separate OTP/TLS ingress.

Start normally, then in CS:

```text
site.tree published
expose.start >webengine
```

Open http://127.0.0.1:8080/ (or your selected LAN address). Navigate the
derived site; nested layouts use the existing WebEngine renderer.
Unbound panel slots display their IDs; they are not yet interactive.
After publishing changes, `expose.stop >webengine` then
`expose.start >webengine` refreshes the static snapshot.
The normal default without site:true is unchanged. Test build/boot
locally; the coding bot did not execute either test or the server.
