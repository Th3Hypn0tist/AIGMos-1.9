# Provider Alias Editor MetaModule

The alias identifies a selected provider adapter, not model weights or the chat
queue. The model pin and budgets belong to each chat's separate model selection.
The existing Q owner owns adapter configuration; this package owns the reusable
provider-alias panel definition. It owns no shadow registry, routines, prompts,
credentials or memory. Provider configuration is an offline operator capability,
not a CS/bot operation.

The shared WebEngine projector is available within Jeeves and as a separate
`<provider_alias id="providers" alias="default">` panel in an interactive #SITE
that selects that chat. The separate panel can only project the selected alias
inventory; it cannot send chat commands or mutate the Q owner. It prepares the
explicit offline owner command. Studio's general editor composition still needs
to be wired to this projector.

Current adapters: Ollama loopback (port 11434 by default). Stop AIGMos before
using `python3 AIGMos.py --q-provider homebrain 11435`; the next BOOT selects
the alias. `--q-providers` lists configured aliases. In chat Model settings,
select the provider and an installed model separately; that applies live.
No arbitrary endpoints, cloud provider, implicit model downloads or credentials.

The legacy owner format remains readable. The first explicit provider edit
migrates the same config/q.json owner to version 2 with separate providers
and profiles maps; the latter preserves existing CS/queue defaults. No
automatic migration at BOOT. The current editor supports add/update; alias
deletion is deferred until installed and saved references can be audited.
