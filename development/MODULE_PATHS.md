# AIGMos 1.9 — Module paths

Owner correction, 2026-12-04. Applies to runtime implementation.

| Module type | System Module | User Module |
|---|---|---|
| Command | system/library/commands/ | library/commands/ |
| Adapter | system/library/adapters/ | library/adapters/ |
| Input | system/library/inputs/ | library/inputs/ |
| Output | system/library/outputs/ | library/outputs/ |
| Panel | system/library/panels/ | library/panels/ |

All other System Module types follow system/library/<type>/; User Modules follow library/<type>/.

HardCore mechanisms are not command or adapter modules. HC.CS parser, dispatcher, registry and outcome remain in system/cs/. Shared System Lib infrastructure remains separate under system/lib/. Adapter Registry is infrastructure, not an adapter module; its implementation path is system/lib/adapter_registry.py.

Tests remain under tests/. No compatibility copies or alternate module paths. Dependency declarations remain in source headers. Directory placement is not a permission grant and does not replace dependency-class validation. AIGM User Module classification remains distinct from ordinary User Modules; no additional path decision is inferred here.

All executable testing takes place on the target environment, not GitHub or the assistant's execution environment.

Migration: move the existing MEM adapter and native test command to System Module paths; move Adapter Registry to System Lib; update imports and the registry dependency category. Retain the same module identities and behavior. CW model remains UNLOCKED.
