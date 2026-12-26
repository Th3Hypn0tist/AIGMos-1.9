# Jeeves next work package — 2026-12-25 (UNLOCKED)

Baseline: 791128ac9b2fecfee36cf5fdc34d57fde0013c30. Owner demonstrated working browser chat after Expose login correction. Persistence and regression tests not independently verified.

## Scope
1. Alias Editor: select installed Ollama model/ModelFile profile for existing Q alias; preserve chat identity, role, prompts and history. Reuse existing Q configuration and explicit profile settings; no parallel registry.
2. Shared Chat Context Meter: use actual provider prompt_eval_count and eval_count with effective context capacity; display used/remaining/percentage after inference; mark stale on model change. No tokenizer dependency, extra inference or API call for counting. Last inference measurement, not exact unsent text or guaranteed next-turn size.
3. Prompt Editor: browse/create/edit/delete user prompts, read-only system prompts, explicit active chat prompt selection/bindings.
4. Development prompt: compact KEY = VALUE normative representation derived from owner AGENTS.md; remove repetition, explanatory prose and OpenCode-specific material. Separate ROLE identity from prompt methodology and runtime authority. Target #P:system:development, subject to existing adapter verification.
5. Every new feature must also be composed into existing Jeeves #SITE; use shared WebEngine and MetaModule definitions. Back up complete packages in AIGMos-metamodules.

## Pre-implementation inspection
Inspect Q profiles, chat, Ollama adapter, actual token metadata propagation, prompt resolution, current Jeeves package, site/definition projections, install mechanism, CS inventory, authority and pinned dependency rules. Inspect existing tests and regression risks. Only repository tree discovery performed so far; full inspection and implementation pending.

## Constraints
No new dependencies, parallel mechanisms, editor-specific servers, duplicate CS primitives, canonical changes or expanded permissions. Preserve working chat and history. No autonomous test execution; owner validates locally. Prepare complete work package and review changes before requesting explicit owner permission to commit implementation. No repetitive intermediate reports. This note is documentation only, not implementation authorization or locked contract.

## Implementation checkpoint (2026-12-25)

- Q owner alias repin: selected local installed model and explicit optional budgets;
  browser prepares an offline owner command, restart required. No runtime config mutation.
- Shared chat context: provider telemetry is optional, validated and correlated at Q;
  projection holds last measured outcome. Capacity is requested num_ctx, not independently
  reported resident context; no second counting call.
- Jeeves opt-in prompt editor: bounded package-owned namespace, one active reference,
  system development prompt read-only. Uses existing CS/STATE and #P adapter.
- Compact development definition under #P:system:development, opt-in as active prompt.
- Tests extended for provider telemetry and prompt CRUD/binding, intentionally not executed.
- Remaining: general studio-wide multi-prompt composition and standalone alias editor
  package. The current model editor prepares a protected-owner command rather than
  applying changes live; existing system prompt inventory is not exposed wholesale.

## New owner architecture decision (2026-12-25)

This is a new design decision, not a defect against the previous requirements. It supersedes the alias/model ownership assumption in the scope and implementation checkpoint above.

- Q_ALIAS = provider reference (provider type, endpoint and connection configuration).
- MODEL = independent selection within the selected provider, including provider-native ModelFile identifiers.
- CHAT = provider alias + model selection + explicit parameters + existing role/prompt/tool/memory/history bindings.
- Multiple chats may select different models through the same provider alias.
- Target: change the selected model without repinning the provider alias, restarting AIGMos or resetting chat history. Provider-specific loading and generation settings remain distinct; actual provider capabilities must be inspected.
- Alias Editor manages providers; model selection and model settings are separate concerns. Reuse existing ownership and authorization boundaries; no parallel registry.
- Context telemetry must correspond to the actual selected model and inference; invalidate stale measurements on model change.
- External reference policy: study Unsloth and other implementations for workflows, functional patterns and failure modes only. Do not copy their code or introduce compatibility layers or dependencies. Derive implementation from AIGMos contracts and primitives.

Status: documented new target, implementation pending. Exact schema and migration require inspection of current Q contracts. No runtime or locked contract changes in this documentation update.

## Live model selector increment — 2026-12-26

Implemented source, owner acceptance pending. The local interactive SITE now
provides a model selector (not a provider editor). It resolves installed Ollama
model pins server-side and persists only model/digest/context/output budget in
the selected chat's own STATE. Existing owner configuration and queue/CS alias
semantics are unchanged during this compatibility increment. The admission
snapshots the exact profile, including when a later local selection changes
before dequeue. Role, prompt bindings and existing history remain intact.
Context telemetry is correlated to request/provider/model/digest, and the
previous measurement is discarded on a model selection.

The legacy offline owner edit changes only the fallback when a chat override
exists; reset the package selection to null to use the fallback. No model
download, endpoint editor, arbitrary configuration write, or new dependency.
Active-AC behavior is unchanged. The separate Provider Alias Editor, shared
provider/multi-chat provisioning and load/generation profile migration remain
open, as do the other P0/P1 items in WORKLIST.md. No locked contract was modified.

Owner validation: run the existing native test command and then use the
existing Jeeves WebEngine Model settings panel to switch between two already
installed models. The extended BUILD.local_jeeves_expose covers selection
validation, profile snapshots, native usage, history and restart persistence.
The assistant did not run application code or tests.

## Provider alias increment — 2026-12-26

The explicit local config/q.json version 2 wrapper separates provider alias
definitions (type=ollama, loopback port) from the unchanged queue profiles.
Legacy raw profile maps are valid. Only an explicit offline owner edit migrates
the file; BOOT does not write or consult a parallel registry. The selected
local composition validates the wrapper and passes the legacy profiles to Q.
No active-AC contract change. Provider inventory and inference use the exact
selected adapter identity; the chat's model selection now stores its provider
alias as well as native model/digest/budgets.

The shared WebEngine projector in Jeeves lists provider aliases and prepares
the offline owner command. Its independent alias_editor MetaModule view can
be composed into an interactive #SITE that selects a chat; the dedicated
provider panel route is read-only and cannot send a chat command. Model settings
switches between configured aliases and installed models live. Alias deletion,
non-loopback endpoints, Studio's general editor composition, independent
multi-chat setup and separate load/generation profiles remain pending.
Native tests have been extended, not run; owner acceptance pending.

## Shared Tool/MCP authoring increment — 2026-12-26

Tool and MCP editors are available in the existing Jeeves interactive SITE,
with package-scoped #T and #MCP definitions and the same reusable JSON editor
as Studio. The separate tool_editor and mcp_editor MetaModules also own
reusable SITE panel templates. The prior console/Studio view remains intact.
The selected chat must explicitly declare its own scopes; the extended LIB
mounts must exist. Older base-only installations can explicitly enable
them offline with --setup-editors. Public sharing cannot author or discover.

Tool save delegates to tool.save; inactive starter descriptor and selected
read/compute/result handlers only. MCP save delegates to mcp.save, manual
discovery to mcp.discover with an immediate one-response projection, not a
second persisted discovery registry. User applies selected discovered names
to the draft and saves explicitly. Owned deletion is explicit and does not
grant or remove any runtime policy. Actual model-callable tools, role
membership and MCP tools/call admission are still pending. No new
dependencies or locked contracts. Regression source extended; owner tests
not executed here.
