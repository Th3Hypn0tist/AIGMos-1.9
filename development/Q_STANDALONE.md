# AIGMos 1.9 — standalone Q composition

UNLOCKED development interface. Consumer-neutral CP runtime.
No KnowledgeEngine integration or application-specific dependencies.

## Configuration ownership

- Installation root `config.json`: selected foundation configuration.
- `config/q.json`: mandatory valid default profile in a Q-containing build.
  Copy `development/config.q.json.example`, then replace the exact local
  model name, SHA-256 digest and model-supported budgets.
- Explicit selected role roots: inert .role files, resolved by Roles.
- Provider endpoints, credentials, capability bindings, role pins,
  selected command families, tool descriptors and security policies are
  separately supplied trusted composition. Do not infer them from
  profile names or the existence of files.
- Q-free composition omits the q owner and deferred Q service. No Q
  configuration read or validation. Physical build pruning must be
  checked separately against the selected artifact closure.

## Library wiring

Use the existing protected CP foundation; no second runtime.

```python
from system.cm.q.composition import SelectedQ
from system.cm.q.roles import Roles
from system.library.adapters.ollama import Ollama
from system.library.foundation_cp import build

# Values below are provisioned by the trusted installation.
roles = Roles.from_roots(system_role_root, user_role_root)
provider = Ollama(port=11434, mode="generate")
q = SelectedQ(
    {"ollama": provider}, {"ollama": "local"}, roles,
    {"default": {
        "role": approved_role_ref,
        "role_digest": approved_role_digest,
        "definition": "$definition"
    }},
    resource=canonical_q_resource,
    validate_result=domain_validator,
)

runtime = build(
    installation_root, standard_mounts, required_mounts, basic_mount,
    security=security, declare_state=declare_state, restore=restore,
    check_dependencies=check_dependencies,
    **q.boot_options(),
)
runtime.start()
try:
    # $text and $definition must already be present and readable.
    pending = runtime.execute("qc $out $text", credential).require_success()
    while pending.poll() is None:
        runtime.step()
    value = pending.poll().require_success().value
finally:
    runtime.close()
```

A role must have system_prompt and an output_schema, and its exact digest
must match the approved definition. No implicit role pin update.
The separate TEXT symbol is supplied in the QC command; DEFINITION
is a selected alias binding. Both are guarded reads at job start.
The compiler accepts only explicit state addresses for this subset.
The original generic QCService compiler interface supports other
trusted domain compilers without requiring a second runtime.

For optional stateful Q, select `chats={"alias": Chat(root, role, digest)}`
with a compatible provider and explicitly initialized chat history.
For Q/QC tool loops select chat_tools/qc_tools, together with the trusted tool_setup factory. The shared ToolTask flow is not an independent command family.
These choices never generate grants or authorize tools.
For concurrency, choose parallelism=1..32 and explicit backend_groups /
backend_limits when provider bindings share hardware. Default per-group
capacity is one. Streaming plain Q requires a concurrent binding and
a compatible stream_chat provider. Unsupported combinations fail
selected configuration validation. Actual wire support still requires
live acceptance.

## Authority and publication

The canonical resource resolver is installation-owned:
`resource("model", {"provider": ..., "model": ..., "digest": ...})`
must return the same canonical model resource ID for inference and
catalog projection. `resource("role", role_ref)`,
`resource("target", state_address)` and
`resource("inventory", provider_name)` must resolve their exact
logical resources. Target identity must agree with the guarded STATE
resolver. Never map model names alone across different providers or
digests. The security composition separately declares resource actions,
lineage, structural admission, local/parent identity and policy.
Explicit CS grants and resource grants are required; role pinning is
not an authority mechanism. No automatic administrator, private
store provisioning, or wildcard access. See FOUNDATION_CP_HANDOVER
for the existing private-store and secured foundation lifecycle.

The caller supplies actual semantic domain validation, plus explicit
volatile-target proof for Review if selected. No automatic list writes.
The owner thread runs scheduler, AC, CS, and final publication.
Provider calls only may run on selected executor threads. Live
overlay is transient, read-only and not a storage API.

## Capability and acceptance boundaries

| Area | Candidate capability | Remaining qualification |
|---|---|---|
| QC | Native Ollama, compatible structured, System1 noul | Live model/schema quality, provider support |
| Q | Compatible completed history and plain SSE | Native Ollama chat parity, full historical role/sampler/overlay ABI |
| Selected Q/QC tools | Compatible read-only single call per round, three rounds max | Multi-call and streaming tool variants, effectful/confirmation policy |
| Role registry | Exact inert pinned definitions | Historical overlay/reload, inline prompt and full role-field semantics |
| Cancellation | Local fence and drain | No confirmed remote/GPU abort |
| Build | Explicit Q owner, Q-free boot | Physical target closure, canonical validation |
| Security | Actual selected IAM/AC/CS and structural boundary | Deployment-specific live IAM/TLS and resource declarations |

The table is development evidence, not a normative replacement for
the canonical Model or historical locked contracts.
No live provider acceptance, production readiness, or complete 1.8
parity is claimed.

## Owner acceptance

Native suite: `python3 development_host.py`, then `test all`.
Expected 205 with this increment. Native fixture uses actual protected
foundation with temporary private SQLite security records and scripted
provider, not an external network or production deployment.
For independent local provider probe see `tests/ollama_live.py`.
For existing foundation probes see `tests/foundation_live.py`.
All live invocations require explicit selected resources and credentials;
no private data is sent in the synthetic Ollama probe.


### End-to-end local acceptance

First list installed local model identities:
```sh
PYTHONPATH=. python3 tests/ollama_live.py
```
Then explicitly select a model and its exact digest:
```sh
PYTHONPATH=. python3 tests/q_runtime_live.py --model MODEL --digest DIGEST --mode generate
```
Other modes: chat (native structured QC), compatible (structured QC),
q (plain compatible chat), stream (plain compatible SSE). Only select
modes the model/provider supports. Budgets may be set explicitly using
--num-ctx, --max-tokens, --timeout. No fallback or automatic model
selection. The probe creates only a temporary isolated foundation,
uses synthetic inputs, and checks actual CS/AC admission, completion
and STATE. It does not validate production deployment or real data.
One native scripted regression brings expected test all to 206.

## Owner clarification: normal AC-free local Q

Q and AC are independent build selections. The standard local BOOT can select
Q for explicitly configured loopback interactive SITE packages with AC off.
The existing deferred Q service and worker remain shared. Its local context
admits only selected chat commands, exact input/history and pinned model/role
resources; it does not pretend to be IAM/AC. The protected deferred hook
continues to require active AC. The initial local projector selects no tools.
See development/coderunner/JEEVES.md. Owner tests pending.
