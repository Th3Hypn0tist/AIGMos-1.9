# MetaModule view selection — UNLOCKED development contract

Existing local `install <package>` is the only publisher. Existing v1 plans
remain unchanged. View-capable plans explicitly use version 2 with exactly:

```json
{
  "module": "routine_editor",
  "version": 2,
  "routines": {},
  "prompts": [],
  "events": {},
  "runners": {},
  "views": ["view.tmpl"],
  "components": []
}
```

Package identity is local, not a canonical DWH identity. The physical
source is `library/metamodules/<module>/views/<name>.tmpl`. View names are
exact simple filenames. Components are exact previously installed local
package identities, no implicit install, discovery, import or grants.
A composite's .tmpl includes component templates by root-relative
`<include src="routine_editor/view.tmpl">`, using the existing resolver.
The composition itself is defined in .tmpl, not a second GUI model.
A package may own zero routines in v2.

The installer reads only declared original files, validates the selected
composition via the shared ViewEngine resolver, and retains exact .tmpl
snapshots inside the existing installed STATE record, analogous to the
existing admitted routine arrays. Identical reinstallation is idempotent;
a changed original/plan is rejected until explicit migration is defined.
No new catalog, mount, runtime, scheduler, claims of canonical identity or
authority. The existing #METAMODULE:CATALOG DWH projection remains separate
and unchanged. There are no new WebEngine routes.

`installed_views(records, module)` returns only that package and its
explicit transitive selected view dependencies. No filesystem reads on
display/restart. View provider factories are still selected by the trusted
host; syntax validity alone does not establish a live pane/action closure.
The current /routine and /prompt host uses installed views; /layout retains
its existing SITE published override and pre-install bootstrap; otherwise
it selects the installed Layout Editor snapshot.

Owner remains responsible for local test execution. Test
BUILD.metamodule_views adds synthetic fixture composition, explicit
dependency and cycle rejection, idempotency, exact source snapshot and
restart checks. No full-suite ready declaration: live multi-editor binding,
ROLE/BOT, TOOL/MCP, project/chat memory, Q, and protected Expose are pending.

## Package ownership correction (2026-12-25)

A MetaModule is a directory containing all its owned definitions, not a view or pointer to a global file. The existing install.json describes selection; package views are required on disk. Existing System Library view copies are provisioned compatibility/bootstrap definitions and must match the corresponding package sources. The Coder package also carries its existing routine, prompt and role originals; v1 still admits only the existing named symbols, with matching provisioned System Library copies. A platform CS/STATE/ViewEngine dependency or explicitly installed component is not a package-owned definition. Nothing is implicitly admitted by adding files. Exact installed snapshots are unchanged by this physical source-path correction. No migration needed for identical already installed snapshots; other plan changes still require explicit migration. Owner tests pending.
