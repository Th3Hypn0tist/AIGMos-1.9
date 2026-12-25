# Jeeves Chat MetaModule

This package selects the existing plain Q chat capability with the portable
System ROLE Jeeves. The installed SITE root is `#SITE:jeeves_chat`. WebEngine
uses the shared chat projector, not a separate app or runtime. Chat history
`$Q:jeeves_chat:ch`, input `$jeeves_chat:input`, optional future memory
`$jeeves_chat:memory` are package-owned. Model profile is selected by the
existing Q owner `config/q.json` (default). No tool/MCP grants are selected. The package installs the native chat routine,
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

The shared chat projector exposes the installed-model list (local Ollama only)
and prepares an explicit offline owner command. Stop AIGMos, run the command,
then restart. For example:

    python3 AIGMos.py --q-models
    python3 AIGMos.py --q-alias default gemma4:12b --chat-context 32768 --chat-max-tokens 4096

This repins the existing alias in config/q.json; it does not install a model
or reset chat history. Other alias settings are retained. The WebEngine never
writes protected config. Context is unknown until a measured turn; the meter
uses native prompt_eval_count + eval_count against requested num_ctx, not
estimated text length or a guaranteed next-turn count. Restart clears metrics.

Prompt controls opt in via chat.json prompt_scope. The package owns
`#P:jeeves_chat:<name>` and the selected reference `$jeeves_chat:prompt`.
The operator can create/edit/delete owned prompts, read the selected system
development prompt, and bind one prompt per chat. No generic library browser,
arbitrary CS, role mutation or tool grants; text is appended to the role
instruction at dequeue and never recursively expanded. Unbind before deleting.
For existing local checkouts, update package chat.json and restart AIGMos.
