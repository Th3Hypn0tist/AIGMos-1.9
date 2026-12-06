# AIGMos 1.9 — Foundation restoration worklist v0.2.0

2026-12-05 | UNLOCKED development plan | branch dev/q-qc-runtime

Active task queue for foundation work. This supersedes the older *execution order* in FOUNDATION_19.md/TODO.md, not the architecture decisions or canonical contracts. The audit remains evidence; this is the execution/status SSOT for this restoration phase. Baseline audit HEAD ce3924d142ea8537be511581886ee30a76be406d; latest owner-tested runtime 973709d23b4a9dfe2cdfa56ff31363a4ab70f8af.

## Progress

- 74 actionable tasks in 9 workstreams, all OPEN at creation (remaining acceptance work, not a claim that existing code is absent).
- Last owner-confirmed native test: 276/276, ERROR 0, 3778.080 ms, associated with requested runtime `973709d23b4a9dfe2cdfa56ff31363a4ab70f8af` (owner did not supply local SHA). Previous: 275/275, 4494.014 ms.
- Audit: 58 capability rows (4 present, 29 partial, 21 missing, 3 not selected, 1 unverified); 48 historical command/family labels, 9 concrete findings. Audit counts are not task counts or completion percentages.
- Current native expectation: 284 (+3 ordered-list/routine cases beyond 281); last owner-confirmed result 276/276. Observed suite time reduction 715.934 ms (15.93%). Independent local SHA attestation and interactive onboarding/Expose return evidence are still absent.
- Current: 2 ACCEPTED (W00.01–02), 1 OWNER_TEST_PASS (W00.00), 4 IN_PROGRESS (W00.03–04, W01.01, W02.01), 67 OPEN. Historical source label coverage 48/48 (35 Git pin + 13 owner archive). Checked tested runtime HEAD `973709d23b4a9dfe2cdfa56ff31363a4ab70f8af`.
- **Next: owner native retest (284); continue W02.01 append/index and W01.01 owner routing, W00.03 trace.** W00.04 unresolved inspection policy remains tracked, not guessed. Lazy fixture optimization owner-tested 276/276. Previous native gate passed. W00.00 interactive onboarding/Expose return remains outstanding; no full acceptance claimed. W00.01 accepted for the current trusted local CP import boundary only, not future FILE/export or hostile filesystem behavior. W00.02–03 remain source evidence gates.

## Rules and acceptance

A19-002 / CLEAN-001: modularize and optimize actual 1.8; preserve demonstrated capabilities across the UNION of valid selected builds, no removal without approved equivalent. Read existing source and contracts before each increment; no invented semantics for screenshot-only evidence. HC = CS, STATE, INPUT, TER, EXPOSE; TER indivisible, MP compatible, zero external dependencies in AIGMos, isolated external adapters. All execution via CS and selected live AC; no privilege from manifest/path. Q enhancements/KE repo work deferred; preserve existing Q stack and View projection integration. Model remains UNLOCKED. No changes to main.

**D-016 — Primitive-first migration (owner clarification, 2026-12-05):** no one-to-one legacy command copying; primitivize all restored behavior so the same semantic operation is implemented only once. Before implementation, compare legacy algorithms with existing 1.9 primitives, identify semantic duplicates across command families, assign a single owning implementation and explicit consumer dependencies, and compose commands through the existing authorized interfaces. Do not merge distinct semantics or move optional functionality into HardCore just because it is shared. Preserve selected build boundaries and original test expectations. W00.03 maps requirement → existing/missing primitive → owner → consumers → dependencies → tests. Per-feature work must resolve that mapping before adding code. See [DECISIONS.md](DECISIONS.md), D-016.

**D-017 — TER requires no EXP:** Applies to the entire TER mechanism, not only predicates. No implementation, build, boot, testing or scheduling prerequisite on EXP. Optional EXP-consuming CS commands retain their own selection/dependency requirements; they are not TER mechanism dependencies. Preserve A19-009/010/025 and test TER with EXP absent.

**D-018 — Expose port identity:** Port belongs to identity and may be USB. This explicitly supersedes the pinned Port Editor protocol:name-only identity rule for 1.9. No numeric-network-only model; retain protocol-specific binding/lifecycle semantics. Resolve exact serialization and port-change lifecycle from evidence before implementation.

Status vocabulary: OPEN / IN_PROGRESS / IMPLEMENTED_TEST_PENDING / OWNER_TEST_PASS / BLOCKED / ACCEPTED. Use ACCEPTED only after relevant real selected runtime/target acceptance, not fixture presence. Each task records evidence refs, changed paths, commit SHA, new regressions, actual test result, remaining blocker and next task. One coherent increment at a time; update this table and handover pointer. Dependencies below are proposed scheduling prerequisites, not a new runtime dependency graph; independent rows may be completed earlier only after evidence gates. P0/P1 are proposed priority, not architecture classifications. Every row must be mapped to actual current contract/source before implementation; audit refs below refer to BASIC_CAPABILITY_AUDIT_v0.1.0.md.

Source pins: legacy Th3Hypn0tist/AIGMos@20383e681dd49f3be33070dba41bbcdc4034ef63; reused USER/Expose Th3Hypn0tist/AIGMos_docs@535c1dacfc4ee72f1fbc00dedea3f3672178dbe2. Screenshot /help supplement dated by filename 2026-06-28, exact revision unknown. Model pin must be rechecked, prior CW_CORE 1.6.0 / CCF 2.6.0 / NT 1.19.0 / Rules 4.4.0. Older uploaded specs are not current validation authority.

## W00 — Baseline, evidence and urgent correctness

| Task | Priority | Prerequisites | Audit refs | Status | Work | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| W00.00 | P0 | — | TEST-01 | OWNER_TEST_PASS | Verify HEAD and owner native run | Record actual SHA, TOTAL/OK/ERROR/time; expected 271 is not a pass. Run actual AIGMos.py startup, onboarding, Expose return. |
| W00.01 | P0 | W00.00 | BOOT-04, STATE-05, D1 | ACCEPTED | Close protected configuration import boundary | Synthetic config/config.json tests: direct path, recursive directory, symbol-resolved source and selected source alias cannot read protected configuration. Preserve permitted setup import. |
| W00.02 | P0 | W00.00 | F02, screenshot supplement | ACCEPTED | Recover exact historical revisions and command bodies | Map 48 displayed labels to concrete commands, source refs, syntax, effects, roots, targets and tests; distinguish unavailable source from verified implementation. No invented math/EXP/domain operations. |
| W00.03 | P0 | W00.02 | TEST-02, MODULE-03 | IN_PROGRESS | Establish requirement and primitive trace matrix | Audit exact latest Model, reused locked contracts and owner decisions per task; record conflicts and explicit equivalents. Map semantic primitives across consumers, existing implementation or gap, single owner, declared dependencies, targets and tests; no duplicate implementation. Preserve unlocked status. |
| W00.04 | P0 | W00.01 | SEC-01, D9 | IN_PROGRESS | Error/Log configuration and inspection | Validate limits/modes, mandatory failed CS trace even off, redaction, actor when AC active, authorized diagnostics; decide durable vs volatile policy from contracts. |

## W01 — CS and symbol owners

| Task | Priority | Prerequisites | Audit refs | Status | Work | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| W01.01 | P0 | W00.02 | CS-01, CS-02, STATE-01 | IN_PROGRESS | Complete root grammar and address ownership | Single root grammar; $ named list dots and colon key, # recursive paths, & ordered lists, !/@/% TER, \| View, ? EXP, > Expose. No universal raw write access; malformed addresses rejected. |
| W01.02 | P0 | W01.01 | CS-02, CS-04 | OPEN | Reference resolution, literals and typed arguments | Preserve raw JSON/prompt tails, quotes, exact/embedded references per actual contract; bound expansion/cycles and missing values; preserve typed Outcome/CSO. |
| W01.03 | P0 | W01.01 | CS-03 | OPEN | Protected executable reference dispatch | Restore applicable direct symbol execution with bounded recursion and ordinary CS/AC admission, not arbitrary eval. View switches delegate to View owner. |
| W01.04 | P0 | W01.01 | CS-05, MODULE-03 | OPEN | Recursive command discovery/index and exact binding | SYSTEM foo/bar.py→foo.bar; USER →u.foo.bar; namespace non-executable unless concrete file. Build-selected declarations, no fallback/dynamic import escape, duplicate rejection. |
| W01.05 | P1 | W01.02 | CS-04, screenshot get | OPEN | Result-target convention | Verify get <output> <symbol> and other source/output signatures; preserve current read result path only if compatible; destination write authorized, failure leaves destination unchanged. |
| W01.06 | P1 | W01.04 | CS-06 | OPEN | Single short/long and family help authority | Derive /help listings from same selected command metadata; recursive family navigation, per-command detailed usage, permission filtering; no parallel handwritten HELP catalog. |
| W01.07 | P1 | W01.04, W05.02 | CS-07 | OPEN | Slash commands and generic controls | Restore applicable /time, /clear, /greeting, /exit, /cs, /q, /monitor, /health and validated reload route; owner-scoped effects. Q-specific behavior follows existing Q integration. |

## W02 — STATE, data commands and adapters

| Task | Priority | Prerequisites | Audit refs | Status | Work | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| W02.01 | P0 | W01.01 | STATE-02 | IN_PROGRESS | Ordered & routine primitive | Store/read/update/delete/append ordered lists, numeric order preserved, snapshot on admission, persistence through selected owner. Required TER foundation, not optional Q. |
| W02.02 | P0 | W01.01 | STATE-01, STATE-03 | OPEN | Create and navigate named state | Restore mk, get, set, ls (optional target/prefix as verified), cat, rm/delete; empty vs missing, subtree vs leaf, root-specific operation validation. |
| W02.03 | P1 | W02.01, W02.02 | STATE-03, screenshot add | OPEN | Append operations | Restore add and verified .val/.line variants for $/#/&, reject unsupported roots; append-only semantics preserved. |
| W02.04 | P1 | W02.02 | STATE-04 | OPEN | Copy/move/remove subtree | Port cp/mv/rm owner-aware structural algorithms; src dst, no self/overlap, no !/@/%/\| structural copy, collision policy; atomic failure within supported adapter; no fake cross-store transaction. |
| W02.05 | P0 | W00.01, W02.02 | STATE-07, STATE-08 | OPEN | Adapter contracts and root routing | Select MEM/FILE/SQLite/PSQL as applicable; deterministic mounts, no fallback across declared root, CP/MP boundaries, explicit durability and isolated dependencies. |
| W02.06 | P1 | W02.05 | STATE-08 | OPEN | Persistence classification and write identity | Verify durable/buffered/volatile policies, history append vs snapshot coalescing, owner identity preserved through helpers; no unrestricted raw adapter handle. |
| W02.07 | P1 | W01.05 | CS-04 | OPEN | echo and result/display operations | Restore demonstrated echo or approved equivalent with correct CSo and no accidental state mutation. |

## W03 — Import, export, map, math and EXP

| Task | Priority | Prerequisites | Audit refs | Status | Work | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| W03.01 | P1 | W00.01, W02.04 | STATE-05 | OPEN | Shared file I/O source/destination policy | Constrain selected sources and destinations, preserve filename extensions, prevent traversal/symlinks/protected config access; define atomic publication and clear failure behavior. |
| W03.02 | P1 | W03.01 | STATE-05 | OPEN | import.file and import.code | Reuse 1.8 semantics where compatible; keep current atomic tree import and generic #SETUPS path; test single file/tree and invalid/empty input. |
| W03.03 | P1 | W03.01, W02.01 | STATE-05 | OPEN | import.json and import.list | Verified symbol→structure and ordered list semantics, schema/value validation before mutation, round-trip regression. |
| W03.04 | P1 | W03.03 | screenshot import.table | OPEN | CSV table import | Retrieve actual contract and source; dry-run, mapping/validation, no mutation on dry-run or invalid source. |
| W03.05 | P1 | W03.01, W02.04 | STATE-05 | OPEN | export.file / export.code / export.json | Restore source-first exports and round-trip tests; protected config not accessible; atomic output policy. |
| W03.06 | P1 | W02.02, W01.05 | STATE-06 | OPEN | map.files and map.structure | Reuse existing mapping code; deterministic traversal, optional output and bounded result. |
| W03.07 | P1 | W01.05, W00.02 | screenshot math | OPEN | Math command family | Recover real subcommands and coercion/errors; exact recursive paths, explicit result target, MP selection where supported. |
| W03.08 | P0 | W01.02, W02.05 | EXP-01 | OPEN | Select and bind EXP source | Reuse Expressions, exact definition source/path, read-only effect ceiling and recursion guard; actual normal profile. |
| W03.09 | P1 | W03.08, W01.05 | EXP-01, screenshot eval | OPEN | eval, EXP import/reload/export | Recover existing input bindings and output semantics, protected reload, export exp [replace] correspondence; no arbitrary Python execution. |

## W04 — TER and execution recovery

| Task | Priority | Prerequisites | Audit refs | Status | Work | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| W04.01 | P0 | W02.01, W02.05 | TER-01, TER-02, D2 | OPEN | Durable TER definition owners | Separate triggers.json/events.json/runners.json (A19-044/056), validate full candidate reference closure; actual BOOT restore not empty fixture; no initial accidental firing. |
| W04.02 | P0 | W04.01 | TER-03 | OPEN | TER-owned trigger predicates | Restore existing TER predicates and unchanged/rising edge semantics via restricted CS; no EXP dependency or direct STATE writes. Verify with EXP absent from selected build. |
| W04.03 | P0 | W04.02 | TER-03, screenshot trig.reset | OPEN | onchange, cron, pulse, reset | Port legacy clock/pulse/change behavior; deterministic tests for edges, timing, reset and restart. MP-compatible subset selected explicitly. |
| W04.04 | P0 | W04.01, W04.02 | TER-04 | OPEN | trig/on/emit public definition and dispatch | Protected creation/removal/reload and event admission; current Trigger→Event→Runner chain, no legacy direct dispatch bypass. |
| W04.05 | P0 | W04.01, W02.01 | TER-05 | OPEN | run and routine admission | Execute actual single command and & routine through authorized Runner; run.start alone is not admission; snapshot immutable admitted steps, bounds and errors. |
| W04.06 | P0 | W04.05 | TER-07 | OPEN | Runner lifecycle/status | Restore % status/step/mode, stop/flush/pause/resume and autostart according to current contracts; live state separate from definitions. |
| W04.07 | P1 | W04.06 | TER-06 | OPEN | CP cycle and loop, MP once | A19-067 runner.modes once/all; exact selected CP modes, shared CS semantics, no CP dependencies in MP. |
| W04.08 | P0 | W04.06, W02.06 | TER-08 | OPEN | Durable execution journal | Track admission, completed steps/outcomes, active step, pending external effect and waiting work; decide journal transaction boundaries, do not persist active call handles. |
| W04.09 | P0 | W04.08 | TER-08 | OPEN | Restart and recovery controls | Waiting jobs paused, interrupted last active step visible, triggers/events normal, no replay of volatile event queue; one resume-all recovery operation, final name/policy confirm; no blind external-effect replay. |
| W04.10 | P0 | W04.04, W04.07, W04.09 | TER-01, TEST-01 | OPEN | Real CS→TER acceptance | Create definitions from selected commands, restart, send input, fire event, run routine and verify state; test stop/failure/queue bounds/recovery, not just direct fixture calls. |

## W05 — Generic View Engine and Panels

| Task | Priority | Prerequisites | Audit refs | Status | Work | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| W05.01 | P0 | W01.01 | VIEW-02, VIEW-08 | OPEN | View-owned \| state and addresses | One owner for \|NAME, \|:field, \|NAME:panel, meta, buffer/history; validate binding scope; no writable duplicate snapshot. |
| W05.02 | P0 | W05.01, W01.04 | VIEW-01 | OPEN | Normal runtime ViewSession and route resolver | Create/select/back/remove through protected CS and selected templates; same session mechanism for CS, onboarding, Expose; preserve inactive instances. |
| W05.03 | P0 | W05.01 | VIEW-04, D5 | OPEN | Independent Panel implementations | Extract CS/label/monitor from ConsolePanel branches; restore list; generic measure/payload/input/focus/clear contract from 1.8; no special-case hosts by tool. |
| W05.04 | P1 | W05.03 | VIEW-03 | OPEN | Full recursive geometry and text cells | Restore width-aware measure, row/cell h/w, literal text, wrapping, alignment/flow/va; verify directional W/WS/WE semantics before implementation; tiny/resize tests. |
| W05.05 | P1 | W05.03, W05.04 | VIEW-05 | OPEN | Independent input/editor state | Multiple CS panels, per-panel draft/history/cursor/scroll/focus, lines=n, Unicode cell width/wrapped input; xx.tmpl with two independent CS instances. |
| W05.06 | P1 | W05.03, W05.04 | VIEW-06, D6 | OPEN | Single active View renderer | Generic payload and frame diff/dirty region; one input/paint loop, inactive updates do not paint; menu panels share renderer. |
| W05.07 | P1 | W05.02, W05.05 | VIEW-07 | OPEN | Persistent shortcuts and focus | bind/binds/unbind, Alt-0..9, scoped MenuPanel shortcut input and focus routing through CS. |
| W05.08 | P0 | W05.02, W02.06 | VIEW-08 | OPEN | Durable View definition/state and reload | Restore bindings/active View/history and instance-specific state from owner, reload selected templates safely; no duplicate truth; restart regression. |
| W05.09 | P1 | W05.06 | VIEW-10 | OPEN | MenuPanel and modal dialogs | Generic #SETUPS hierarchy, seven dialog types, direct shortcuts, cleanup and resize; live scheduler-safe input/progress; no nested runtime or blocking scheduler. |
| W05.10 | P1 | W05.06, W05.08, W05.05 | VIEW-09 | OPEN | Existing Q/CODER/HELP/QMON integration | Reuse existing Q, qmon, qcue functionality and current Q stack, three chat Panel ids q; \|Q:q, \|CODER:q, \|HELP:q; projection does not instantiate bots. No Q expansion. |
| W05.11 | P1 | W05.04, W05.09, W05.10 | VIEW-03/09, TEST-01 | OPEN | View acceptance corpus | Ten original 1.8 templates unchanged as fixtures; qmon primary real integration, q/coder/help and xx; real terminal checks and no Q authorization bypass. |

## W06 — Expose, Input and Output

| Task | Priority | Prerequisites | Audit refs | Status | Work | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| W06.01 | P0 | W01.04, W00.03 | EXPOSE-01 | OPEN | Trusted service catalog and identities | Use pinned Port Editor except D-018 identity delta: port is part of identity, including USB; declared vs running separate, only selected real providers; verify exact > projection and serialization. |
| W06.02 | P0 | W06.01 | EXPOSE-02, D8 | OPEN | Per-service binding/lifecycle and ordered boot | Bind address/transport/port as applicable, preserve D-018 identity including non-network ports; start/stop/reload/status, validate before effects, ordered starts/reverse cleanup; collision/partial failure and port-change lifecycle tests; provide actual service start-time/status metadata for D-019. |
| W06.03 | P0 | W06.02, W03.08 | EXPOSE-04 | OPEN | Compose real REST provider | Existing rest.py/rest_http_cp.py and selected EXP/$/# contract; read/command modes and AC gates as specified, actual listener smoke and rejection tests. |
| W06.04 | P0 | W06.02, W02.05 | INPUT-01/02, EXPOSE-05 | OPEN | OSC IN | Reuse legacy codec/listener and selected INPUT write-only route; buffer/port and IPv4 behavior per contracts; no direct command injection. |
| W06.05 | P1 | W01.04, W02.05 | EXPOSE-05, screenshot osc/dmx.out | OPEN | OSC OUT and DMX OUT | Restore optional validated output commands/adapters; no ingress/Expose dependency; ESP8266 OSC-out-only target policy. |
| W06.06 | P1 | W06.02 | EXPOSE-06 | OPEN | Serial/Telnet and NodeManager | Selected serial CS and applicable Telnet transport; USB port identity per D-018; explicit target provisioning and removable transport closure; protected execution. |
| W06.07 | P1 | W06.02, W02.02 | EXPOSE-07 | OPEN | Static web and nanoCMS | Restore static server and named web lifecycle; separately implement existing #WEB/recursive pages and Web Base five primitives according to pinned contracts; no mandatory listener. |
| W06.08 | P1 | W01.05 | EXPOSE-08 | OPEN | Outbound HTTP helpers | Restore hget/hpost actual source grammar, output targets and safe transport/error bounds; other verbs only if evidenced. |
| W06.09 | P1 | W05.09, W06.02, W06.03, W06.04 | EXPOSE-03, D4 | OPEN | Real \|EXPOSE MenuPanel | Show IP/port (including USB when applicable), service name, actual start time and status per D-018/019; configure ports/order; distinguish verified Expose lifecycle from OS socket observations and conventional labels; no fabricated identity/time/availability. Independent View, usable from onboarding and installed runtime. |

## W07 — Module families, packages and onboarding

| Task | Priority | Prerequisites | Audit refs | Status | Work | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| W07.01 | P0 | W01.04, W00.03 | MODULE-01 | OPEN | SYSTEM/USER module manifest and ownership | Apply pinned five primitives and explicit versioned view→panel delta; entrypoints, capabilities, roots, policies/tests; no authority by path or manifest. |
| W07.02 | P1 | W07.01 | MODULE-02, screenshot um | OPEN | USER module lifecycle | Recover um.check/add/update/ls/info/rm/pack; validate, load, enable/disable, removal cleanup, compatibility and own-root tests. |
| W07.03 | P1 | W07.01, W00.02 | screenshot package | OPEN | Optional data package lifecycle | Recover exact package status/list/install/remove/check, validation and storage authority; no implicit dependencies. |
| W07.04 | P1 | W00.02, W07.01 | screenshot shopping/bot | OPEN | Classify remaining historical optional capabilities | Map optional shopping and bot.role commands to original source/spec; preserve accepted equivalent or documented unresolved gap, no new domain/Q work. |
| W07.05 | P0 | W03.02, W05.08 | BOOT-02, D7 | OPEN | First BOOT resource provisioning and reload | Generic import.code #SETUPS plus selected help/roles/prompts/routines/templates/keymap initialization; restart-safe marker/resource consistency; preserve existing edits. |
| W07.06 | P0 | W00.01, W07.05 | BOOT-04 | OPEN | Protected owner config reload and projection | Root config.json + selected config/<owner>.json; no boot.config or root role/layout/q/ai. Privileged loader, validated owner updates, restricted safe #SYSTEM:config projection. |
| W07.07 | P1 | W05.09, W06.09, W07.06 | BOOT-05 | OPEN | Onboarding and installed setup tools | Identity/storage/TER/selected adapters/modules/Expose; draft review, cancel no changes, explicit atomic publication. Existing config not silently replaced; installed administration uses protected updates. |
| W07.08 | P1 | W05.06, W07.05 | BOOT-03 | OPEN | Greeting as selected resource and startup UX | Clear → original aligned ASCII block → View; preserve scheduler progression; greeting resource declared in build; owner visual acceptance. |

## W08 — Build closure and acceptance

| Task | Priority | Prerequisites | Audit refs | Status | Work | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| W08.01 | P0 | W00.03 | MODULE-03, D3 | OPEN | Complete source ownership inventory | Map all source owners including existing Q/AC/DWH/IAM/REST; reconcile headers, actual imports, platform and external adapter dependencies; no hidden dependencies. |
| W08.02 | P0 | W08.01, W01.04, W07.01 | BUILD-01, MODULE-03 | OPEN | Resource/command/template/launcher closure | Include launcher, templates, #SETUPS inputs, help, role/prompt and other selected resources; validate CS refs and templates, reject missing/unselected dependencies; no source-only artifact pass. |
| W08.03 | P0 | W08.02 | BUILD-01 | OPEN | Physical selected build emission | Resolve CodeMarkup and target pruning, remove exclusive dependencies, verify selected artifact actually boots without checkout; no config-only pruning. |
| W08.04 | P0 | W08.01, W04.10, W06.03 | SEC-02 | OPEN | Selected secured CP foundation | Compose existing AC/IAM/DWH and adapters, live authorization and activation, deny/unselected tests. No fake grants or weakened boundary. |
| W08.05 | P1 | W08.03, W07.07 | BUILD-02 | OPEN | Build Tool as independent View | Target/features/dependency selection, validation and build report; own MenuPanel/View using shared mechanisms, no runtime dependency on tool. |
| W08.06 | P1 | W08.03, W06.06 | BUILD-02 | OPEN | Actual MP target provisioning | CP host configuration of target FILE and optional Expose; prune then validate, deploy ESP32-C6; ESP8266 selected constraints, actual device tests. |
| W08.07 | P0 | W04.09, W02.06, W08.03 | F13 | OPEN | Durability and real live integration acceptance | Power-loss/interrupted writes, restart, live adapter/service tests and resource measurements; separate fixtures, CP host and actual target results. |
| W08.08 | P1 | W08.03, W08.04, W08.06, W08.07, W05.11 | TEST-02, CLEAN-001, F14 | OPEN | Final correspondence and CW validation | All audit rows and 48 labels traced to actual selected capabilities/tests or explicit accepted replacement. Run pinned official CW lint/validate, report failures; owner approval before any lock/release. |

## Per-increment log

| Task | Commit | Evidence / tests | Result | Remaining / next |
| --- | --- | --- | --- | --- |
| — | ce3924d | Audit baseline only | No new tests | W00.00 |
| W00.00 | d733168101c47b769f111a55360a9a65c83ac3e1 | Branch HEAD verified; runtime comparison documentation-only; no push workflow runs returned. | BLOCKED: owner native/interactive results not received; 267 expected, 258/258 last confirmed. No runtime edits or assistant-side test execution. | Owner baseline, then W00.01. |
| W00.00 | 1b4282df633ced6e880a85d5ae3d7aa25bcba137 | Native CS group aliases and one regression | BLOCKED: owner result pending; expected 268 | Owner baseline, then W00.01. |
| W00.00 | f05c8f91a47d807a7d2356a61d58868eb216c6cd | Owner startup screenshot, native TEST selected in actual BOOT and one BUILD regression | BLOCKED: native output and interactive Expose acceptance pending; expected 269 | Owner `test all` in AIGMos, then W00.01. |
| W00.00 | 8cc536b98bb96ba94de442f34136dd4a3d044f84 | Missing TEST → TEST_RUNNER interface; preserve validator diagnostic | BLOCKED: owner retest pending; expected 269 | Start AIGMos and run `test all`. |
| W00.01 | b865855bf90e75f451d88af58eaa295355dfdeec | CLEAN-005, A19-016; 2 BUILD regressions | IMPLEMENTED_TEST_PENDING; expected 271; owner directed continuation before baseline result | W00.02 evidence recovery; native retest remains outstanding. |
| W00.00 / W00.01 | b865855bf90e75f451d88af58eaa295355dfdeec | Owner: TOTAL 271 / OK 271 / ERROR 0 / 4233.113 ms | W00.00 OWNER_TEST_PASS; W00.01 ACCEPTED in local CP scope | W00.02; interactive onboarding/Expose return remains open. |

### W00.00 baseline gate and W00.01 read-only preparation (2026-12-05)

- Checked branch HEAD: `e110d18e9b657013586de714efb74cd0902bfc2d`; runtime baseline unchanged at `b1cc61785cb3e5e33e1b6c5cb886793f1756f01b`. Three intervening commits compared; only development documentation changed.
- Owner commands: `git pull --ff-only`, `git rev-parse HEAD`, `python3 development_host.py test all`, `python3 AIGMos.py`. Record TOTAL/OK/ERROR/time, startup, onboarding (if applicable on a fresh instance), and Expose View return. Do not remove or overwrite installed configuration to exercise onboarding. Existing owner-confirmed result remains 258/258; 267 is expected only. No regression assessment possible before actual output.
- W00.01 evidence read at checked HEAD: `Model/CTRCT/CONFIG/PROTECTED_CONFIG_ACCESS.cw` (CLEAN-005), `Model/CTRCT/CONFIG/ROOT_CONFIG.cw` (A19-016), `system/library/commands/import/code.py`, `tests/system/test_build.py` (BUILD.local_import_code, BUILD.local_import_rejects). The current collect() walks regular files under its root without excluding protected configuration; bind() routes both ordinary and selected alias sources to collect(). Preserve current atomic replace_tree, bounds, filename extensions and generic #SETUPS import.
- Historical evidence read at `Th3Hypn0tist/AIGMos@20383e681dd49f3be33070dba41bbcdc4034ef63`: `system/cs/commands/import_code.py`, `system/cs/lib/file_import.py`, `docs/specs/IMPORT_EXPORT.md`. The actual historical handler supports source-first literal/symbol path and # destination, with deterministic text collection and subtree replacement; older prose examples differ from actual handler. Do not restore legacy clear-before-write or extension-only authorization as the 1.9 boundary.
- Next implementation is a correction to the existing common source-policy path, not a new import mechanism. Verify selected alias root handling and normal binding before editing; synthetic negative tests must cover direct, directory, symbol-resolved and alias paths; rejected imports leave destination unchanged and setup import remains permitted. Exact policy implementation deferred until baseline gate.
- Changed paths in this increment: this worklist and the v0.2.0 handover JSON only. No new tests, no changes to Model/main/Q or dependency decisions. Baseline status is blocked by required owner evidence, not by a known failing test.

### W00.00 – native CS test group clarification (2026-12-05)

Owner requires native tests through CS: `test all`, `test input`, `test cs`, etc. Existing `development_host.py` already uses HC.CS and the native test command. Restore direct group access for STATE, INPUT, TER and EXPOSE by explicitly partitioning the existing HC case registry; retain `test hc` and count each original case only once in `test all`. Existing group names and command spelling unchanged. One new CS regression checks group selection, unknown-group failure and non-duplication. Expected total 268; no owner run received. Run `python3 development_host.py`, then `test all` at CS prompt. Existing noninteractive invocation remains supported.

The ordinary selected local runtime currently excludes test fixtures by design (development/LOCAL_RUNTIME.md). This increment preserves that boundary; selection of a test-enabled normal development runtime remains an explicit follow-up, not a mandatory dependency of normal or MP builds. No changes to BOOT, Model, main or Q. W00.01 remains gated on owner baseline evidence.

Changed paths: development_host.py, system/library/commands/test.py, tests/system/test_hardcore.py, tests/system/test_cs.py, this worklist and the handover JSON. No tests run by assistant.

### W00.00 – remove development host, use actual AIGMos (owner clarification)

Owner reports AIGMos already starts and shows a normal CS View; screenshot of `test all` shows CS_UNKNOWN. Delete `development_host.py`. Move the explicit case catalog to `tests/system/native_catalog.py` (library binding only, no entrypoint or dispatcher). The real selected CP checkout BOOT binds the existing `test` command, native runner and groups through its own registry, including pre-BOOT onboarding's test action. Report through ordinary CSo / shared Error, not stdout behind curses. Native fixture execution remains synchronous, isolated by the existing fixtures, and does not prove live runtime/device behavior. Test effect is control (not available through restricted predicate evaluation). TEST and TEST_RUNNER are explicitly selected CP source owners; baseline and MP selections omit them. Full test-resource closure outside system/ remains W08 work, as does live security selection. No new dependencies or Model/main/Q changes. One new BUILD regression for actual CS input and CS groups, help, unknown group failure and preserved state. Expected 269; owner test not executed here. The earlier development_host commands in historical notes are obsolete.

Current operator workflow: `git pull --ff-only`, `git rev-parse HEAD`, `python3 AIGMos.py`, then `test all` in CS (or `test input`, `test cs`, etc.). No separate test host. Record native output and Expose return before W00.01.

### W00.00 – correct native TEST selection startup regression

Owner reports `ERROR: Local runtime composition or console failed` after f05c8f9. Static inspection identifies a definite selection error: `system/library/commands/test.py` declares TEST_RUNNER as a library dependency, but the explicit `local_profile.INTERFACES` omitted (TEST, TEST_RUNNER). The existing validator rejects that edge as `Forbidden dependency: TEST_RUNNER` before BOOT. Add only the missing explicit consumer/provider binding; no validation-policy relaxation. Surface precise ValidationError diagnostics at the launcher instead of masking them with the generic console error. The existing BUILD.real_closure and BUILD.local_native_test_command regressions cover this selection/startup; no additional cases. Expected 269, actual owner retest pending. The reported generic message alone does not establish that there are no other startup errors. Config and databases unchanged. W00.00 remains BLOCKED until owner output. W00.01 next.

Changed paths: system/lib/build/local_profile.py, AIGMos.py, this worklist and the handover JSON. No tests run by assistant.

### W00.01 – protected configuration import boundary

Read the exact current protected config and root config contracts, ConfigLoader, existing import/code.py, normal and onboarding bindings and BUILD tests at parent 8cc536b; prior pinned 1.8 evidence above remains applicable. Protect the installation root's config/ and config.json, as well as trusted selected source roots, in the existing collect path before file reads or tree mutation. Literal, exact symbol and alias sources share the boundary; selected alias cannot grant config access. Reject an entire candidate if traversal reaches protected config, including alias to a parent tree. Protect resolved config root/file identities in addition to lexical locations. Preserve current filename extensions, UTF-8 bytes/entry/depth bounds, permitted #SETUPS resource import, and atomic STATE replace_tree. Onboarding passes the installation root even when its resource source is the checkout. Conservative implementation choice: reject multiply linked regular source files because hard links can alias protected inodes; no protected-file scan or content access. This remains a trusted non-concurrently-modified local POSIX filesystem policy, not a proof against hostile filesystem races, bind mounts, arbitrary external copies or other future FILE/export commands (W03.01/W07.06). Nested public resource filenames config.json are permitted when outside protected locations.

New cases: BUILD.local_import_protected_config (actual BOOT/CS direct, recursive, symbol and hard-link rejection, destination unchanged, allowed resource), BUILD.import_selected_source_policy (actual CS dispatcher with isolated state fixture, alias/root/recursive/checkout and symbol rejection plus allowed alias). Expected 271 (269 + 2); no tests run here. Owner instructed moving the TODO list forward; W00.00 baseline is still BLOCKED, no pass inferred. W00.01 IMPLEMENTED_TEST_PENDING; W00.02 next for evidence recovery. Changed paths: system/library/commands/import/code.py, AIGMos.py, tests/system/test_build.py, this worklist and handover JSON. No changes to Model/main/Q, no new dependency.

### Owner native acceptance (2026-12-05)

Owner reported exactly `TOTAL 271 | OK 271 | ERROR 0 | 4233.113 ms`. Branch HEAD verified as b865855bf90e75f451d88af58eaa295355dfdeec; result associated with the requested runtime, not independently attested local checkout SHA. W00.00 native gate OWNER_TEST_PASS; interactive onboarding/Expose return still requires owner evidence. W00.01 ACCEPTED for current local CP import scope because the suite includes actual BOOT/CS regression plus selected source alias fixture. No claims beyond the documented filesystem threat model. The previous startup correction and actual-runtime test integration are covered by this suite. No new runtime changes or tests in this documentation increment. Next W00.02.

### W00.02 – historical command trace, first pass

Owner reconfirmed tests passed; no new count or timing supplied beyond 271/271 at requested runtime b865855. Checked branch HEAD 2fa3a148 (documentation-only since tested runtime). Added [HISTORICAL_COMMAND_TRACE_v0.1.0.md](HISTORICAL_COMMAND_TRACE_v0.1.0.md): 35 pinned source command labels with handler/help evidence, syntax, effects, roots, task mapping and available test references; 13 additional screenshot labels separated as unresolved source evidence. Found legacy parser's explicit output-write convention, semicolon CSV list import and old dotted fallback that must not be copied. No exact screenshot revision recovered. W00.02 IN_PROGRESS, W00.03 remains OPEN; verified-source trace can proceed while unresolved historical evidence remains tracked. No runtime edits/new tests. Changed paths: historical trace, worklist, handover.

### W00.02 – owner archive recovery

Owner supplied new(2).zip, SHA-256 9c4d1a0223549f501eca64e3cc35b01d9cb00cabee2710ee608504f5df5145f9. All 13 previously unresolved screenshot labels recovered from source, including dmx.out in USER reference library. Added [HISTORICAL_ARCHIVE_TRACE_v0.1.0.md](HISTORICAL_ARCHIVE_TRACE_v0.1.0.md) with source hashes, path-level evidence, syntax, effects, roots, candidate test references, additional variants and legacy conflicts. W00.02 ACCEPTED as evidence mapping (48/48); exact Git revision of archive and screenshot identity not independently established. W00.03/per-feature gates must inspect helpers and compare current authoritative contracts. Do not import archive or execute legacy code wholesale. No runtime edits or tests; 271/271 remains current. Changed paths: two trace documents, worklist, handover. W00.03 next.

### W00.03 preparation — owner primitive-first decision

Owner clarified that legacy code cannot generally be copied unchanged: all functionality is primitivized so nothing is implemented twice. Recorded D-016 in DECISIONS.md, added the primitive correspondence gate to W00.03 and every implementation increment, and updated handover. This supersedes any earlier suggestion of COPY as a migration strategy. Existing 1.9 primitives are preferred; extract missing shared logic from legacy evidence at the proper owner, preserve distinct semantics and authorized interfaces. No actual primitive inventory claimed yet. W00.03 remains OPEN and next. No runtime edits or tests; 271/271 remains current. Status counts unchanged.

### W00.03 – first primitive trace increment

Recovered the incomplete review and recorded [REQUIREMENT_PRIMITIVE_TRACE_v0.1.0.md](REQUIREMENT_PRIMITIVE_TRACE_v0.1.0.md). Verified actual Model 0.6.4 root and specification_ref, read selected foundation requirements, inspected current CS/STATE/Error/Logging/BOOT and other source declarations. Confirmed duplicate diagnostic copy and buffer trim helpers; also found a planning dependency to review (TER predicates independent of EXP under A19-010). No new runtime or dependency decisions; W00.03 IN_PROGRESS, remaining trace across View/Expose/USER/build, full source/test correspondence and reused pinned contracts. Last owner native 271/271 unchanged. Changed paths: primitive trace, worklist, handover. This is a partial evidence increment, not a completed primitive inventory.

### W00.03 – TER/EXP dependency correction

Owner clarified that TER does not need EXP for anything. Recorded D-017, removed W03.08 from W04.02 prerequisites and removed restricted CS/EXP wording. TER predicates are TER-owned; existing CS boundary remains. Add explicit EXP-absent selected-build acceptance to W04.02. This corrects the planning conflict identified in the first primitive trace, not a runtime change. W00.03 remains IN_PROGRESS; 271/271 latest native result unchanged. No Model/main changes or new tests.

### W00.03 – second primitive trace increment

Extended REQUIREMENT_PRIMITIVE_TRACE_v0.1.0.md with existing TER, adapter, security, View/Panel, Expose/REST, provisioning and build owner interfaces. Confirmed HC.TER header has only HC.CS and ERROR dependencies; retained D-017. Identified adapter validation/navigation as consolidation candidates requiring body comparison, and missing replace_tree in inspected guarded/DWH facades and FILE/PSQL adapters. W00.03 remains IN_PROGRESS: remaining shard/pinned contract/helper/test mapping incomplete (connector call budget reached). W00.04 has relevant first-pass evidence and is the next implementation candidate, with W00.03 trace continuing where needed. No runtime edits or tests; 271/271 remains current. Status counts unchanged.

### W00.04 — shared diagnostic primitives and protected BOOT configuration

Read LOG-01–06, ERROR-01–06, BOOT-01–04, current BOOT/CS/AC source and developer/contracts/AIGMos_1.9_CS_Logging_v0.1.0.json. Implement D-016 for the confirmed duplicate recursive diagnostic copy and newest-N retention helpers in system/lib/contracts/diagnostic_buffer.py; independent Error and Log Buffer instances, limits and semantics remain separate. Explicit DIAGNOSTIC_BUFFER System Lib dependency in ERROR/LOGGING/BOOT and local selected profile; MP-compatible, no external dependencies. BOOT applies protected root candidate errors.buffer and logging.mode/buffer, defaults 0/off/0 preserve current behavior. Reject invalid fields, bool/negative/noninteger limits and unavailable ac mode before storage opens. Keep early ErrorSystem instance; no fabricated CS trace. Volatile buffers remain current behavior; automatic FILE persistence not agreed. Trusted host logs() mirrors existing errors() snapshot access; no public CS diagnostic command or STATE projection added. Local launcher allows candidate root fields.

Four new cases: CS.diagnostic_buffers, BOOT.diagnostic_config, BOOT.diagnostic_rejection, BUILD.local_diagnostic_config. Expected 275, owner run pending. W00.04 remains IN_PROGRESS: AC actor attribution, safe authorized diagnostics surface and remaining redaction/nested trace correspondence require further implementation; no claim that mode ac captures actor yet. Candidate field names follow prior candidate source; capacities preserve old defaults, not locked schema. W00.03 partial trace remains open. No Model/main changes. Changed paths include shared primitive, Error/Logging, BOOT, local profile, launcher, CS/BOOT/BUILD tests, worklist and handover.

### Owner performance review — 275/275 and native catalog lazy loading

Owner reported TOTAL 275 | OK 275 | ERROR 0 | 4494.014 ms at requested runtime 75a41f837b8497297efa0779a57b45b18f3604e1 (local SHA not supplied). W00.04 protected settings/helper increment passed the suite; actor attribution and authorized diagnostics remain open. SLOWEST: BUILD.local_import_code 442.455 ms, BUILD.onboarding_provision 397.299 ms, BUILD.local_native_test_command 294.972 ms. Sum 1134.726 ms (25.25% of suite). These end-to-end cases include 3/2/2 fresh AIGMos.py subprocesses respectively, plus one pre-BOOT onboarding composition. Each child validates a fresh source snapshot, boots storage and previously imported all native fixtures even without a test command. Onboarding also registered the eager catalog. No phase timing measured.

Optimization: existing test command resolves group sources lazily; native_catalog provides explicit static per-group loaders. BOOT only binds metadata; valid group loads its own suite; alias loads parent and validates subset; all preserves sorted group order and excludes alias duplication. Unknown groups load no fixtures. Private alias binding now explicitly names parent. No source validation cache/bypass, subprocess/restart removal, durability relaxation, test pruning or new runtime engine. Source validation and boot/SQLite costs remain candidates for separate profiling. Added CS.native_lazy_groups. Expected 276; owner retest required. Loading occurs before run_tests case timer, as eager loading previously occurred before test command; no measured startup speedup claimed. W00.04 and W00.03 remain IN_PROGRESS.

### Panel binding ownership observation (owner 2026-12-05)

AIGMos.py onboard() imports MenuPanel and manually calls registry.register("menupanel", menu_factory(MenuPanel, execute)); ViewEngine.compose already resolves the template's panel through PanelRegistry.factory. The gap is selected provider binding responsibility in the launcher, not missing registry resolution. W05.02–03 and W08.02 must unify selected Panel registration for onboarding, console and other Views. No hardcoded per-View implementation imports in launcher; no unconditional optional panel imports in generic ViewEngine/PanelRegistry; trusted selected build declares and binds providers, template only references selected identities. Existing menu_factory in menu_host and console factory branches in cs_host must be traced before relocation, not simply hidden under another import. No new registry or discovery mechanism introduced in this increment. Panel runtime unchanged.

### Owner performance retest — 276/276

Owner reported TOTAL 276 | OK 276 | ERROR 0 | 3778.080 ms, associated with requested runtime 973709d23b4a9dfe2cdfa56ff31363a4ab70f8af (local SHA not supplied). SLOWEST: BUILD.onboarding_provision 289.275 ms; BUILD.local_import_code 282.087 ms; BUILD.local_runtime_fail_closed 265.626 ms. Compared with prior owner run 275/275 at 4494.014 ms: suite wall-clock time decreased 715.934 ms (15.93%), local_import_code 160.368 ms (36.25%), onboarding_provision 108.024 ms (27.19%). local_native_test_command is no longer in the top three; exact new timing not supplied. These are single-run end-to-end comparisons; no repeated benchmark or independent phase timing, and deferred group loading remains outside the inner case timer. No claim that all improvement is attributable exclusively to one change. Lazy fixture regression and full native suite passed; no runtime edits in this evidence increment. W00.03/04 remain IN_PROGRESS, W00.00 interactive acceptance pending. Panel binding correction remains W05.02–03/W08.02. Continue W00.04 remaining actor/authorized diagnostic work with relevant contract evidence.

### W00.04 — scoped error context and selected AC attribution

Read ERROR-04/05, A19-012/072, unified Error Record CSo Context v0.1.2, actual Dispatcher/ErrorSystem/AccessBoundary and native fixtures. Existing lower-layer errors could lose real CS context; AC did not supply actor to either buffer. Extend the existing shared ErrorSystem with synchronous invocation scope and optional trusted diagnostic identity source, not a separate dispatcher or permission hook. Dispatcher enters/restores scope in finally, passes the scoped actor to existing Logging calls. Lower-layer failures inherit actual safe CS context, forwarded nested failures preserve one original Error and distinct invocation traces. AC composition binds verified local principal only via existing live identity resolver; no raw credential, group list, or authorization grant in diagnostic metadata. Actor snapshot at invocation entry is a diagnostic attribution choice (not live permission caching); mode off/cs Error still carries actor, mode ac also logs it. Non-AC build has no AC import/authorization hook introduced; generic diagnostic scope is shared. No actor is manufactured for disabled AC, failed authentication or outside invocation. Existing redactor/default masking retained.

Added CS.scoped_error_context and AC.diagnostic_actor_modes; expected 278, owner run pending. Scope is synchronous only. Background/deferred non-CS attribution, complete parameter-classification policy, authorized public diagnostic read/export surface and durable storage decision remain open; do not invent commands or grants for them. W00.04 stays IN_PROGRESS; W00.03 trace open. No Model/main changes or external dependencies. Changed paths: ErrorSystem, HC.CS dispatcher, AC boundary, CS/AC tests, worklist and handover.

### W01.01 — shared symbol structure, first increment

Owner directed continuation without supplying the 278-case result; no pass inferred. W00.04 public inspection/clear/export, full parameter classification and durability are expressly open in CS Logging v0.1.0 and unified Error Record v0.1.2; retain trusted host snapshots and current volatile/masked defaults, do not invent public grants or policy. Proceed with independent W01.01 (W00.02 accepted). Read pinned legacy symbols.py, help and actual current contracts/source/tests. New MP SYMBOL_SYNTAX System Lib centralizes lexical root and colon segmentation; CS parser reexports the same strict reference function, STATE and EXP reuse structure without narrowing their existing owner policies. MountRegistry intentionally preserves opaque adapter suffixes (existing MOUNT.address_preservation includes Unicode, double colon and trailing colon); no strict regex imposed on physical keys. Explicit local-profile dependencies HC.CS/HC.STATE, optional EXP declares dependency, no EXP dependency for TER. Nine roots recognized structurally, no new implicit ?/> expansion or execution authority. No Model/main changes. New CS.symbol_structure and HC.STATE.symbol_structure, expected 280. Owner suite pending; W01.01 IN_PROGRESS (View/Expose/TER and & owner grammar remain); W00.03/04 IN_PROGRESS. No new public diagnostic commands. Changed paths include shared symbol helper, parser/STATE/EXP, local profile, tests, primitive trace, worklist and handover.

### W00.04 — project conversation decision recovery (2026-12-06)

Owner clarified prior project discussions are a requirement source. Searched relevant prior conversations and recorded retrieved owner decisions and remaining retrieval gaps in [PROJECT_CONVERSATION_DECISION_RECOVERY_v0.1.0.md](PROJECT_CONVERSATION_DECISION_RECOVERY_v0.1.0.md). Existing Error/Logging modes, capacity, ownership, active AC identity and hard-fail semantics reconfirmed; do not reopen as new questions. Exact diagnostic inspection/export/clear, redaction and deferred attribution details were not returned by the searches; absence in retrieved excerpts is not proof of an undecided policy. Search relevant prior decisions alongside pinned sources before implementation. No runtime edits or tests; 280 expected, 276 owner-confirmed; task counts unchanged.

### D-018 — owner correction to Expose identity (2026-12-06)

Port belongs to identity, and may be USB. The previous protocol:name-only rule was taken from the actual locked Port Editor v0.2.0 source; the owner now explicitly corrects it for 1.9. Updated DECISIONS, REUSED_SPECS, primitive trace, W06.01/02/06 and handover; W01.01 and W06.09 must use the same identity semantics. Exact serialized address, USB port identification and port-change lifecycle not invented. No Model/main/runtime edits, no test execution; expected 280, last confirmed 276. Counts unchanged.

### D-019 — Expose inventory presentation (2026-12-06)

Owner requires IP/port, service name, startup timestamp and status. Current HC.EXPOSE.inventory returns (name, active, endpoint) without startup timestamps. Current CP expose_ports.port_lines reads /proc/net socket tables and conventional service labels only, not verified process identity or start time. setup/expose/ports.py projects those lines through the existing CS/dialog path. W06.02 must provide real lifecycle metadata; W06.09 renders it without a second lifecycle store in the UI. D-018 non-network ports remain supported. Do not equate observed socket or conventional label with an identified running AIGMos service. Unknown metadata stays unknown. Exact formatting/retention and OS-process enumeration scope remain unconfirmed. Recorded requirement only; no runtime or Model changes. Expected suite 280, last owner-confirmed 276. Counts unchanged.

### W01.01 — TER and View owner syntax

Reused existing SYMBOL_SYNTAX in TER reload and ViewSession registration, preserving unprefixed TER keys and existing one-segment View ID grammar. Legacy trigger/event naming rules verified from pinned names.py/types.py; reject malformed names and reserved trigger fields before publishing definitions. Runner uses shared lexical alphabet (candidate rule, not new locked schema). No changes to TER execution, event/runner queues or EXP selection. New HC.TER.symbol_names verifies valid hierarchical/dotted names, atomic rejection and prior routine execution; existing VIEW.session expanded with malformed handle checks. D-018/019 recorded earlier; do not constrain USB/IPv6 endpoint representation to unverified colon syntax. & owner storage and full symbol routing remain pending. Expected 281; last confirmed 276. No native run here. Worklist counts unchanged. No Model/main changes.

### W02.01 — ordered & list storage and routine snapshot

Recovered owner decisions from prior project conversations; & is an essential Core ordered array, not a separate module. Read A19-008/044, pinned legacy run/add/mk/set bodies, current State, MEM/FILE, basic CS binding, guarded STATE and TER. Reuse existing STATE storage route and CS get/set/delete; whole & arrays via selected basic or explicit mount; reject non-array values without mutation; MEM volatile and explicitly selected FILE persists. No automatic mirror, no new store. Single TER _snapshot_routine validates and freezes reload/direct admission; numeric-key legacy object sorts numerically, rejects ambiguous duplicate numeric indexes and invalid CS steps. Preserve already admitted event snapshot. No new dependency. W02.01 started based on per-feature symbol evidence while W01.01 still IN_PROGRESS (no scheduling graph change). New HC.TER.routine_snapshot, BOOT.ordered_list_storage, AC.ordered_list_authorization; existing malformed-address case updated for supported &. Expected 284, no owner test supplied after 276. Remaining: append, index CRUD, numeric-child import, actual run &source binding and full owner acceptance. Candidate choices: whole-list canonical array storage, nonnegative decimal numeric keys at legacy routine boundary, no implicit index interpretation of colon segments yet; AC active delete remains fail closed. No Model/main changes.

## Definition of release readiness

All applicable tasks accepted or explicitly owner-approved replacement/defer with target and scope. No unresolved P0 defect. Actual local and selected artifacts boot; real CS, persistence/recovery, View and Expose integration pass; selected secured CP and actual MP hardware gates recorded. Every legacy command/family and contract requirement maps to source and test evidence. Pinned official CW validation and owner acceptance precede any LOCKED declaration. No completion claim based solely on a native test count.
