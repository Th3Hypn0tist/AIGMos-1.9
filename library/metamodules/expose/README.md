# Expose — ordinary local management MetaModule

This package owns the published #SITE:expose template, one status expression and two native CS routines. The ordinary AIGMos instance and HC.EXPOSE remain the only runtime/lifecycle owners. The generic REST list panel renders the actual status rows and sends only the selected identity as JSON to exact module-owned event bindings. The panel declares no CS commands and never calls a backend dispatcher.

## Explicit local setup

Use the existing base definition mounts, #SITE and #REST SQLite mounts with distinct files, and configured EXP LIB directory as documented in development/coderunner/EXPOSE.md. In the existing config/exposes.json instances catalog add (merge, never replace your configuration):

```json
">expose_manager": {
  "type": "rest", "mode": "#", "port": 8887, "bind_ip": "127.0.0.1",
  "site": "#SITE:expose", "rest_modules": ["expose"]
}
```

With explicit boot_order:[] (or keep the other owner-selected instances), run from local CS or boot.cs:

```text
install metamodule expose
run.start expose:start
run.start expose:stop
expose.start >expose_manager
```

Open http://127.0.0.1:8887/ directly on the host. Refresh shows current inventory. Start/Stop use local lifecycle only; HTTP response acknowledges event admission, not completion. Refresh after TER processes the command. No invitation/password transport via REST. Sharing mode and one-time invitations remain in trusted local CS (including /expose console), as do owner configuration and boot order setup. Existing terminal /expose is a separate presentation of the same selected Expose commands, not a second listener or dispatcher.

Read binding: GET /rest/expose/status -> ?REST:expose:status -> expose.status.
Action bindings: POST /rest/expose/start or /rest/expose/stop writes #REST:expose:start/stop and emits the corresponding installed event. Routines resolve that one identity through the existing restricted getter and execute the same Expose commands. No request-body-selected CS or LAN/PUBLIC sharing grant. These input slots follow the existing REST write/event admission semantics; do not treat them as independent durable queues.

Owner acceptance pending. No new dependencies or CS commands. Other panel migrations are separate worklist entries.
