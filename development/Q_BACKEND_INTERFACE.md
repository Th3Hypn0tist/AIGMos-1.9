# Q Backend interface — owner decisions

Date: 2026-12-18
Status: UNLOCKED development notes; not canonical validation or implementation.

## Scope
Extract the existing Q implementation into the Backend primitive before continuing remaining module manifest coverage. Reuse existing inference, queue, worker, provider and shared CS/AC/STATE mechanisms. QCM is the single multimodal command; do not introduce qca, qci or qcv.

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

## Open decisions
QCM input/output contract remains deliberately open and implementation is deferred. Prioritize working text inference (Q, QC and QS) before revisiting multimodality. Existing command compatibility and Backend operation bindings require inspection.

No runtime changes or tests in this documentation increment.
