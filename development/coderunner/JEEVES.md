# Jeeves — portable local ROLE

The single role definition is `library/metamodules/coder/roles/jeeves.role`. Its exact System Library copy is installed as `system/library/roles/jeeves.role`. The current pinned Q role loader uses the historical address `#ROLES:system:jeeves.role`; `#ROLE:jeeves` is the target naming, not a second alias. No personal data, chat logs, credentials or model weights are embedded.

## Quick local start

From the repository root, with Ollama running and an exact installed model tag:

```sh
sh development/coderunner/start-chat.sh gpt-oss:20b
```

Open https://127.0.0.1:8886, verify the local TLS certificate fingerprint printed
by the launcher, and enter the operator token printed by the existing Expose.
Jeeves is preselected in the single Chat Editor role selector. Connect and type
a message. The same command resumes the persistent installation at
`$HOME/.local/share/aigmos-chat/instance` without reinstalling definitions or
overwriting chat history. Only local Ollama is contacted. Use the same model
and context/profile parameters on restart. `PORT`, `OLLAMA_PORT`, `NUM_CTX`,
`MAX_TOKENS`, `TIMEOUT` and `AIGMOS_CHAT_HOME` may be specified explicitly.
For a different pinned model/profile, select a new AIGMOS_CHAT_HOME; existing
history is not silently migrated. The launcher reuses the Coder development
composition, rather than a new runtime or a second chat implementation.

## Local authenticated Coder development composition

Use an already installed local Ollama model and its exact digest. Follow the existing HTTPS Coder setup in EXPOSE.md for a local TLS certificate/key and a **fresh** installation root. Add **--jeeves** to the existing command:

```sh
PYTHONPATH=. python3 development/coderunner/expose.py \
  --root "$HOME/aigmos-jeeves-dev-1" --model "$MODEL" --digest "$DIGEST" \
  --bind 127.0.0.1 --host 127.0.0.1 --port 8885 \
  --cert "$TLS/cert.pem" --key "$TLS/key.pem" --jeeves
```

Open https://127.0.0.1:8885 after verifying the local certificate. Paste the temporary operator bearer token and select **Jeeves** in the Chat Editor role selector. The existing pinned model provider runs locally. No Internet connection is required once the checkout, runtime prerequisites and local weights are present.

Chat alias: `q.jeeves`; history: `$Q:coder:jeeves:ch`. The explicit REST event selects `coderunner:jeeves:chat`, its runner and the existing Q command; completed turns are stored in the dedicated STATE key. Other chats are isolated. There are no selected tools, automatic file operations or model-output execution. The native .cs source is included, with the current JSON routine representation used by the legacy Coder fixture. Existing installations are not silently migrated. For subsequent authenticated Coder sessions, repeat the same command with the same root, model/profile and workflow selection, adding `--resume`. This reuses the existing STATE and private policy stores without reprovisioning. Do not delete the root to restart. Existing non-Jeeves roots are not automatically migrated. The ordinary Studio definition-only WebEngine does not yet compose the authenticated Q runtime; the selector is available in this authenticated Coder composition.

## Standalone local model use (without AIGMos)

The same role system_prompt can be used as the system instruction of an already-installed local model, with the local client's normal system-instruction setting. No dependency on ChatGPT is required; model knowledge and behaviour vary. The role itself does not contain private project memory or past conversations; those remain separate scoped local STATE/source data.

## Verification

Owner command: `PYTHONPATH=. python3 tests/coderunner_expose.py`. The fixture now checks role identity, separate chat history, authenticated transport and history preservation across restart. Tests have not been run by the coding bot. The normal Studio WebEngine local authoring projection still does not select Q/Chat; this is the existing authenticated Coder development path, not a new runtime.
