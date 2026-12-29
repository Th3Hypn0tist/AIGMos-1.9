## Canonical BOT storage (2026-12-27)

New installs require the selected SQLite `#BOT` mount via existing chat setup. The owner definition is `#BOT:jeeves_chat` and completed history is `#BOT:jeeves_chat:chat`. The native routine selects that root; the older `$Q:jeeves_chat` selector remains an explicit Q alias, not a storage address. Legacy installations must stop AIGMos and run `python3 AIGMos.py --migrate-chat-storage` before restarting. Older historical instructions below are retained for context, not active storage guidance. Existing SITE snapshots and routines require the ordinary explicit package upgrade with local-edit protection.

## Current OneShot composition

The primary SITE selects chat navigation, actual context, the completed history SymbolViewer, compact prompt selection, literal Send and explicit human Run CS. Model settings are a separate optional page using the generic Chat Settings projector; shared memory is a native BOT-only SymbolViewer of `#BOT:SM`. Existing structural editor pages remain until operator acceptance of the Studio replacements. New installations explicitly bind `#P:system:system_definition` and `#P:system:roles:jeeves`; existing owner-admitted definitions are not silently replaced (use Chat Editor to select these refs). New prompt files must be present in the selected System Library. For existing installed SITE snapshots stop Expose and run `install jeeves_chat site`; local edits are protected.

## Current workspace update — 2026-12-26

Three-column .tmpl with selected chat navigation, independent Context Meter,
SymbolViewer and CS Panel, and active model settings. Editor pages are separate
SITE pages. Existing clean published SITE snapshots update only via explicit
`install jeeves_chat site` with Expose stopped; local modifications are not
overwritten. The previous chat history and role binding remain unchanged.
See development/coderunner/ONESHOT_IMPLEMENTATION.md in AIGMos SSOT.

# Jeeves Chat MetaModule

This package selects the existing plain Q chat capability with the portable
System ROLE Jeeves. The installed SITE root is `#SITE:jeeves_chat`. WebEngine
uses the shared chat projector, not a separate app or runtime. Chat history
`$Q:jeeves_chat:ch`, input `$jeeves_chat:input`, optional future memory
`$jeeves_chat:memory` are package-owned. The boot model defaults come from the
existing Q owner `config/q.json` (default); the chat owns the independent model
selection `$jeeves_chat:model`. No tool/MCP grants are selected. The package installs the native chat routine,
runner and event; the current web chat projector still uses the direct Q turn.
Tools and routine loops remain explicit bindings, not implicit permissions.

Install via `install jeeves_chat` in normal AIGMos. The named loopback
interactive WebEngine instance `>jeeves_chat` must select this SITE root
in the existing Expose owner. Select it in /expose and start it. The active
AC implementation is unchanged; this initial local projection is AC-free
and cannot be used with AC enabled. No separate process is required.

The `roles/jeeves.role` file is the exact portable provisioning copy of the
shared System Library role; the chat selects the library reference, not a
second role identity. `routines/chat.cs` is the package-owned one-command-per-line routine source.
`install jeeves_chat` publishes `&MM.jeeves_chat.chat` and binds the runner and event
`jeeves_chat:chat`. An explicit reinstall upgrades the former view-only record
without replacing its SITE or chat history. To exercise the runner from CS, set
`$jeeves_chat:input`, run `run.start jeeves_chat:chat`, then
`event.emit jeeves_chat:chat`. Do not send through the browser concurrently.

## Model, context and prompt controls

The shared chat projector uses a three-area workspace: navigation, scrolling
conversation and run settings. A single-chat SITE suppresses duplicate page
chrome when its title equals the selected role; the role is still identified in
the conversation. The composer uses a neutral message placeholder. It exposes the active model/provider
via a searchable local model picker; choose a configured provider, filter by
name, family, parameter size or quantization, and click an installed variant.
Reported size and quantization come from the provider inventory; missing
metadata is not estimated. Selection applies to the next admitted turn with
the current token budgets, without a restart or history reset. Context and
output limits are separate explicit controls in Run settings. No model download,
remote catalog, sampling preset or GPU monitor is implemented by this increment. The selection is persisted in the chat's ordinary STATE:
`$jeeves_chat:model` = {provider, model, digest, num_ctx, max_tokens}.
The server resolves the digest from the selected provider inventory; the
browser cannot supply a provider endpoint or a pin. Each admitted turn
snapshots its exact profile. Invalid selections leave previous selection intact.

**Provider aliases** lists existing provider definitions and prepares the
explicit offline owner edit. Stop AIGMos and run for example:

    python3 AIGMos.py --q-provider local2 11435
    python3 AIGMos.py --q-providers
    python3 AIGMos.py --q-models --q-provider-name local2

The first provider edit migrates the existing config/q.json owner to version 2
with separate providers and profiles maps; the old profile map stays valid as
boot fallback/CS queue defaults. Provider endpoints are currently loopback
Ollama ports only; no alias deletion or remote endpoints. Restart after an
owner endpoint edit. Chat provider/model switching among configured providers
does not require restart. The old four-field model selection continues to
mean the original implicit ollama provider.
`set $jeeves_chat:model null` explicitly returns to the boot default.
`--q-default-model` (legacy `--q-alias`) changes the boot fallback, not an
existing chat override. Separate load and generation profiles remain open.

The context meter uses native prompt_eval_count + eval_count against requested
num_ctx, not estimated text length or guaranteed next-turn count. Results are
correlated to request, provider, model and digest; model selection invalidates
the old measurement. Restart clears metrics. No tokenizer dependency.

Prompt controls opt in via chat.json prompt_scope. The package owns
`#P:jeeves_chat:<name>` and the selected reference `$jeeves_chat:prompt`.
The operator can create/edit/delete owned prompts, read the selected system
development prompt, and bind one prompt per chat. No generic library browser,
arbitrary CS, role mutation or tool grants; text is appended to the role
instruction at dequeue and never recursively expanded. Unbind before deleting.
For existing local checkouts, update package chat.json and restart AIGMos.

## Tool and MCP authoring

The shared Tool Editor and MCP Editor appear in the existing chat WebEngine
when the extended library mounts are selected. Each package owns its scopes
declared in chat.json: `#T:jeeves_chat:<name>` and
`#MCP:jeeves_chat:<name>`. List/load/save/delete act only on a single owned
document through existing CS and LIB. New Tool V1 drafts use an inactive
read-only example; system/other package addresses cannot be selected here.
The MCP editor saves an explicit loopback endpoint and a list of selected tool
names. Discover tools invokes only the existing manual initialize,
initialized and tools/list operation; applying discovered names only edits a
draft until explicit Save. No tools/call, model tool grants or implicit
execution have been added.

Existing older installations with only the base library mounts can stop
AIGMos and run `python3 AIGMos.py --setup-editors`, then restart. This is
an explicit owner action, not an automatic BOOT migration. A separate
installation root also needs the updated chat.json. Authoring is available
locally or in explicitly selected trusted LAN mode, never public sharing.


## Shared chat actions

The selected `chat_actions` template panel uses the generic Chat instance projector;
Jeeves is the first consumer, not a dependency for other chats. It links only to
the selected instance's actual projected panels. Optional `export="true"` enables
local JSONL, CSV, Markdown and HTML downloads of its completed history. Omit the
attribute to disable export. No new tool grants. Existing SITE installations use
the normal explicit `install jeeves_chat site` migration; local edits are protected.
