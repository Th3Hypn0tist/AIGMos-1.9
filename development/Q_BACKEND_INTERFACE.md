# Q Backend interface — owner decisions

Date: 2026-12-18
Status: UNLOCKED development notes; not canonical validation or implementation.

## Scope
Extract the existing Q implementation into the Backend primitive before continuing remaining module manifest coverage. Reuse existing inference, queue, worker, provider and shared CS/AC/STATE mechanisms. QCM is the single multimodal command; do not introduce qca, qci or qcv.

## Q conversation structure

Conversation identity is independent of backend/model instances. Use the existing symbolic memory mechanisms with the following structure:

```text
#Q
└── <id>
    ├── ch
    ├── model
    ├── role
    ├── tools
    ├── thinking
    └── last_prompt
```

- Bind the existing conversation panel to `#Q:<id>`; history resides at `#Q:<id>:ch`.
- Preserve existing panel behavior; change the necessary address bindings rather than redesigning the conversation cycle.
- Store conversation model and role bindings, thinking and last prompt under the conversation root.
- `tools` references the existing `#T` tool registry; do not duplicate tool definitions.
- Do not add last_response: the response is already available in conversation history.
- Do not add status: use the existing queue as the execution-state source.
- Defer the executable q command for now; retain conversation functionality. Inspect existing command dependencies before changing registrations.

## QC

`qc.<model> <output> [#T:scope] [#ROLE:id] <prompt>`

- QC is stateless generative inference with shared tool calling.
- Output is mandatory and must be a symbol with prefix `# Q Backend interface — owner decisions

Date: 2026-12-18
Status: UNLOCKED development notes; not canonical validation or implementation.

## Scope
Extract the existing Q implementation into the Backend primitive before continuing remaining module manifest coverage. Reuse existing inference, queue, worker, provider and shared CS/AC/STATE mechanisms. QCM is the single multimodal command; do not introduce qca, qci or qcv.

, `&` or `#`.
- Recognize optional tool and role arguments by their existing address prefixes. Use the existing #T scope and resolution contract without redefining it.
- Pass the resolved #ROLE definition as the system prompt; it may include output serialization instructions.
- Prompt is text processed through existing symbol resolution. A prompt consisting solely of a symbol reference is valid.
- Reuse the AIGMos 1.8 symbol type and serialization contract in both directions; JSON uses #. Do not invent a QC-specific data format.
- Apply existing AC authorization, CS error handling and hard-fail behavior.
- Reuse existing inference, tool dispatch, provider and queue mechanisms. No parallel inference engine or tool registry.

## QS

`qs.<model> <output-symbol> <rules-symbol> <input-symbol>`

Resolve the model alias as in QC. QS accepts System1 models only. Use QC separately for generative models.

All three arguments are symbolic references. No inline rules or input. Resolve through existing mechanisms; enforce read access to rules/input and write access to output through existing AC boundaries.

Before inference, require all three references to resolve to distinct symbols, even when AC grants all required permissions.

### Symbol lifecycle and concurrency

- Capture validated input and rules snapshots under AC read authorization. Subsequent content changes or revocation of read access do not invalidate the already authorized snapshots.
- Recheck AC write authorization at result commit; for a new symbol require applicable creation authorization. Denial is a hard fail.
- Create a missing output symbol only on successful inference and result validation, with ownership assigned to the creator through existing ownership mechanisms.
- Replace existing output content completely, preserving ownership. No merge.
- Last Takes Present (LTP): the last successful authorized write determines output content. Concurrent writes alone do not cause failure; coordination is the caller's responsibility.

### Validation

- Require a nonempty JSON object as input. Validate only. Serialize the complete object for System1 without filtering, rewriting, truncating or splitting it. Reject context overflow.
- Require one root-level `threshold` per rule set, shared by every item. It must be an integer from 1 through 100 inclusive. No default, coercion or per-item overrides. A rule qualifies when `native_score >= threshold / 100`.
- Validate the QS threshold separately and reuse existing definition normalization for `name` and `items`. Reserve `none` and `multi` as result identifiers. Reject the entire set before inference if any item is invalid or uses a reserved ID.
- Empty rule sets fail validation. One rule gives a binary choice between its ID and `none`.
- All errors are hard failures. Return a CS error with the reason, without retry or output write. Leave any existing output unchanged. Write only after successful result validation.

### Result

Successful output is deliberately minimal:

```json
{"selection":"energy","probability":94.0}
```

`selection` identifies the selected rule by ID. `probability` is the native model score scaled to 0–100, not a claim of calibrated statistical probability. Do not publish score tables, ACCEPTED/REJECTED lists or extra metadata in the output symbol. Technical failures use the normal CS error mechanism.

Reuse existing definition normalization (`system/lib/classification.py`), native System1 adapter (`system/library/adapters/system1.py`) and shared Q execution mechanisms. Existing classifier projection (`system/cm/q/classifier.py`) is distinct from the minimal QS output. No generative fallback.

## No-match result
If no rule meets the configured selection threshold, return `selection: "none"` and `probability: (1 - max_score) * 100`, where max_score is the highest native score across the complete nonempty rule set. Example: max_score 0.08 yields `{"selection":"none","probability":92.0}`. This complement is a derived score, not a calibrated probability that no rule applies. An empty rule set or technical failure produces a normal CS error, not a no-match result.

## Winner selection and ties
Select the highest native score if it meets the configured threshold. Multiple qualifying rules with different scores do not produce MULTI. Compare original native scores before percentage conversion or rounding. If two or more rules share the exact highest qualifying score, return `selection: "multi"` and an `options` array containing only those tied rules, each with its rule ID in `selection` and its score scaled to 0–100 in `probability`. No top-level probability for MULTI. Example: `{"selection":"multi","options":[{"selection":"energy","probability":94.0},{"selection":"transport","probability":94.0}]}`. Tied options have no meaningful order. Compare them by content and never use order to break a tie.

## Naming and command retirement decisions (2026-12-18)

- Symbol names use singular form. The canonical role namespace is `#ROLE`, not `#ROLES`.
- Role references use `#ROLE:<id>` (including hierarchical IDs), without a `.role` suffix. The owner does not require the .role suffix anywhere.
- Migrate legacy role references across source, configuration, authorization, contracts and tests. Inspect physical role file discovery before changing it; do not assume a replacement file format.
- Retire the separate executable `qt` command: tool calling is part of QC through the existing #T scope mechanism. Preserve applicable tool functionality and authorization restrictions.
- The inference command families are QC, QS and deferred QCM. The executable q command remains deferred; conversation functionality remains available through the existing panel.
- Inspect existing q/qt consumers and auxiliary queue/catalog/live commands before changing registrations; no silent feature loss.

### Source inspection findings

- `system/cm/q/roles.py` and `chat.py` currently require legacy #ROLES references and .role suffixes; chat roots currently use $Q.
- `system/cm/q/service.py` currently accepts only $ and # addresses and registers q, qc and qt families. Its command registration and argument binding must be separated from Backend execution in accordance with BEM-004.
- `system/lib/tools.py` already implements scope expansion; `system/library/tool_dispatch.py` implements authorized read-only dispatch. Reuse these without widening authority.
- Backend contract v0.1.0 examples and BEM-T10 contain superseded Q assumptions. Prepare an explicit versioned delta rather than silently rewriting historical contracts.
- Dependency classification, exact 1.8 serialization contract, panel bindings and complete dependency closure remain to be verified.

## Open decisions
QCM input/output contract remains deliberately open and implementation is deferred. Prioritize working text inference (QC and QS) and the existing Q panel address migration before revisiting multimodality. The executable q command is deferred. Existing command compatibility, Backend operation bindings, exact 1.8 symbol/serialization contracts and #T/#ROLE resolution must be inspected before implementation. Resolve any discrepancy with the current runtime without silently changing existing contracts.

No runtime changes or tests in this documentation increment.
