# AIGMos 1.9 — Basic capability audit v0.1.0

2026-12-05. UNLOCKED development evidence. Baseline before this documentation commit: b1cc61785cb3e5e33e1b6c5cb886793f1756f01b. Legacy: Th3Hypn0tist/AIGMos@20383e681dd49f3be33070dba41bbcdc4034ef63. Reused USER/Expose contracts: Th3Hypn0tist/AIGMos_docs@535c1dacfc4ee72f1fbc00dedea3f3672178dbe2. Both implementation trees inspected recursively; targeted source bodies and contract text inspected. No runtime edits or tests executed.

## Authority and scope

A19-002 requires modularizing and optimizing 1.8, preserving applicable working semantics. CLEAN-001 requires the union of valid feature-selected builds to retain demonstrated 1.8 capabilities unless an equivalent/replacement is explicitly accepted. Not every feature is required in MP. Use actual 1.8 implementation and existing specifications; do not invent a new system. Actual code takes precedence over obsolete v41 snapshot descriptions for historical evidence (qmon/qcue, role reload and slash handlers). New 1.9 decisions take precedence over old implementation choices: typed outcomes/state, exact registry, protected configuration, optional OSC, explicit dependency closure, no unrestricted dynamic imports. No new business Meta scope. Q/QC/QT enhancement deferred, existing chat projection/integration retained. Five HC mechanisms CS/STATE/INPUT/TER/EXPOSE; zero external package dependencies, external integration dependencies isolated.

PRESENT = mechanism inspected in source, not a release pass. PARTIAL = incomplete/disconnected. MISSING = no equivalent found in inspected source/surface. NOT_SELECTED = code exists but normal local profile cannot use it. UNVERIFIED = insufficient evidence. P0/P1 = proposed work order, not new requirements. Rows are capabilities, not equal-sized completion units.

## Summary

58 capability rows: PRESENT 4; PARTIAL 29; MISSING 21; NOT_SELECTED 3; UNVERIFIED 1.
35 legacy command entries (including slash family): PARTIAL 8; MISSING 25; DEFERRED 2 in normal local 1.9 comparison.
Last owner-confirmed native run: 258/258 at dcf4d46e5b35c1b92c3f55ad03e02c52fca6863d. Current expected 267, not verified. Do not mark F02 or F14 done.

## Capability matrix

| ID | Status | Priority | Capability | Historical/contract evidence | 1.9 evidence | Required completion / acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| BOOT-01 | PRESENT | P1 | Selected BOOT, hard fail, optional boot.cs | A19-016, BOOT_CS_SCRIPT; 1.8 boot.py | system/boot.py, config.py, AIGMos.py | Preserve current lifecycle; verify real emitted artifact. |
| BOOT-02 | PARTIAL | P0 | Initial library provisioning | 1.8 system/init.cs reload help/roles/prompts/routines, new Views, key bindings | AIGMos.py restore imports #SETUPS only | Restore selected resources and initialization, no destructive reimport. |
| BOOT-03 | PARTIAL | P1 | Greeting and startup UX | 1.8 boot.py; owner clear → greeting → View | cs_host.py splash | Move inline greeting to declared resource; real interactive acceptance. |
| BOOT-04 | PARTIAL | P0 | Protected config, projection and reload | CLEAN-005, ROOT_CONFIG | ConfigLoader; no normal protected reload/projection | Validated owner config and safe #SYSTEM projection; prohibit raw generic import/export. D1 below. |
| BOOT-05 | PARTIAL | P1 | Onboarding and installed-instance administration | Owner F10 decisions; 1.8 identity config | onboard; setup commands; Expose View | Selected module/adapter/service config; installed-instance reentry; protected updates. |
| CS-01 | PRESENT | P1 | Exact dispatch, Outcome, effects, hard fail | A19-011, CSO-04/05 | hc/cs/dispatcher.py, command_registry.py, outcome.py | Preserve exact registration and protected execution; no legacy fallback. |
| CS-02 | PARTIAL | P0 | Full symbol grammar and reference semantics | 1.8 help/symbols.md, v41 §§3,5,6,9; CLEAN-003 | hc/cs/parser.py, commands/set.py, State._address | Only $/# assignments, exact RHS and opt-in argv; restore &, !, @, %, \| owner routing; selected ? and >; raw vs typed payload. |
| CS-03 | MISSING | P0 | Direct executable references and View switches | 1.8 cs/parser.py, layout/router.py | parse_line treats other roots as command heads | Bounded protected execution and switch path; no recursive bypass. |
| CS-04 | PARTIAL | P1 | Result targets and command reporting | 1.8 command_args, hget/hpost/qc; new CSo contracts | Outcome and console output | Per-command explicit result target semantics; do not revert typed CSo. |
| CS-05 | PARTIAL | P0 | Recursive SYSTEM/USER command discovery | Owner recursive path rules; 1.8 command_registry | register_source; sealed manual registration | Selected concrete source binding and manifest validation, no authority from existence. |
| CS-06 | PARTIAL | P1 | Recursive short/full help and family metadata | 1.8 HELP_AUDIT_v40.md, help_short/help_full and help resources | help.py handwritten HELP dict | One selected registry for help and commands; restore per-command/family metadata, authorized projection. |
| CS-07 | PARTIAL | P1 | Slash surface and local presentation controls | 1.8 slash.py actual /help /time /greeting /clear /exit /cs /q /monitor /health | help.py; cs_host.py local clear/greeting/exit | Generic controls, current View target, safe reload/health; Q integration deferred. |
| STATE-01 | PARTIAL | P0 | Named KV, structured roots, navigation | CLEAN-003; A19-007/055/058; 1.8 state model | State, MountRegistry, get/set/ls/delete | Exact entries exist; root/list creation, subtree navigation and grammar consistency. |
| STATE-02 | MISSING | P0 | Ordered & lists/routines | 1.8 run.py/add.py/loop.py; D-004 | TER consumes Python arrays; State accepts only $/# | Native & reference, ordered CRUD/append, snapshots and persistence; required foundation. |
| STATE-03 | PARTIAL | P1 | mk/add/cat/rm lifecycle | 1.8 actual command files | get/ls/delete exact entries only | Create/append/readable inspection/subtree and runtime deletion via owners. |
| STATE-04 | MISSING | P1 | cp/mv structural operations | 1.8 cp.py/mv.py, parser_command_identity_v1 | replace_tree only | Source→destination, no overlap, collision or runtime object copying; cross-mount atomicity policy. |
| STATE-05 | PARTIAL | P1 | Import/export files, JSON, trees, lists | 1.8 actual files; IMPORT_EXPORT.md | import/code.py atomic UTF-8 tree to # | Reuse old command logic where compatible; other families absent; safe paths, protected config exclusion, preserve extensions. |
| STATE-06 | MISSING | P1 | map.files / map.structure | 1.8 system/lib/map and map command files | No matching selected implementation | Retrieve exact mapping semantics before migration; bounded deterministic projection. |
| STATE-07 | PARTIAL | P1 | Storage adapters and selection | 1.8 MEM/SQLite/PSQL; A19-056 | mem/sqlite/file/psql/psql_cw code; local selects mem/sqlite only | FILE on target; PSQL selected integration; mount selection and durability gates. |
| STATE-08 | PARTIAL | P0 | Durable vs volatile state, ownership | 1.8 v41 §§10–11; 1.9 storage/owner contracts | SQLite and FILE; MEM volatile | Per-root writer/persistence audit; append history versus coalesced snapshots. |
| TER-01 | PRESENT | P1 | Cooperative TER kernel and bounded queues | TER_EXECUTION, TRIGGER_PREDICATES, EVENT_QUEUE, RUNNER_QUEUE | hc/ter/engine.py; scheduler.py | Preserve current snapshot admission, rising edge and bounded execution. |
| TER-02 | MISSING | P0 | Persistent definitions and public lifecycle | A19-044/A19-056; 1.8 trigger/store, runner_store | AIGMos.py restore returns {},{},{} | Actual triggers.json/events.json/runners.json loader and protected CRUD/reload; closure before firing. |
| TER-03 | MISSING | P0 | Trigger expr/onchange/cron/pulse | 1.8 trig.py; trigger/expr_eval, cron_eval, onchange, pulse | Boolean CS predicate only | Port equivalent trigger/time/pulse behavior through restricted read-only predicate path. |
| TER-04 | MISSING | P0 | Event declarations and bindings | 1.8 on.py; latest TER contract | event.emit only, no definition editing | Map declaration to current Trigger→Event→Runner model, no legacy direct dispatch bypass. |
| TER-05 | PARTIAL | P0 | Run commands and & routines | 1.8 run.py; D-004 | run.start/stop/flush; start enables only, no direct public routine admission | Restore actual user-executable run/admission, lifecycle/status. |
| TER-06 | MISSING | P1 | CP once/cycle/loop, MP once | A19-067; 1.8 cycle.py/loop.py | _root_valid and TER once only | Selectable CP modes, shared public CS and MP closure. |
| TER-07 | MISSING | P0 | Runner status/step/pause/autostart | 1.8 v41 §14/29; runner ownership/store | Internal started/job/index/pending | Public controlled status and lifecycle; durable autostart and pause. |
| TER-08 | MISSING | P0 | Execution journal and recovery | Owner persistence decision; EVENT_QUEUE volatile policy | In-memory queues/job/index | Restore waiting work paused and interrupted last step, normal trigger/event startup; resume all, no blind replay. |
| INPUT-01 | PRESENT | P1 | Input write-only scoped gateway | A19-006/054 INPUT_STATE_GATE | Input.register/seal/push/step, State.input_writer | Preserve no command injection or raw state capability. |
| INPUT-02 | MISSING | P0 | Concrete input/output modules | 1.8 inputs/osc.py, adapters/osc.py, runtime/osc.py | No concrete input/output providers in local selection | Real selected sources and outbound adapters; validate roots. |
| EXP-01 | NOT_SELECTED | P0 | Expression definitions and evaluation | EXP_DEFINITION_SOURCE, EXP_EVALUATION, EXP_EFFECT_BOUNDARY | system/lib/expressions.py; foundation_cp.py; REST tests | Normal local profile rejects exp config; bind actual source and restricted CS, verify read-only behavior. |
| EXPOSE-01 | PARTIAL | P0 | Named services and ordered startup | Pinned Port Editor v0.2.0; latest owner order | HC Expose registry/order; local empty catalog | Stable protocol:name, declaration vs runtime endpoint, real provider registry. |
| EXPOSE-02 | MISSING | P0 | Per-service port configuration and lifecycle | Pinned Port Editor: web/rest <name> <port>\|start\|stop\|reload\|status | Bulk start/close only | Protocol-agnostic configurable listener and individual lifecycle through CS. |
| EXPOSE-03 | PARTIAL | P1 | Port inventory and independent View | Owner labels and MenuPanel View | expose_ports.py, setup/expose, \|EXPOSE in onboarding | Actual installed tool, binding conflict checks and real selectable transport configs; conventional labels not process identity. |
| EXPOSE-04 | NOT_SELECTED | P0 | REST $/# mapping and listener | REST_GET/MODES/SECURITY_AND_SELECTION | rest.py, rest_http_cp.py, tests; absent from normal composition | Configured EXP and REST mounts, selected ingress and authorization. |
| EXPOSE-05 | MISSING | P0 | OSC inbound/outbound | 1.8 OSC modules; EXPOSE_OSC_OWNERSHIP, ESP8266 OSC-out-only | No OSC transport implementation found | Restore protocol codec/ports/buffer/route with selected input/output boundaries. |
| EXPOSE-06 | MISSING | P1 | Serial/Telnet and NodeManager | NODEMANAGER/SERIAL_CS, target provisioning | Generic HC binding only | Real selected transports and PC provisioning; removable on target. |
| EXPOSE-07 | MISSING | P1 | Static web and nanoCMS | Pinned Expose architecture + Web Base + Port Editor | No equivalent implementation found | Selected static HTTP and separate #WEB/recursive page projection; public declaration in applicable build, not mandatory listener. |
| EXPOSE-08 | MISSING | P1 | Outbound HTTP GET/POST | 1.8 hget/hpost and http_transport | No generic equivalent found | Migrate demonstrated helpers with result targets; audit additional verbs separately. |
| VIEW-01 | PARTIAL | P0 | Named View creation/switch/template resolver | 1.8 new.py, layout/definitions.py, instances.py, focus.py; init.cs | ViewEngine and ViewSession onboarding only | Generic new/switch/back/remove and selected route resolver; normal runtime session. |
| VIEW-02 | PARTIAL | P0 | View state and local/cross-View addresses | 1.8 help/symbols.md, targets.py, bindings.py; owner CODER:q | ViewSession in memory; ConsolePanel binding only \| | Separate \| owner, \|:field and \|name:panel, buffer/meta/history, target/qtarget, literal label and read-only projections. |
| VIEW-03 | PARTIAL | P1 | Recursive geometry and measurement | 1.8 parser/render; docs/specs/layout-engine.md; uploaded corpus | engine.py rows/cells h/w, plan_layout | Width-aware measure, wrapping, small terminals, directional borders (W/WS/WE present in corpus; semantics to verify). |
| VIEW-04 | PARTIAL | P0 | Generic Panel contract and concrete modules | 1.8 cs/label/list/monitor/q/qcue/qmon; measure/build_payload/get_targets/FOCUSABLE | ConsolePanel branches kind in cs_host; MenuPanel separate | Independent panel types and shared renderer; actual list panel missing, Q projection integration pending. |
| VIEW-05 | PARTIAL | P1 | Editor, focus, wrapping and scroll | 1.8 modules/cs, monitor, list; input.py | Single shared editor/history/scroll; one editor required | Per-instance editor buffers, lines=n, wrapped cursor, independent focus and scroll, terminal width handling. |
| VIEW-06 | PARTIAL | P1 | Single redraw ownership and diff rendering | 1.8 render.py, terminal.py, payload.py | CS host full erase on frame snapshot change; menu host popup | Generic active View-only renderer, dirty regions/diff, no background draw. |
| VIEW-07 | MISSING | P1 | Alt key bindings and real shortcuts | 1.8 bind/binds/unbind, keymap.py, init.cs | ShortcutRegistry copied; labels visible, input choose only | Persistent CS key bindings and scoped shortcuts; real key routing. |
| VIEW-08 | MISSING | P0 | Durable \| View instances and reload | 1.8 layout/persistence.py; help/layouts.md: \| SSOT | ViewSession memory only | Persist definitions/metadata/bindings/active handle; no parallel writable snapshot; safe reload. |
| VIEW-09 | MISSING | P1 | Q/CODER/HELP/QMON real integration | Owner templates and \|CODER:q; 1.8 qmon/qcue source | Geometry-only stand-ins; no live selected Q panels | Same chat Panel id q, QMON reads existing instances; queue projection; no new Q-runtime features. |
| VIEW-10 | PARTIAL | P1 | MenuPanel hierarchy and dialogs | Owner #SETUPS; KE/LMTS standalone primitives | MenuPanel, DialogSession, menu_host | Unify renderer/input with other Panels; runtime scheduler-safe dialogs and direct shortcuts. |
| MODULE-01 | PARTIAL | P0 | Five primitive module families | A19-022/023; pinned manifest; D-011–014 | System library commands/adapters/panels; missing complete USER/input/output support | Command/input/output/adapter/panel, versioned view→panel delta; View composition not sixth type. |
| MODULE-02 | MISSING | P1 | Extension package lifecycle | Pinned 01_Extension_Lifecycle and 02_Module_Manifest_Schema | No complete manifest install/validate/load/disable/remove path | Validate capabilities/roots/entrypoints/tests; cleanup and no privilege from manifest. |
| MODULE-03 | PARTIAL | P0 | Full dependency ownership and closure | D-014, CodeMarkup/source contracts | Snapshot and local_profile ordinary Python closure | Audit all owners, resources, CS and template refs, host and external dependencies. |
| BUILD-01 | PARTIAL | P0 | Runnable selected artifact and physical pruning | A19-041/042/043, TARGET_PRUNING | Snapshot.emit writes selected mapped source files only | Include launcher and declared selected resources, physically omit unselected, run emitted artifact. |
| BUILD-02 | MISSING | P1 | Build tool View and actual MP provisioning | D-006; BUILD_TARGET_PROVISIONING; NodeManager | No actual complete tool or MP artifact in tree | Select target/features, configure on PC, strip optional transports, deploy and test hardware. |
| SEC-01 | PARTIAL | P0 | Error/Log buffers and operator visibility | ERROR/LOGGING Model contracts | ErrorSystem/LogSystem exist; Boot defaults limit=0, log off | Configured limits/modes, controlled diagnostics and required durable policy, no private config exposure. |
| SEC-02 | NOT_SELECTED | P0 | AC/IAM/DWH protected foundation | Current security/ownership Model; foundation_cp.py | Existing code; local config rejects AC and custom mounts | Explicit secured profile and actual live acceptance; do not weaken security to enable UI. |
| TEST-01 | PARTIAL | P0 | Native vs end-to-end acceptance | FOUNDATION_19 owner 258/258 at dcf4d46 | Current expected 267; fixtures for TER/View/REST | Run current suite then real operator/runtime/artifact tests for each capability. |
| TEST-02 | UNVERIFIED | P1 | Official CW validation and correspondence | F14; current Model unlocked | No official validator execution | Map current source and tests to exact pinned Model; no lock change. |

## Actual legacy command surface

Read 1.8 system/library/help/command_surface.md and recursive tree, with targeted handler inspection. Existing command files are migration inputs; preserve working algorithms where compatible, not merely names. No claim that every legacy command body was revalidated in this audit. Actual legacy helper list, not v41's broader unverified merge/HTTP verb mentions. No new user-visible command spellings decided here.

| 1.8 command | Status in normal local 1.9 | Existing 1.9 surface | Remaining correspondence |
| --- | --- | --- | --- |
| / | PARTIAL | /help, /clear, /greeting, /exit | Time, generic View/monitor switch, health; shared slash owner. |
| add | MISSING | — | Append $/#/& according to owner; existing add.py. |
| bind | MISSING | — | Alt shortcut to raw CS line; use keymap.py behavior. |
| binds | MISSING | — | Inspect stored key bindings. |
| cat | MISSING | — | Readable state/runtime object projection, not just get. |
| cp | MISSING | — | Copy symbol/subtree, no overlap or runtime-object copying. |
| cycle | MISSING | — | CP mode; source snapshot and runner lifecycle. |
| echo | MISSING | — | Explicit output; restore or accept equivalent. |
| emit | PARTIAL | event.emit | Event name/grammar and equivalence. |
| export.code | MISSING | — | Code/tree export src dst. |
| export.file | MISSING | — | File export src dst. |
| export.json | MISSING | — | Structured JSON export. |
| get | PARTIAL | get | Exact $/# plus selected ?; other roots/legacy semantics not all supported. |
| hget | MISSING | — | Explicit output and URL or symbol. |
| hpost | MISSING | — | Explicit output, URL and raw body. |
| import.code | PARTIAL | import.code (with #SETUPS) | Atomic UTF-8 tree to # only; protected config gap D1. |
| import.file | MISSING | — | Generic file→symbol. |
| import.json | MISSING | — | JSON text symbol→# structure. |
| import.list | MISSING | — | Ordered list import. |
| loop | MISSING | — | CP loop over & routine. |
| ls | PARTIAL | ls | Immediate children and > inventory; other roots. |
| map.files | MISSING | — | Existing legacy mapping source. |
| map.structure | MISSING | — | Existing legacy mapping source. |
| mk | MISSING | — | Explicit empty node/list creation. |
| mv | MISSING | — | Structural move and atomicity policy. |
| new | MISSING | — | Named View creation; existing compose API is not CS command. |
| on | MISSING | — | Define trigger-event binding through current TER. |
| q | DEFERRED | Existing separate Q composition | Do not rewrite; preserve selected integration, audit exact registrations later. |
| qc | DEFERRED | Existing separate QC composition | Same; not normal local selected command. |
| reload | MISSING | — | Owner-scoped validated reload: help/roles/prompts/routines/layout/config/commands/adapters/inputs; no dynamic bypass. |
| rm | PARTIAL | delete | Exact entry only; subtree/runtime deletion absent. |
| run | PARTIAL | run.start/stop/flush | Start enables a named runner, does not submit a command/routine. |
| set | PARTIAL | set | Typed JSON and $/# literal assignments; remaining roots. |
| trig | MISSING | — | Expression, onchange, cron, pulse. |
| unbind | MISSING | — | Remove shortcut binding. |

Current local ordinary registry: get/set/delete/ls/state.eq/run.start/run.stop/run.flush/event.emit/help//help (help and /help are separate names), plus conditional import.code. Local presentation controls live outside registry. CW, security, test, Q and onboarding command registrations are separate compositions; not discarded and not counted as normal local CS.

## Concrete source findings

| ID | Priority | Evidence class | Finding and required correction |
| --- | --- | --- | --- |
| D1 | P0 | Confirmed static contract mismatch | CLEAN-005 forbids raw protected /config reads by ordinary CS, including import. collect() in import/code.py accepts regular UTF-8 files within installation root; ignore rules do not exclude config/ or config.json. Normal local import is bound to this root when #SETUPS exists. Prevent direct and recursive reads of protected files using explicit source policy, including symbol-resolved paths. Add negative tests with synthetic config, not real secrets. |
| D2 | P0 | Confirmed integration gap | AIGMos.py restore returns three empty dicts. Normal BOOT never restores TER definitions; run.start enables existing runner, and no operator-facing definition or routine admission exists. Bind specified FILE documents and actual CS; fixture definitions do not demonstrate working automation. |
| D3 | P0 | Confirmed closure gap | Snapshot captures system/ only; select and emit write mapped source paths. Launcher, library/setups, .tmpl files needed by host are not part of emitted selected source closure. Need resource/host closure and real runnable artifact gate. |
| D4 | P0 | Confirmed integration gap | Local _local_config accepts only absent/empty expose.boot_order; onboarding passes empty provider catalog and build has no expose_setup. Expose cannot configure or start a real transport in this profile. Use pinned Port Editor rather than designing new semantics. |
| D5 | P0 | Confirmed design gap | Normal main creates one CS View directly rather than using ViewSession. ConsolePanel branches by kind and shares one editor/transcript; compose_console requires exactly one editor. Cannot satisfy xx or QMON/Q/CODER/HELP via real selected panels. Geometry fixtures are not integration acceptance. |
| D6 | P1 | Confirmed UI gap | cs_host clips instead of wrapping, uses one-line measurement and erases on snapshot change. menu_host is popup selection, not common renderer. Legacy has independent panel input/measurement/payload/focus/scroll/diff behavior. |
| D7 | P1 | Confirmed persistence gap | Setup initialization marker in basic SQLite, resources in separate #SETUPS SQLite. No cross-database atomic commit; existing nonempty tree is treated as initialized without checking required entries. Explicit interrupted provisioning and resource migration policy needed. |
| D8 | P1 | Validation order gap | BOOT validates explicit expose order after binding factory composition. Validate full selected config before side effects; verify factory construction has none. No evidence of actual listener leak. |
| D9 | P1 | Confirmed configuration gap | Normal local root allowlist excludes exp and log/error configuration. Boot constructs default unbounded buffers (limit=0), log mode off except mandatory failure traces. Core services exist but operator configuration/projection not composed. |

## Proposed execution order

1. Stabilize baseline: owner run current native suite and real startup, fix D1 protected source policy, record actual feature-selected build and exact command/resource inventory. No new UI features while base gaps remain.
2. Restore basic CS/state command families from 1.8 under new registry/authorization/ownership rules. Ordered & and runtime symbol owners first; then data operations, import/export/map, help. Reuse existing code where semantics match.
3. Make real TER operational: specified durable definition loader, trigger/event definition surface, routine admission, status/lifecycle, CP modes and recovery journal. Preserve current kernel and fail-closed boundaries.
4. Restore generic View/Panel contract, common session, binding and rendering, persistence and shortcut dispatch. Use original templates as regression corpus; qmon primary integration target with |Q:q, |CODER:q, |HELP:q. No bespoke tool hosts.
5. Compose actual selected Expose providers and Port Editor lifecycle. Bind EXP/REST and OSC, then other selected transports and web scope. Expose tool and onboarding are consumers of same generic mechanisms.
6. Close module manifests, full resource and source dependencies, selected build emission, CP/MP deployment, live security/durability acceptance and Model correspondence. Q enhancement remains deferred.

Priorities are proposed, not newly approved design. Parallelizable implementation can be scheduled only after dependency/owner mapping. Keep original source contracts unchanged. Audit is not full per-line contract verification, complete test mapping or an official CW validation. Need further exact command semantics and full contract-by-contract evidence, including latest owner decisions not yet in repo. Do not extrapolate feature completion from fixture tests or from file presence.

## Owner-provided additional command evidence (screenshot, 2026-12-05)

The owner supplied a /help screenshot after the pinned 1.8 tree comparison. It is broader than that snapshot (its filename indicates 2026-06-28; exact Git revision not established). Treat it as additional historical functionality evidence, not proof of implementation at the pinned revision or an instruction to copy the old syntax unmodified. Screenshot plus pinned inventory yields 48 distinct displayed command/family labels, not the number of concrete commands. 13 additional labels: bot, dmx.out, eval, export, import.table, math, osc, package, shopping, test, trig.reset, um, web. Family labels do not imply executable root commands in 1.9. Full subcommand set remains to inspect.

| Label | Screenshot syntax / description | Current finding | Follow-up |
|---|---|---|---|
| add | add[.val\|.line] <target> <source> | MISSING | Additional append modes; inspect exact source. |
| bot | bot.role.train\|bot.role.validate <role_ref> q.<alias> <goal_ref> [suite_ref] [scope_ref] [output_ref] | DEFERRED | Existing bot role capabilities; preserve, not new Q development. |
| dmx.out | Send a validated #MEM:DMX:<universe>:<sub> frame as ArtDMX/DMX output. | MISSING | Optional output module; separate from Expose ingress. |
| emit | emit @event \| emit !trigger | PARTIAL | Current event.emit only; trigger emission missing. |
| eval | eval [<$\|#\|& output>] <?expression> [inputs...] | PARTIAL | Expressions exists; explicit eval command and input/output binding not shown. |
| export | export exp [replace] | MISSING | Expression export; reconcile family root into concrete command path, not implicit fallback. |
| get | get <output> <symbol> | PARTIAL | Current get <address> returns CSo; explicit output form missing. |
| import.table | import.table [--dry-run] <csv_source> #target:table | MISSING | CSV import, dry-run, table validation. |
| ls | ls [target\|prefix*] | PARTIAL | Optional target and wildcard/prefix semantics need correspondence. |
| map.files | map.files #input [$output] | MISSING | Optional explicit output. |
| map.structure | map.structure #input [$output] | MISSING | Optional explicit output. |
| math | math.<op> <output> <values...> | MISSING | Exact selected operations and result target; operation set not evidenced by screenshot. |
| osc | osc.send <host> <port> <address> <arg1> [arg2 ...] | MISSING | Outbound optional capability; not EXPOSE. |
| package | package.<status\|list\|install\|remove\|check> optional data packages | MISSING | Optional data package lifecycle; verify contract/source. |
| q | q[.alias] <target> [scope_binding] <prompt...> | DEFERRED | Preserve target/scope semantics; exact current selected interface audit pending. |
| qc | qc[.<alias>[.r.<role_path>]] <output> [scope_binding] <prompt...> | DEFERRED | Preserve role/scope/explicit output; verify current equivalent. |
| reload | reload [help\|roles\|role <name>\|prompts\|routines\|exp [path]\|layout\|config\|commands\|adapters\|inputs\|all] | MISSING | EXP reload included; protected owner loader. |
| shopping | shopping.<op> [payload_symbol] | UNVERIFIED | Screenshot evidence only; classify optional domain package, not HC or mandatory foundation. |
| test | test <contracts\|system\|exp\|usermodules\|tools\|all> | PARTIAL | Native test command exists in developer composition; verify these groups. |
| trig | trig !name <expression> | MISSING | Full trigger declaration surface. |
| trig.reset | trig.reset !trigger | MISSING | Reset operation; verify trigger state/pulse semantics. |
| um | um.check/add/update/ls/info/rm/pack user modules | MISSING | Manifest-driven USER lifecycle; exact concrete commands to verify. |
| web | web.start [port] [bind_ip] \| web.stop \| web.status | MISSING | Legacy static web lifecycle; reconcile named service contract, not mandatory listener. |

Critical additions to foundation order: explicit output-target form of get, native eval and EXP reload/export, math operations, import.table, trigger reset, package and USER module lifecycle, DMX/OSC output, and web lifecycle. Existing contract and source evidence must establish exact semantics before implementing. Shopping is optional domain functionality, not a foundational dependency; bot/Q enhancements remain deferred. No runtime changes or tests executed. The earlier 35-entry table is the pinned Git comparison only, not the complete historical feature set.
