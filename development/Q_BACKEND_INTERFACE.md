# Q Backend interface — owner decisions

Date: 2026-12-18
Status: UNLOCKED development notes; not canonical validation or implementation.

## Scope
Extract the existing Q implementation into the Backend primitive before continuing remaining module manifest coverage. Reuse existing inference, queue, worker, provider and shared CS/AC/STATE mechanisms. QCM is the single multimodal command; do not introduce qca, qci or qcv.

## QS

`qs <output-symbol> <rules-symbol> <input-symbol>`

All three arguments are symbolic references. No inline rules or input. Resolve through existing mechanisms; enforce read access to rules/input and write access to output through existing AC boundaries.

Successful output is deliberately minimal:

```json
{"selection":"energy","probability":94.0}
```

`selection` identifies the selected rule by ID. `probability` is the native model score scaled to 0–100, not a claim of calibrated statistical probability. Do not publish score tables, ACCEPTED/REJECTED lists or extra metadata in the output symbol. Technical failures use the normal CS error mechanism.

Reuse existing definition normalization (`system/lib/classification.py`), native System1 adapter (`system/library/adapters/system1.py`) and shared Q execution mechanisms. Existing classifier projection (`system/cm/q/classifier.py`) is distinct from the minimal QS output. No generative fallback.

## No-match result
If no rule meets the configured selection threshold, return `selection: "none"` and `probability: (1 - max_score) * 100`, where max_score is the highest native score across the complete nonempty rule set. Example: max_score 0.08 yields `{"selection":"none","probability":92.0}`. This complement is a derived score, not a calibrated probability that no rule applies. An empty rule set or technical failure produces a normal CS error, not a no-match result.

## Winner selection and ties
Select the highest native score if it meets the configured threshold. Multiple qualifying rules with different scores do not produce MULTI. Compare original native scores before percentage conversion or rounding. If two or more rules share the exact highest qualifying score, return `selection: "multi"` and an `options` array containing only those tied rules, each with its rule ID in `selection` and its score scaled to 0–100 in `probability`. No top-level probability for MULTI. Example: `{"selection":"multi","options":[{"selection":"energy","probability":94.0},{"selection":"transport","probability":94.0}]}`. Preserve the existing no-match and technical-error semantics.

## Open decisions
Threshold value/configuration, ordering of tied options and enforcement of reserved result identifiers `none` and `multi` remain unresolved. Do not infer a threshold or silently choose a policy. Exact QCM input/output contract remains open. Existing command compatibility and Backend operation bindings require inspection.

No runtime changes or tests in this documentation increment.
