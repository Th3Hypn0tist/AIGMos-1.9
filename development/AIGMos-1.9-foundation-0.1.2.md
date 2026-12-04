# AIGMos 1.9 — development foundation 0.1.2

Status: UNLOCKED. CPython development candidate, based on the supplied 0.1.1 ZIP. Not a complete KE integration or canonical release. No changes to Q/QC, role/tool registry or inference providers; they remain joint KE development subjects. Existing optional components remain migration source, not a fully pruned build.

## Implementation changes

- MEM remains the headless default; an explicit `--file-route PREFIX PATH` enables FILE for one data namespace. The JSON snapshot uses a same-directory temporary file, fsync of the file and atomic replacement. No database or file is created by ordinary MEM boot. Single process only; no power-loss durability or cross-process writer claim. FILE does not replace CW/PostgreSQL.
- STATE exposes `read_entry()` for exact presence and typed values, including null. MEM, FILE and legacy SQLite preserve null vs missing on a cache miss. The older `read_value()` convenience API retains legacy optional semantics. Persistence failure is latched and reported by `flush_now()` and `close()`; subsequent writes are rejected once the failure is observed. Previously acknowledged cache writes are not necessarily durable. Cross-adapter atomicity is not asserted.
- Command and adapter discovery rejects duplicate identities rather than silently shadowing core implementations. Trusted extension code is not sandboxed.
- The existing CS parser can now return the existing `HandlerResponse` object for explicitly declared synchronous commands via `execute_typed(ctx, line)`. No separate command executor or command grammar. `get` is the first declared command: its existing `get <output> <symbol>` syntax now distinguishes missing (error) and present null (payload), including `false`, zero, empty collections and literal ERROR/OK. `result_present` is explicit for null; old non-null handlers retain their existing behavior. This is a development host surface, not the final CSo transport or general async API. The legacy command's missing-value behavior intentionally changes.
- New external `integrations/postgresql.py`: libpq service-based database binding and registered schema-qualified functions, typed arguments encoded as SQL literals, read-only/read-write transactions, bounded timeout, redacted SQLSTATE errors and fail-closed injected authorization callback. This is an executable transport, not a raw SQL CS command or a new CW storage schema. The caller must bind actual identity/resource policy. No DWH routing, CWStore replacement, or live connection is claimed. Timeout may leave a write outcome unknown; no automatic retry.

## Run

```sh
python3 tests/run_tests.py
python3 development_host.py --config development/config.headless.json.example --command 'mk $test' --command '$test = 42' --command 'cat $test'
python3 development_host.py --config development/config.headless.json.example --file-route '#DATA' ./local-state.json --command 'mk #DATA:example' --command '#DATA:example = 42'
python3 development_host.py --config development/config.headless.json.example --file-route '#DATA' ./local-state.json --command 'cat #DATA:example'
```

Only use a new dedicated local FILE path. The headless host is a trusted developer surface, not a protected network endpoint. Q is still included and therefore requires a valid q.default. Do not send private/production data or enable remote inference until authorization is implemented. No UI/OSC/REST listeners are started by headless boot.

Typed example (trusted in-process integration):

```python
import json
from pathlib import Path
from development_host import boot, execute, execute_typed, close

ctx = boot(json.loads(Path('development/config.headless.json.example').read_text()))
try:
    execute(ctx, 'mk $source')
    execute(ctx, '$source = example')
    reply = execute_typed(ctx, 'get $result $source')
    if reply.error:
        raise RuntimeError(reply.error)
    assert reply.result_present and reply.result == 'example'
finally:
    close(ctx)
```

## Verification

- Original 0.1.1 independently rerun: 356 tests, 355 pass, 1 skip, 0 fail.
- 0.1.2: 366 tests, 365 pass, 1 existing skip, 0 fail. Ten additional tests cover typed results/null, FILE reopen and failure, persistence error, duplicate registry identities and PostgreSQL transport fixtures.
- FILE route CLI: two separate processes, persisted value read back; no provider call.
- Existing Q/QC and System1 smoke fixtures pass unchanged. No real model services exercised.
- No PostgreSQL server or psql binary was available in the test environment. PostgreSQL transport tested with subprocess fixtures only, not actual SQL execution, transaction behavior, database roles or CW schema compatibility.

## Remaining immediate foundation work

1. Bind actual IAM identity and AccessCore decision/enforcement to CS/resource/action boundaries, including nested commands and asynchronous paths. The current headless host and legacy parser are not an authorization boundary. AccessCore contract checked at 605a6c002e55cc0401138bd584ff54e182bcfdfd, Contracts/01-decision-contract.json; no live integration.
2. Bind DWH resolution and actual PostgreSQL operation mapping; use existing KE CWStore/CW functions and data, no invented table layout. The transport follows the inspected KE `persistence/store.py` / `persistence/specification.py` at a1b0b9b588235dc1eb3963c0cb2c66f57cf749bc. Live read-only and transactional apply tests required. No STATE cache in front of CW persistence.
3. Native Expose integration, trusted extensions, protected config, command catalog typed parameter metadata, complete host/Runner lifecycle and physical feature pruning; retain canonical authority and avoid a second runtime. No MP compatibility or CW validation claim.
4. Joint KE development: Q/QC, Role Registry, #T, Ollama, OpenAI, System1. Not foundation handover gates. No AI-specific implementation changed in 0.1.2.

Release criteria remain governed by the existing 1.9 canonical model, not this implementation note. Existing KE runtime and databases must not be retired before the shared boundary passes acceptance.
