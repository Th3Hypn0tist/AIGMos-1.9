## Native BOT composition (2026-12-26)

`bot.example.json` is an explicit ordinary owner-admitted Chat Editor definition for `#BOT:coder`, using the new plain System ROLE `#ROLE:system:coder` and ordered reusable system prompts. In a selected Q/#BOT installation, create the item `coder` in Studio Chat Editor and paste this JSON (or use ordinary `set #BOT:coder <JSON>`). It will appear as an independent chat in the selected generic navigation; history is `#BOT:coder:chat`. Select the task-specific `#P:system:bot:coder_runtime`, `coder_modules`, `coder_platform` or `coder_web` shard explicitly in the array, within the 32 KiB system-list bound. Shared memory is `#BOT:SM`, not a copy of Jeeves history. The older version-1 Coder installation stays Q-free; this example is not an implicit runtime grant or an install-time dependency. Existing Coder structured roles and old development composition are unchanged.

# Coder — first module-owned installation slice

This is a User MetaModule in the ordinary AIGMos instance, not a second runtime.
The System Library must have been imported/mounted by onboarding. An existing
installation without these mounts needs an explicit owner configuration
migration; do not delete or overwrite its config or existing data.

The module owns install.json. Use existing CS to install its two save services:

```text
install coder
run.start coder:routine.save
run.start coder:prompt.save
set $coder:routine:draft ["get $example"]
event.emit coder:routine.save
set $coder:prompt:draft "Prompt draft"
event.emit coder:prompt.save
get #R:coder.draft
get #P:coder.draft
run.validate #R:coder.draft
```

Wait for the appropriate $coder status to reach "saved" before reading its draft.
The library definitions are not live & routines before installation. Only
the two selected save arrays become & routines; user drafts are not admitted
or executed. The event bindings have no trigger. Runner start remains explicit.
Installation uses current local normal non-AC CP operator authority and is not
a remote or protected install API. State publication is not a crash-atomic
multi-write transaction; exact matching retries are supported, changed
definitions require explicit migration. No module uninstall is implemented.

Each editor has a module-owned .tmpl. The shared parser can derive geometry,
but an editor panel and authorized WebEngine projector must still be bound.
Studio is the first UI editor: a template editor which can subsequently
compose these two views and later the Chat Editor. No separate HTML pages or
standalone runtime. These .tmpl declarations are not claims of a working UI.

## Owned definition sources

`routines/`, `prompts/`, `roles/` and `views/` are part of this package.
The existing v1 install plan admits only its two named save routines and checks the named prompts through the provisioned System Library symbols. The other CodeRunner definitions are retained but are not automatically installed or selected. The matching System Library copies remain required by the existing symbol-based provisioning; keep them byte-identical. No implicit import or grant.

## Declarative composition review

WebEngine is the primary projection. Coder owns its definitions and symbolic memory; Chat binds the selected routine, prompt, role, bot, tools, MCP and memory. Shared operations are existing CS/TER primitives, not editor-specific runtime. See `composition-draft.json` for the machine-readable inventory and unresolved bindings. This is review documentation, not an installer input. The two existing save bindings remain unchanged; legacy routines are not admitted automatically. Shared save orchestration must be consolidated only where validation and authority are equivalent.

## Native routine source candidates

`routines/routine.save.cs` and `routines/prompt.save.cs` express the owner-approved native format, one command per line with `cp`. They are not selected by the legacy install plan. Current BASIC still selects state.copy; native cp and .cs admission require migration. Do not execute these candidates before that migration.

## Jeeves offline role

`roles/jeeves.role` is a portable plain-chat role; the existing Q loader pins its exact content. `routines/jeeves.chat.cs` is the native source, `routines/jeeves.json` is the current adapter representation. The optional existing authenticated Coder development composition selects the local Jeeves chat with `--jeeves`. No tools or automatic model actions; history is separate at `$Q:coder:jeeves:ch`. See [Jeeves setup](../../../development/coderunner/JEEVES.md). Normal non-AC Studio chat integration is still pending.
