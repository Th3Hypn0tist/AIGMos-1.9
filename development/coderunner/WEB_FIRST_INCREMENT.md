# Web-first Studio local authoring increment (UNLOCKED)

The normal WebEngine Expose supports explicit local authoring selection. This is a trusted **single-machine** operator mode, not IAM/AC-authenticated remote authoring. Public `site:true` remains detached/read-only; never combine it with authoring and never bind authoring to LAN/wildcard. The existing cooperative LocalRESTBinding serves selected assets and exact document routes in the normal BOOT scheduler. No new CS head or editor-specific HTTP server. The only write operations are fixed existing CS commands; no arbitrary commands, model execution, install, publication, or tool invocation over HTTP.

## Owner setup
Use a matching normal installation with the full authoring library bindings and #SITE SQLite binding (see studio README).
Copy whole package directories if using a separate installation root. Install the six editors, then studio:
```
install layout_editor
install routine_editor
install prompt_editor
install tool_editor
install mcp_editor
install symbolic_memory
install studio
```
Already installed identical plans are idempotent. Explicitly migrate differing installed plans; do not erase STATE.
Stop AIGMos, merge an available loopback WebEngine entry into config/exposes.json (preserve other instances):
```json
">webengine": {"type":"webengine","bind_ip":"127.0.0.1","port":8885,"authoring":true}
```
Keep boot_order manually selected (e.g. empty for manual startup). Launch python3 AIGMos.py, then `expose.start >webengine` or /expose S. Open http://127.0.0.1:8885 on the **same machine**.

Each selected installed component owns a web.json document selection: title, existing view body ID, mode and exact target. Change the selected target in the trusted local package file while stopped, then restart the Expose. No client-selected symbolic addresses. The browser uses the actual installed component .tmpl snapshots and shared WebEngine panel layout; tabs derive from studio's existing component order. Layout source draft saves via site.save (publication stays explicit and local); routine text is one CS line per row while the current #R adapter still stores arrays. Tool/MCP write through existing validation commands; Symbolic Memory targets $studio:memory:architecture, not the global store. Prompt and routine defaults are user-library studio.example. No model invocation, Chat, Role/Bot authoring, layout visual editing, MCP discovery or TLS/IAM/AC remote integration in this increment. Trusted local processes can access the opt-in loopback endpoint.

## Native routine correction
Owner format is & = .cs, one command per line, cp, event.emit retained. Current BASIC registry has state.copy but not cp; #R adapter is JSON. The two Coder .cs candidates are stored in the owning packet but intentionally not selected by the old install plan. Do not execute/admit them until native cp and .cs import/provisioning are migrated, with explicit migration of old persisted routines. No alias or parallel native command was added. Existing runtime and stored data were not silently changed.

## Verification
Owner: test build, test boot, test all; then browser open/load/save/refresh for all six selected documents; verify ordinary public WebEngine still denies writes. No test execution during implementation.
