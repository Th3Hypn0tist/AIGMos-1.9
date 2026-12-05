# AIGMos 1.9 — CP foundation integration handover

Status: UNLOCKED development delivery, not production release.
Verified runtime baseline: b6dd800b5dfe4fe472625a286a3eae4e39d656bd
Owner Linux result: TOTAL 131 | OK 131 | ERROR 0 | 41.729 ms

**Scope update (2026-12-05):** Q is now a selected standalone capability;
see [Q_STANDALONE.md](Q_STANDALONE.md). Application-specific integration
is outside AIGMos scope. The historical examples below are not required
consumer bindings.

## Integration boundary

Import system.library.foundation_cp.build. It returns the existing Boot
instance. Use start(), execute(line, credential), step(), close().
No separate runtime, queue, dispatcher or authorization engine is needed.
The host owns the cooperative step loop and must not run concurrent calls.
The protected composition requires ac.enabled=true. No network listener
unless explicitly selected. Q/QC, Role, #T and inference providers are
joint KE development work, not initial foundation requirements.

## Configuration example

Copy development/config.foundation.json.example to config.json in a
dedicated installation directory, edit all placeholders and explicitly
select matching standard/required mount identities. The example uses
absolute paths. It is not a ready-to-run production configuration.
MEM is mandatory in the build; CP basic STATE defaults to SQLite.
CW mounts have the cw interface only, not the generic storage profile.
Database DSNs are supplied through protected environment variables,
with distinct least-privilege roles per database. Install psycopg 3
only in the external PostgreSQL integration environment.

## Required trusted providers

- security: SecurityComposition with separately opened private storage,
  instance identity, canonical_resource(mount,key), lineage(resource),
  structural_check(instance,user,action,resource,context),
  resource_actions(resource,action), and live session verifier or
  parent client plus parent membership authority.
- declare_state(mount,key): exact (canonical_id, profiles, actions)
  or None; structural admission, not permission.
- declare_cw(mount,database,model_id,operation,address,property):
  exact canonical resource ID or None. Full entity and model-wide
  list/revision visibility require explicit admission.
- validate_batch(mount,database,model_id,expected,request_id,operations):
  explicit semantic/evidence validation of the complete mutation,
  including indirect effects. Omit to deny all CW writes.
- restore(private_state,components): trusted definition restore returns
  (triggers,events,runners). Empty dictionaries for unselected TER.
- check_dependencies(config,components): actual selected composition
  validation, not an unconditional production allow.
- expression_sources: selected source-name -> factory(path) -> exact
  lookup(name). expression_resource maps ? address to canonical identity.
  Both omitted for EXP-free composition; remove exp config in that case.

PrivateStore records iam and ac must be explicitly provisioned with the
same instance ID before boot. No initial administrator or automatic
policy is supplied. Use an owner-only installation directory and
dedicated private adapter; never mount this storage through general STATE.
The operator provisions IAM IDs, group mappings, exact command/resource
grants and independent management authority. Parent IAM session
verification uses configured IAMHTTPClient host/domain and existing local
identity mapping. The PHP me endpoint is not a parent group API.

## Library wiring (trusted deployment code)

```python
from system.library.foundation_cp import build

# All provider objects below are supplied by the owning deployment.
runtime = build(
    installation_root,
    ("$SQLITE", "#REST", "#KE:index", "#KE:knowledge"),
    ("#REST",),
    "$SQLITE",
    security=security,
    declare_state=declare_state,
    restore=restore,
    check_dependencies=check_dependencies,
    cw_mounts=("#KE:index", "#KE:knowledge"),
    declare_cw=declare_cw,
    validate_batch=validate_batch,
    expression_sources=expression_sources,
    expression_resource=expression_resource,
    authenticated_expose_setup=authenticated_expose_setup,
)
runtime.start()
try:
    result = runtime.execute("cw.revision #KE:index", credential)
    revision = result.require_success().value
    runtime.step()
finally:
    runtime.close()
```

Optional HTTPS factory receives (config,components,errors,execute,
restricted,authenticated). Construct AuthenticatedRest with those
ingress callbacks and an exact response-definition presence provider;
return a named AuthenticatedRESTBinding with explicit certificate/key,
port and allowed hosts. Use loopback for initial acceptance. No remote
exposure until deadline/rate/peer policy and deployment trust are assessed.

## Owner acceptance

Native suite: python3 development_host.py, then test all. Expected 131.
The following probes are opt-in, not part of test all. They do not print
credentials or returned resource contents. Run with PYTHONPATH=. from
repository root. Replace uppercase placeholders with verified local
values. Use a protected DSN environment binding, never put passwords
in command-line arguments.

Read-only existing live CW model:
```sh
PYTHONPATH=. python3 tests/foundation_live.py cw-read \
  --dsn-env AIGMOS_CW_INDEX_DSN --database ke_cw_index \
  --model-id MODEL_ID --identity CANONICAL_ID --version MODEL_VERSION \
  --address ENTITY_ADDRESS
```
Only models with a live revision are currently supported. The adapter
checks the exact stored CW_CORE:1.6.0 artifact closure; it does not
install or migrate any schema. Optional --property PROPERTY_ID verifies
an existing canonical property.

Write/idempotency test: use a preprovisioned isolated disposable
database named aigmos_smoke_* with a live model and explicit canonical
batch file. Never use a production KE model. The probe advances the
revision and leaves the changes in that disposable model. It does not
undo history or retry uncertain commits.
```sh
PYTHONPATH=. python3 tests/foundation_live.py cw-write \
  --dsn-env AIGMOS_CW_SMOKE_DSN --database aigmos_smoke_cw \
  --model-id MODEL_ID --identity CANONICAL_ID --version MODEL_VERSION \
  --expected REVISION --request-id UNIQUE_REQUEST_ID \
  --operations batch.json --disposable
```

IAM session check (token prompted without echo):
```sh
PYTHONPATH=. python3 tests/foundation_live.py iam \
  --host aigm.fi --domain ke --parent-id EXISTING_PARENT_ID
```
Use actual provisioned domain. This verifies me endpoint identity,
not parent membership, local authorization or enrollment.

HTTPS admission check against an explicitly started secured deployment:
```sh
PYTHONPATH=. python3 tests/foundation_live.py tls \
  --url https://localhost:8443/rest/health --ca-file TRUSTED_CA.pem
```
The health expression and grants must be explicitly configured by the
deployment. The probe expects anonymous 401 and authenticated 200
(or explicitly selected 403). Certificate/hostname checks remain enabled.

## Acceptance state

Native baseline accepted. Live PostgreSQL, IAM and TLS probes not run.
Production declaration, semantic/evidence and parent membership
providers still need binding. Static model support, reader projections,
IAM/AC server topology, session rotation and physical build pruning
remain open. No official CW validation or production certification.
Do not retire the existing KE runtime/database before integration
acceptance. This handover does not change KE or main.
