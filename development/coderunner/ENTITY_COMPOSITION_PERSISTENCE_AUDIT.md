# Entity composition and relational persistence audit — 2026-12-28

Audited source: a38bb18a7c1d6ffa323795cdcdfd4664c61ddb92 (coderunner). Static inspection only; no tests executed. Owner direction below is development guidance, not a new locked contract.

## Owner direction

- MetaModule composes commands, routines, panels and REST registration, with existing EXP, event and runner bindings. Studio edits the complete entity vertical, not a global collection of unrelated routines.
- Chat remains the reference vertical. Each chat is an entity; Studio manages entity-scoped routine naming and references. Show only the entity's own definitions and referenced dependencies. Shared System Library routines (context, tools, MCP and bot stages) remain reusable RO references, not copied per entity.
- First node editor can be a simple nested projection: each actual CS operation represented by its semantic node; run &... expands the referenced subroutine in place. Normal bot, decision bot and symbol-composed contexts must be representable. Edit the actual owning routine; respect RO/RW, handle missing references and recursion. No independent executable graph, runtime or coordinate format. Verify existing canonical node types and rules before choosing mappings.
- Studio must support the full path: button in .tmpl -> declared REST action -> event/runner -> routine/subroutine -> result symbol -> expression/feedback panel. Admission is not completion.
- An entity may own a data store declared by a schema including relations. Schema is not just a list of fields. Physical storage and schema registration/migration format remain open pending audit; reuse DWH and existing persistence, not per-module database engines.
- KE should consume the same semantic structure Studio edits.

## Verified source findings

1. system/library/adapters/psql.py: PostgreSQLAdapter, one connection and pre-provisioned table per mount, text primary key + NOT NULL jsonb value, deterministic collation and schema checks. get_entry/set/delete/list_symbols, RO/RW, bounded enumeration, parameterized values, transactional commit/rollback, close on uncertain commit or failed rollback. psycopg imported only by selected factory; DSN from named environment. No DDL, migration, arbitrary SQL, or generic domain relation interface. Symbol-value storage, not general relational schema support.
2. system/library/adapters/psql_cw.py: CWPostgreSQLAdapter, one explicitly selected model per mount, database/identity/version and CW_CORE:1.6.0 pin checks, exact manifest/artifact Git blob verification. revision/entity/property/list/apply; expected revision and bounded reads, batch entity.create/update/delete and property.set/delete. Delegates to cw.read_revision/read_entity/read_property/list_entities/apply. Adapter comments attribute atomic property/link updates, locking and idempotency to cw.apply; actual server SQL not yet inspected. No DDL, generic SQL, import/export or raw canonical storage set. UNLOCKED; no semantic validation claim.
3. system/cm/dwh/cw.py: CWAccess typed mount resolution (cw, psql_cw), explicit declaration and authorization per operation, separate model-wide revision/list grants, property vs entity disclosure, restricted execution denies writes, mandatory trusted semantic batch validator for mutations. Actual production composition/provider wiring still needs verification.
4. tests/system/test_psql.py: scripted driver regression fixtures for typed values, constraints, RO, transaction failure and BOOT/DWH mount integration with separate index/knowledge mounts. tests/psql_live.py: explicit owner-run disposable table smoke, no DDL, write only with --write. Tests exist; no claim of current passing status.
5. Exact upstream reference in psql_cw.py: KnownledgeEngine commit a1b0b9b588235dc1eb3963c0cb2c66f57cf749bc, persistence/store.py and persistence/postgresql/{schema,operations}.sql. Upstream files not yet fetched.

## Next audit / implementation gates

- Read exact upstream KE SQL and store implementation: tables, PK/FK, links, cardinalities, integrity, deletion semantics, transaction and revision behavior. Distinguish SQL enforcement from semantic validator enforcement.
- Trace selected build, BOOT, mount registry, CS exposure and actual CWAccess declaration/authorization/validator composition. Identify any missing integration and existing fixtures. Compare pinned CW_CORE closure against current canonical artifacts; no silent upgrade.
- Audit MetaModule INSTALL schema/storage declaration, ownership, provisioning, migration and removal support; do not assume generic relational schema support exists. Determine whether existing CW persistence is appropriate for domain data or a distinct existing domain adapter is needed. No new storage format before evidence.
- Audit Chat vertical and shared System Library routines, entity naming, nested routine projection, bot/decision/context node mappings and canonical REST feedback. Remove replaced legacy paths only after complete closure and preserve user data.
- Keep owner-run acceptance, no autonomous tests, no new dependencies or parallel mechanisms. No runtime source or MetaModule package changed by this documentation update; no package backup required.
