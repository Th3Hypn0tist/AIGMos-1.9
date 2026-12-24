# System routine inventory — CodeRunner vertical

Status: UNLOCKED working inventory, 2026-12-24. Names are proposed logical routine IDs,
not claims of executable implementation or new canonical CS operations.

One file per owner in `system/library/routines/`; each contains multiple named routines.
The first dot-separated segment identifies the owning module, later segments identify
the operation hierarchy. Extension is physical only. Use existing CS, TER, QC, STATE,
DWH and AC; bind arguments and roles, not code in the runner. Editor projections call
these routines. Do not publish empty runnable lists or grant authority through a name.

## chat.json

- chat.session.list
- chat.session.create
- chat.session.get
- chat.session.close
- chat.history.get
- chat.history.summarize
- chat.history.clear
- chat.message.send
- chat.message.regenerate

## tools.json

- tools.definition.list
- tools.definition.get
- tools.definition.create
- tools.definition.update
- tools.definition.delete
- tools.definition.generate
- tools.arguments.get
- tools.arguments.update
- tools.schema.get
- tools.invoke

## roles.json

- roles.definition.list
- roles.definition.get
- roles.definition.create
- roles.definition.update
- roles.definition.delete
- roles.definition.generate

## routines.json

- routines.definition.list
- routines.definition.get
- routines.definition.create
- routines.definition.update
- routines.definition.delete
- routines.definition.generate
- routines.master.role.bind
- routines.step.add
- routines.step.remove
- routines.step.move
- routines.step.role.bind
- routines.step.arguments.bind
- routines.run.start
- routines.run.stop
- routines.run.status

## mcp.json

- mcp.instance.list
- mcp.instance.get
- mcp.instance.create
- mcp.instance.update
- mcp.instance.delete
- mcp.instance.tools.list
- mcp.instance.status.get

## metamodule.json

- metamodule.definition.list
- metamodule.definition.get
- metamodule.definition.create
- metamodule.definition.update
- metamodule.definition.delete
- metamodule.definition.generate
- metamodule.routine.bind
- metamodule.role.bind
- metamodule.tools.bind
- metamodule.mcp.bind
- metamodule.backend.bind
- metamodule.mount.bind
- metamodule.mount.unbind

## q.json — first backend

- q.model.list
- q.profile.list
- q.profile.get
- q.profile.create
- q.profile.update
- q.profile.delete
- q.inference.status
- q.inference.cancel

## Composition notes

- Chat Type Editor projects chat MetaModules: history, Q, roles, tools, MCP and one locked routine.
- The Routine Editor is one reusable projector, with full / embedded / compact presentations.
- Routine master role and step roles are distinct bindings. Role binding is not an AC grant.
- Generated tools, roles, routines and MetaModules are drafts; generating is not installing or running.
- Mutations and destructive operations such as history clear require their actual selected CS/AC boundary.
- System tool library initial candidates: deterministic math; timedate.now, timedate.format,
  timedate.convert, timedate.diff, timedate.add. These are tool definitions, not duplicated
  System routine names. No unrestricted eval or shell.
- Scope, exact arguments/outputs and mapping to existing CS must be resolved per vertical.
  Do not invent a second runner or rename existing canonical roots without reconciliation.

## Owner correction — tool roots and precedence

Physical paths and symbolic roots (case-sensitive as specified):

| Owner | Definition directory | Example symbol |
|---|---|---|
| System | `system/library/TOOLS/` | `#TOOLSsystem:math` |
| User | `library/TOOLS/` | `#TOOLS:mytool` |

System and user definitions are distinct namespaces. A user definition cannot shadow,
replace, delete or otherwise write into `#TOOLSsystem`. Identical leaf names do not
establish precedence or fallback. Ownership and the write boundary are enforced by the
actual adapter/selected AC path, not by the user interface. System tools are selectable
only through the installed composition and its permissions.

This is the owner's target naming decision. Existing runtime `#T:system:...` and
lowercase tool roots are still in place; reconcile them explicitly before migrating.
No automatic aliases, override behaviour or parallel registry.
