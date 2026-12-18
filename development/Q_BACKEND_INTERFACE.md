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

## Open decisions
Winner selection policy, ties, empty rules and whether no selection is permitted remain unresolved. Do not infer a threshold or silently choose a policy. Exact QCM input/output contract remains open. Existing command compatibility and Backend operation bindings require inspection.

No runtime changes or tests in this documentation increment.
