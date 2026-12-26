## Owner regression report — 2026-12-26

- METAMODULE.views: restored the missing System Library view mirrors for Studio bindings and the three new editor components and included them in the explicit provision selection. Fixture installs all nine components and uses the selected collection item REST addresses, not obsolete singleton endpoints.
- METAMODULE.chat_composition: the former fixture expected enqueue-time model binding for an unstarted request, contradicting the agreed start-time snapshot. The test now observes first provider invocation, queues a second turn before changing the model, then verifies that the first retains its active binding and the waiting turn uses the new one. The native Q execution path is unchanged. The reported generic Q_EXECUTION was consistent with the outdated mock assertion; exact failing line was not supplied.
- Owner rerun pending; no runtime tests executed by assistant.

---

## Follow-up — shared editor collections and Style

Studio authoring now selects named definitions via the existing shared definition editor, not hardcoded example documents: routines (native & and #R, admitted/system rows read-only), prompts (#P), tools (#T, selected command inventory and inactive schema draft), MCP (#MCP and item-specific discovery), symbolic memory (selected $studio:memory scope only), role/chat collections and alias installed-model selection. Exact owner CS reads/writes/deletes; routine validation and inventory shared with the existing SITE editor. Alias Editor chooses an installed model pin through the Q-selected provider inventory, not external provider configuration. Studio adds a bindings.tmpl view while preserving existing view snapshots; component migration remains explicit/additive.

Style: shared semantic tokens drive compact default, authoring layout no private hardcoded palette, removed arbitrary three-cell collapse; default workspace controls and navigation styled via shared classes. Selected site package CSS remains bounded/isolated to that SITE; composed authoring pages optionally accept selected package style/tokens.json (allowlisted color/size token values only, wrapper-scoped, no arbitrary CSS or client-selected paths). Legacy role spelling is normalized to singular extensionless #ROLE for new published chat definitions, existing role source remains read-only. No locked contract/model change.

Remaining verification: runtime/manual native test and full GUI behavior, formal canonical correspondence, and explicit AC-enabled host runtime composition (existing AC static Q unchanged; ordinary local launcher intentionally rejects active AC). Project-level symbolic memory remains unavailable without its existing selected mount/grants. Do not equate source integration with tested implementation. No autonomous runtime tests run.

---

## Follow-up — install-time chat admission

The Q host now reads chat.json only for an explicitly selected package install or a previous installed legacy migration; new Q-selected builds no longer seed uninstalled chat packages at BOOT. The existing installer invokes a narrow host prepare/apply callback after plan validation. Creation within #CHAT initializes missing symbols only, records migration, preserves existing edited definitions/history, and returns ordinary-error rollback to the installer. Q-free installs of chat packages reject rather than creating unusable definitions. Old unmounted legacy installations remain compatible; #CHAT/role roots are provisioned once, then runtime creation/installation does not require BOOT. This closes the previously recorded install-time admission item. Source syntax parsed; runtime tests not executed.

---

## OneShot source increment — 2026-12-26

Implemented source changes in the first integrated pass (not runtime-tested):
- Q selected by owner config independently of interactive Expose. Existing alias queue carries stable chat identity and exact literal input; runtime declaration/profile/role acquired before first provider yield, local job-scoped read/write capability, fixed local backend group, stale alias rejection. Existing AC-enabled static Q paths retained, not converted to dynamic admission.
- Optional #CHAT SQLite mount and #ROLE LIB roots use existing adapters. Existing .role system files remain read-only via selected LIB suffix (no duplicate system files); user roles are JSON, legacy role spelling normalizes to one identity. Setup provisions roots once, existing histories retained; legacy migration seeds only into missing records and marks migration. New runtime definitions via owner-routed set #CHAT:<id>, no restart after provisioning.
- Runtime Q alias model overlay uses existing STATE and selected installed model pin. Chat scope/model/prompt rebinding deferred; ordered QC retains enqueue-time profile snapshot. Q literal entry q.send avoids shared scratch, queue capacity unchanged.
- Jeeves SITE polls selected admitted instance list and SymbolViewer, no pending send/edit blocker for runtime selection, stable selected routes, local/LAN boundary; current context from provider counters. Existing static compatibility retained.
- Studio independent Role, Chat and Alias authoring via shared definition editor, explicit install studio composition migration (additive, existing snapshots unchanged); existing six components retained. Bounded installed SITE style asset selection (site only, no untrusted CSS authoring). ls help includes >.
- Added native runtime chat admission scenario for owner execution (two identities, shared queue/history, role rebinding, multiline and literal symbol text). Python source syntax parsed only; no project code imported or executed, no tests/app/provider/linter run.

Owner local acceptance (after pulling): provision optional mounts once with existing --setup-chat flow when absent, restart once, install role_editor, chat_editor and alias_editor, then install studio composition for existing Studio or install studio for fresh. Set a new #CHAT:jeeves2 row with alias default, root $Q:jeeves2, input $jeeves2:input, role #ROLE:system:jeeves and explicit history $Q:jeeves_chat:ch for shared view; omit history for independent. Send while prior job runs; verify live list and history. Run existing native tests manually. Do not claim runtime validation before results.

Remaining: Full protected AC-enabled runtime instance admission (existing protected static paths preserved), selected install-time chat declaration admission independent of Expose seed migration, complete generic routine/tool/prompt/memory editor collection migration, rich Alias Editor installed-model selection widget, composed component-style isolation, full browser/UI verification and canonical correspondence remain open. No source model or locked contract changes. Do not claim entire OneShot complete. Source-only increment, owner acceptance pending.

---

# OneShot implementation — 2026-12-26

This is an implementation increment, not a passed acceptance gate.

## Test ownership and verified drift

- Test-only commit 15499b915baf917b01a81217579c12508cdf18c5 moved mixed
  chat assertions out of the Expose test identity into METAMODULE.chat_composition.
  EXPOSE.local_expose tests the real generic WebEngine lifecycle and port ownership.
  Existing build group remains the storage/selection group; owner subset aliases
  are available as test local_expose, test metamodule, test site and test editors.
  test all runs each case once. Browser fixture now resolves declared routes,
  not incidental panel order, and reports original failure before RPC call count.
- ShareSession attempt ceiling captures the issued password once before testing
  exhaustion. The original validation assertion remains.
- EXPOSE_CONTROL manifest points expose.start to its actual bind factory,
  not bind_action used by stop. Actual optional mode/result documented; provenance
  validator unchanged.
- SITE authoring bridge, install, layout and other runtime case labels now identify
  the owner rather than BUILD or a branded fixture. This is not yet a complete
  assertion-level trace audit of every suite. The mixed MetaModule integration
  deliberately retains all original cross-owner boundary coverage.

## CS reference inspection

Attached new(3).zip SHA-256
9c4d1a0223549f501eca64e3cc35b01d9cb00cabee2710ee608504f5df5145f9.
Its README describes **2.0 QA/release-candidate**, so do not claim a pinned 1.8
comparison from this archive alone.

The legacy rm is not a synonym for delete: it removes a STATE subtree or
delegates !/@ to trigger/event, % to runner and | to layout. Nested runtime
fields are separate. Current delete dispatches only through STATE and deletes
an exact key. Do not alias rm to delete until the required subtree/owner cleanup
operations are specified and tested. Legacy emit delegates @ to the event
runtime and ! to the trigger bus; current event.emit delegates both to TER,
which queues events, so literal spelling restoration is not necessary.
Existing run, cp, event.emit retained; no redundant command module added.

Legacy inventory by responsibility:
- STATE CRUD/navigation: add, cat, cp, get, ls, mk, mv, rm, set. Current
  add/get/ls/set/cp exact and delete are present; cat/mk/mv/rm subtree semantics
  and structured conversion require operation-by-resource reconciliation.
- TER: cycle, loop, on, emit, run, trig, trig_reset. Current run, run.start,
  run.stop, run.flush, run.validate and event.emit cover selected lifecycle and
  one-shot; runtime definition creation/deletion and cycle/trigger semantics
  need contract reconciliation.
- Definition I/O: import_code/file/json/list/table, export/code/file/json,
  map_files, map_structure, package. Current selected import.code/install
  are narrower; do not invent file/transport ownership.
- UI/host: bind, binds, unbind, new, slash, web, reload, echo, test.
  Current View/Expose/help/test support a subset; no generic hotkey/instance
  creation recovered in this increment.
- Inference: q, qc, bot, shopping. Current q role ingress and structured QC
  selected binding differ; current QC still expects selected TEXT/DEFINITION.
- Expressions and transports: eval, math, hget, hpost, osc, um. Reconcile
  with selected expression and transport modules, not a second parser.
- Legacy run accepts numeric dictionary rows and child rows; current & is
  typed list with nested symbolic run and hard failures, not silently coerced.

## WebEngine and editors

- Fix legacy workspace grid missing its rail child, constrain flex widths and
  overflow, add generic side-pane collapse and narrow stacking. Existing SITE
  breadcrumb/child navigation retained. .tmpl owns 18/60/22 composition.
- Jeeves SITE now owns independently routed Routine/Prompt/Tool/MCP/provider
  editor pages; chat settings no longer owns those edit actions. Existing
  explicit provider endpoint editor stays owner-offline.
- Context Meter separate from history and CS. SymbolViewer uses safe text-only
  Markdown subset and copyable code. It never interprets raw HTML/SVG or executes.
- Routine Editor lists #R user/system definitions and basic-store & lists,
  displays entire ordered command list and validates through run.validate.
  Creates native &name lists, edits non-admitted mutable lists. Installed
  runner source snapshots are read-only pending explicit runner migration.
- Sampling fields temperature/top_p/presence_penalty use existing chat model
  selection; actual Ollama chat defaults presence penalty to zero. Native
  eval_duration in ns yields token/s only when supplied; no extra inference.
- Chat navigation shows the actual selected chat, not a fabricated project or
  multi-chat registry. Role editor, general #CHAT/#project ownership, KV model
  aliases, provider-qualified QC, ordered stateless QC prompt arguments,
  Unsloth adapter selection and complete Studio composition remain open.
  Existing six-component Studio authoring stays functional by design.
  Do not equate provider endpoint alias UI with requested model alias editor.
- Public share cannot invoke independent authoring/CS capability; no AC
  bypass or added dependency. Local/LAN selected operator boundary remains.

## Local update

With AIGMos stopped, update checkout and ensure the updated package files are
present under the instance's library/metamodules/jeeves_chat. For an older
instance missing tool/MCP mounts, run python3 AIGMos.py --setup-editors and
restart. Existing installations must explicitly stop the Expose, then run:

    install jeeves_chat site
    expose.start >jeeves_chat

The optional site migration updates only old pristine published templates
and adds newly selected pages. Refuses local edits and unrelated changed
install definitions. No config, history or role migration occurs. New
installation uses ordinary install jeeves_chat. If there are local SITE edits,
merge them explicitly rather than deleting the installed record.

Owner: run test all; targeted test local_expose, test metamodule, test site,
test editors. Check actual browser layout, editor routes and model controls,
including denied public operations. Assistant checked Python/JS source syntax
only; no runtime/fixture execution.


## Owner test feedback — native routine save

Owner reported a single failure: METAMODULE.chat_composition / Native routine
save. Static trace: routine_save first calls _routine_inventory, which uses
restricted CS ls; BASIC registered ls as unclassified, rejected by HC.CS
with CS_EFFECT before the first write. The same drift affects prompt/tool/MCP
inventory. Both existing ls branches only read through selected STATE or
Expose (including their guarded facades when AC is selected). Corrected the
runtime effect and both manifest declarations to read. No changes to the CS
effect ceiling, authorization or editor execution paths. Existing BOOT BASIC
case now checks restricted navigation for both owners, and proves restricted
writes still fail. HTTP test now reports status/error payload at the actual
failed operation; no assertion removed. Owner rerun pending.
