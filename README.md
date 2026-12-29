# AIGMos 1.9

A modular reference implementation of the AIGM architecture. AIGMos composes functionality from explicit, reusable system mechanisms rather than building a separate application runtime for every use case.

> **Reuse the system's mechanisms whenever possible. Compose first; extend only when an existing mechanism cannot satisfy a documented requirement.**

This README describes the **target architecture** of the active coderunner branch, not a claim that every target capability is implemented or accepted.

## Mechanism catalogue

| Mechanism | Responsibility | Reuse for |
|---|---|---|
| INPUT / CS | Admitted input and command parsing/execution | Interactive control, commands, routine steps |
| STATE | Symbolic data access through selected adapters | Configuration, application data, results, histories |
| TER | Trigger → Event → Runner; execution lifecycle | Automation, ordered work, asynchronous operations |
| EXPOSE | Selected external interface lifecycle | REST, WebEngine and other explicitly selected transports |
| EXP | Restricted result-producing CS expression | Read-only projections, REST GET |
| Q / QC | Conversational / stateless inference | Chat, decisions, AI stages |
| System Library | Reusable native commands, routines, prompts and components | Shared behavior rather than copied implementation |
| INSTALL | Validate and publish selected package definitions | Reinstallable MetaModules, operation registration |
| IAM / AccessCore | Process separation / authorization respectively | Explicit isolation and access checks |
| DWH / adapters | Selected structural and persistence boundaries | Storage and relational models |
| WebGUI / Style | Reusable presentation components and styling | Editors, selectors, panels, chat rendering |
| WebEngine | Host and project #SITE and STATE | Generic UI hosting without application-specific backend |
| MetaModule | Declarative composition of existing mechanisms | Applications, editors, automation, chat |
| Studio | Composition of editor MetaModules | Edit, customize and export compositions |

Hardcore contains INPUT, STATE, CS, TER and EXPOSE. Other facilities are selected according to build and configuration. No implicit dependency on optional components.

### Symbols and routines

| Symbol | Role |
|---|---|
| `#` | Hierarchical structured data |
| `$` | Flat named values |
| `&` | Independent ordered STATE arrays, including executable routines |
| `#R` / `#R:system` | Native `.cs` routine library (user RW / System RO) |
| `?` | Restricted expressions |
| `!`, `@`, `%` | TER definitions (see Model contracts for exact roles) |
| `>` | Expose identity |

Routines are OneShot sequences, one CS command per line, with nested routine calls. Use existing commands such as `get`, `set`, `cp`, `delete`, `ls`, `run` and `dispatch`; use the selected runtime's `help` for the actual admitted command inventory. System Library routines are reusable read-only definitions. Load the selected library routine into an active array with `cp #R:system:<name> &<name>`, then run `&<name>`. Library and active array are independent. MetaModule-owned active routines use the target prefix `&MM.<module>.`.

```cs
dispatch $selection #actions
```

Dispatch selects a single admitted CS line from an owner-controlled map. It is not a new workflow engine.

### Storage and integration catalogue

Select existing adapters according to the resource contract: MEM (volatile), SQLite (persistent key/value), FILE and LIB (file/library resources), PSQL (relational key/value), PSQL CW (typed canonical models). Inference and integration adapters include Ollama, OpenAI-compatible and compatible SSE, IAM HTTP and AC MAC. Selection and availability depend on build/configuration; adapter presence in source does not imply runtime admission. Do not bypass STATE, DWH, owner validation or authorization with direct storage access.

## REST operation catalogue (target)

These are REST operations, **not additional CS commands**. Each MetaModule registers only the operations it uses. Native behavior is shared; explicit custom behavior can select an owned routine. Validation is independent and reusable.

| Family | Operations |
|---|---|
| Navigation | list, browse, open |
| Editing | new, edit, save, delete |
| Transformation | copy, move, rename, reorder |
| Retrieval | search, replace |
| Integrity | validate |
| Synchronization | refresh |
| Exchange | import, export |
| Transport | play, pause, stop |

One owner-controlled JSON is both the REST registration source and dispatch action map:

```json
{
  "open": "get $example:document",
  "save": "run &MM.example.save",
  "delete": "run &MM.example.delete"
}
```

Target address: `#MM.<instanceid>:operations` or `#MM.<iamid>.<instanceid>:operations`. The implemented local package path uses `rest_operations` for this map and `rest_resources` for each POST's explicitly selected exact storage targets (for example `{"save":["$example:document"]}`). Select shared `#MM`, `#REST` and EXP owners before installation; no dynamic mount creation. INSTALL publishes the map and derives the existing EXP/TER definitions. GET remains restricted EXP and rejects changed map projections; POST uses the map-selected CS line in the admitted TER snapshot. The existing dispatch command can consume the same protected map. A resource reservation spans POST admission through terminal execution; conflicting POST returns HTTP 409 before writing. No payload-selected arbitrary CS, new scheduler or automatic retry. The separately selected direct-event transport contract is retained for existing dynamic service targets; a listener cannot mix direct-event and map POST bindings. Custom routine effect scope, IAM-qualified map installation and owner-run acceptance remain open.

## Module and composition boundaries (owner clarification 2026-12-29)

Contract: `developer/contracts/AIGMos_1.9_Module_Composition_Boundaries_v0.1.0.json`.

- MCB-001: SystemModule and UserModule provide mechanisms; MetaModule composes admitted mechanisms. MetaModule is not a fifth code dependency class. Preserve Core, System, AIGM User and User dependency classes and command/input/adapter/backend/panel primitive types.
- MCB-002: BOT is a native system mechanism. Jeeves Chat is a MetaModule composing BOT, Q, CS controller, ChatViewer and existing STATE, TER, REST and presentation facilities; each retains its existing owner.
- MCB-003: UserModules are separate executable extensions admitted through existing manifests, build selection and dependency rules. AIGM User and User remain distinct. MetaModules may select admitted native or extension capabilities through public interfaces; no implicit grants or private imports.
- MCB-004: Compose first. Reuse existing mechanisms whenever possible. MetaModule owns declarative definitions, CS routines, operation selections, symbolic bindings, optional schema/relations, templates and style, not a private application runtime. Missing capabilities belong to the appropriate mechanism owner.
- MCB-005: Native #BOT remains native. MetaModule-specific data uses shared #MM namespace. If BOT were a MetaModule it would be #MM.BOT. This example does not settle general module/instance grammar. Preserve approved #MM.<instanceid>:operations and IAM-qualified form.
- MCB-006: One shared mount mechanism selects storage. No per-instance or IAM mounts/adapters. IAM separates processes only; AccessCore authorizes. Preserve &MM.<module>. routine prefix and shared library references. No parallel resolver or fallback.
- MCB-007: Studio composes editor MetaModules. Export reinstallable mechanism definitions separately from user data. UserModule source development and admission are distinct workflows, not implicitly authorized by MetaModule INSTALL.
- MCB-008: INSTALL prepares definitions only. Shared operations JSON serves REST registration and dispatch. GET uses restricted EXP; POST uses TER and resource BUSY lifecycle. No new runtime or dependency solely for composition.

Audit actual owners and dependencies before removing redundant implementation paths. Continue central resolver and BUSY audit. Documentation only.

## MetaModule and Studio

A MetaModule selects existing commands, owned routines, operations, symbolic bindings, panels and optional schema with relations. Presentation uses .tmpl, WebGUI and optional style overrides. It does not introduce its own backend merely to implement application behavior.

Studio is itself a composition of editor MetaModules. The Symbol Editor/Viewer projects existing STATE data; specialized editors reuse the same native mechanisms. Routine Editor projects actual CS lines and nested routine calls, not a second executable graph. Users may customize instances, export their mechanism as a reinstallable package, and reinstall the original library package. User-data export is separate.

Chat composes CS controller and ChatViewer. CS controls one or more selected chats with distinct histories; ChatViewer renders history, Markdown, tables, copyable code, streaming and thinking. Q executes inference. BOT stores scope references, not copied tool collections:

```text
#BOT.jeeves:T   = #T:jeeves
#BOT.jeeves:MCP = #MCP:jeeves
```

```cs
q #BOT.jeeves $input
```

Q resolves current scopes per invocation under existing access boundaries. Shared mount routing supports `#BOT.<instanceid>` and `#BOT.<iamid>.<instanceid>`; IAM ID is process separation, not a grant or ownership hierarchy.

## Owner decision — shared mount resolution (2026-12-29)

One common mount mechanism for all symbol families. Mounts select storage, not users, processes or instances. `#BOT.<instanceid>` / `#BOT.<iamid>.<instanceid>` and `#MM.<instanceid>:operations` / `#MM.<iamid>.<instanceid>:operations` distinguish logical instances within shared storage. IAM ID separates processes only; AccessCore remains authorization. No per-instance or per-IAM mounts/adapters, no dynamic mount provisioning by INSTALL, no restart solely to create an instance. Preserve explicit BOOT mount selection and sealed configuration. Refactor existing central resolver to support dotted instance namespaces consistently; no parallel routing or fallback. Verify full instance-qualified storage keys, exact segment boundaries, nested mount precedence, canonical resource identity and BUSY isolation, including aliases. The dotted mount resolver and local BOT address cutover are implemented; owner acceptance, remaining alias policy and IAM/AC BOT composition are still open. This supersedes the earlier dynamic mount provisioning question.

## Runtime lifecycle

1. Select and provision the required system mechanisms and mounts.
2. `install metamodule <identity>` prepares the named package and its declared component closure in dependency order; `install all` explicitly selects the complete local catalog. Neither command activates Exposes. Named installation requires the `metamodule` selector; the old untyped syntax is not admitted. `install module <identity>` requires the executable UserModule owner, which is not yet available.
3. Start required runners explicitly according to the selected composition.
4. Start a dependent Expose; declared prerequisites start first. Without a declaration, start REST Expose before WebEngine Expose.
5. Compose and customize through Studio; export mechanisms separately from user data.

This is the target sequence; consult current runtime documentation for supported setup and commands.

The Expose owner accepts an explicit dependency graph in `config/exposes.json`. For example, with both bindings already registered in `instances`:

```json
"dependencies": {
  ">studio": [">studio_rest"],
  ">public": [">public_rest"]
}
```

Starting a dependent starts its declared prerequisites in order, without restarting active bindings. An active prerequisite cannot be stopped while a dependent is running. Stopping a dependent does not stop its prerequisite. The graph does not install modules or infer REST bindings, and the complete Studio/public composition remains in development.

## Engineering rules

- Reuse existing native mechanisms and their owner boundaries before adding functionality.
- One definition, one owner, multiple consumers; no redundant registries, parallel dispatchers or copied scope collections.
- No legacy or fallback paths in the target implementation. Unsupported operations fail explicitly.
- No new dependencies merely for composition. Preserve locked contracts and declared dependency boundaries.
- Keep authorization separate from addressing and presentation.
- Verify actual code and contracts; documentation is not implementation evidence. Tests are run by the owner, not autonomously.

## Status and source of truth

Active implementation queue: [WORKLIST](development/coderunner/WORKLIST.md) and [HANDOVER](development/coderunner/HANDOVER.md). Normative boundaries: [Model](Model/README.md), [development contracts](developer/contracts/), [REST primitives](developer/contracts/AIGMos_1.9_REST_Operation_Primitives_v0.1.0.json), [BOT composition](developer/contracts/AIGMos_1.9_BOT_Chat_Composition_v0.1.0.json).

Open implementation gates include central shared mount resolution for dotted instance namespaces (no per-instance mounts), custom routine resource scope and remaining input-slot isolation, authenticated/qualified operation-map installation, remaining native operations, BOT/ChatViewer consolidation, MetaModule export and Studio composition. See [resource admission audit](development/coderunner/REST_RESOURCE_ADMISSION_AUDIT.md). Do not treat target examples as verified runtime syntax or completed features.

Current setup: [LOCAL_RUNTIME](development/LOCAL_RUNTIME.md). Historical foundation and platform roadmap: [development](development/README.md).
