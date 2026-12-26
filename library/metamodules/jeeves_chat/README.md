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
`install jeeves_chat` publishes `&jeeves_chat:chat` and binds the runner and event
`jeeves_chat:chat`. An explicit reinstall upgrades the former view-only record
without replacing its SITE or chat history. To exercise the runner from CS, set
`$jeeves_chat:input`, run `run.start jeeves_chat:chat`, then
`event.emit jeeves_chat:chat`. Do not send through the browser concurrently.

## Model, context and prompt controls

Open **Model settings** in the shared chat projector, choose an installed model
from the selected local Ollama provider and set the context/output budgets.
Select model applies to the next admitted turn, with no restart or history
reset. The selection is persisted in the chat's ordinary STATE:
`$jeeves_chat:model` = {model, digest, num_ctx, max_tokens}. The server resolves
the digest from installed inventory; the browser cannot select a provider
endpoint or supply a pin. Each admitted turn snapshots its exact profile.
An invalid selection leaves the previous selection unchanged.

The legacy Q owner config remains the boot fallback and the CS alias retains
its existing queue/command identity during this compatibility increment.
`set $jeeves_chat:model null` explicitly returns to the boot default.
`python3 AIGMos.py --q-models` and the offline `--q-alias` owner edit
are still available; offline repinning changes the boot fallback, not an
existing chat override. Provider Alias Editor and separate load/generation
profile schemas remain future work.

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
