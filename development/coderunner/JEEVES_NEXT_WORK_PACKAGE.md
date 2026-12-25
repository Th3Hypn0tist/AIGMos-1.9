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
