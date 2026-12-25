# Jeeves in ordinary AIGMos WebEngine

One normal AIGMos BOOT, one Expose owner and the existing Q service. Do not
start a separate Coder instance, a standalone chat server or start-chat.sh.
The historical Coder composition is development evidence only.

## Owner setup (existing onboarded instance)

With Ollama running locally, select an exact installed model name:

```sh
python3 AIGMos.py --setup-chat jeeves_chat gpt-oss:20b
python3 AIGMos.py
```

The first command is an explicit owner configuration operation, not a second
runtime. It preserves unrelated existing configuration and history, selects
the model digest from local Ollama, adds the #SITE SQLite binding if needed,
and registers the stopped WebEngine instance `>jeeves_chat` in the same
config/exposes.json catalog. This explicit owner action also migrates a valid
legacy single-static catalog to named instances, retaining its identity,
effective endpoint and boot order (including implicit autostart). Invalid
legacy configuration is rejected before publication. It refuses to overwrite a differing selected
Q profile or Expose. Use --chat-context, --chat-max-tokens or --chat-port
if necessary. Default loopback port 80, context 8192. An existing named
Expose keeps its port unless --chat-port is explicitly provided.
No external dependencies or model download.

In the ordinary AIGMos console:

```text
install jeeves_chat
/expose
```

Select `>jeeves_chat` and start it (S). Alternatively enter
`expose.start >jeeves_chat`. Open **http://127.0.0.1** (or the configured port) on that machine.
The package installer writes its selected template to
`#SITE:jeeves_chat:index.tmpl`. Q is selected at BOOT by the explicitly
configured interactive package, not by opening a browser or untrusted input.
The same normal BOOT can serve other WebEngine instances at other endpoints.
History persists under `$Q:jeeves_chat:ch` in the normal STATE database.

## Boundaries

The initially supported interactive SITE projector is `<chat alias="default">`,
bound by the owning package's chat.json to the Jeeves role and exact input/history
symbols. The same renderer projects the selected SITE; no app-specific HTML or
arbitrary CS endpoint. The direct Q command is sufficient for the first turn.
The native package routine `routines/chat.cs` is installed as `&jeeves_chat:chat`,
with the event and runner `jeeves_chat:chat`. An explicit reinstall upgrades the
old view-only package. The browser still uses direct Q; connecting its submit
path to the runner, generic Chat Editor/Role/Bot editor and tool/MCP binding
are further work. The portable role copy is in the package; the historical `#ROLES:system:jeeves.role` remains the current
runtime address. No tool grants in this increment.

Q-free normal BOOT still excludes Q. Explicit local Q uses a narrow local
operator context without AC or IAM emulation. The protected Q path and its
live AC checks are unchanged; normal interactive SITE with active AC is not
yet wired and is rejected, not downgraded. Loopback-only trusted local
processes can access the selected HTTP chat endpoint. No TLS bearer
credentials are sent to it. Do not bind it to LAN or expose it via a proxy.

Owner test: `test build`, then install, start Expose and send two turns.
Verify history after closing and reopening the same normal instance.
No tests were executed by the coding bot.
