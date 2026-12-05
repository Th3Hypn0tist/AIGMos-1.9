# Foundation feature inventory — initial pinned comparison

UNLOCKED; F02 IN_PROGRESS. Current runtime baseline
0d7c40719af5cc83b469305eb40645ee921e0e18; legacy
Th3Hypn0tist/AIGMos@20383e681dd49f3be33070dba41bbcdc4034ef63.
Actual recursive source trees inspected. Presence is not parity.
Model/CTRCT/MODULES/ONE_EIGHT_PARITY.cw CLEAN-001 requires union of
valid builds to preserve demonstrated 1.8 functionality.
A19-022/023: command/input/output/adapter/panel, View is composition.

| Area | Historical source / feature | Current finding | Follow-up |
|---|---|---|---|
| CS grammar | system/cs/parser.py, symbol_handler.py, symbol_rules.py, command_args.py, resolver.py, symbols/assign.py | HC parser split head/raw only | F03 latest grammar |
| State symbols | $ # & ! @ % \|, colon paths, dot allowed inside names; direct assignment, view-local references | structured and KV access subset | F03/F04 |
| Registry | legacy register(), help_short/help_full, extension loading | sealed explicit handler map, no per-command discovery | F04 exact path + selected composition |
| State commands | mk,set,get,ls,cat,rm,cp,mv,add | get,set,delete,ls,state.eq exist, parity not shown | F04 |
| Import/export/map | import.file/json/code/list, export.file/json/code, map.files/structure | absent in current basic surface | F04; import code JSON mapping |
| Other commands | echo,hget,hpost,reload,slash | absent from basic surface | F04/F05 |
| TER | run,loop,cycle,emit,trig,on; cron, onchange, pulse, runner_store | run.start/stop/flush,event.emit; once only | F04/F06; A19-067 |
| Bind/view | new,bind,binds,unbind; system/layout/ | no full View engine | F09 |
| Help | /help, /reload, help library, help.role, help.system, help.tmpl | no restored generic help tree | F05; preserve Q interfaces |
| REST | HTTP transport and REST contracts | system/library/expose/rest.py, rest_http_cp.py exist | F07 verify modes |
| OSC | system/adapters/osc.py, inputs/osc.py, runtime/osc.py | no current OSC code | F07; owner direction rules |
| Static webserver | owner requirement | no current implementation | F07 source contract retrieval |
| Panels | legacy layout modules cs,label,list,monitor,q,qcue,qmon | no View/Panel package | F08/F09 non-Q parity |
| Templates | cs,help,q,qcs,qcue,qmon,xx .tmpl | no .tmpl tree | F09 preserve Q fixtures, defer enhancements |
| Persistence | legacy layout persistence/state/store, runner_store, trigger/store | SQLite and CP FILE, MEM volatile; TER restore callback; no execution journal | F06/F13 |
| Build | source header / CodeMarkup contracts | bounded ordinary-source selected closure; 214/214 native owner tests passed | F11/F12 |
| Q/QC/QT | legacy Q/QC, newer Q stack | existing current mechanisms | deferred enhancement |
| IAM/AC/DWH | current platform scope | existing foundation code, live tests pending | F13/F14 |

Legacy command list confirmed from system/library/help/command_surface.md:
slash (/), add, bind, binds, cat, cp, cycle, echo, emit, export.code,
export.file, export.json, get, hget, hpost, import.code, import.file,
import.json, import.list, loop, ls, map.files, map.structure, mk, mv,
new, on, q, qc, reload, rm, run, set, trig, unbind.
Legacy slash examples /help, /help ls, /reload all, /clear, /time.
Current basic registry names: get,set,delete,ls,state.eq,run.start,
run.stop,run.flush,event.emit. Other selected registries include CW
cw.revision/entity/property/list/apply, AC grant/revoke, IAM memberships,
test and Q-owned commands. Do not rename or remove current capabilities
without compatibility and contract review.

Confirmed mismatch: legacy registry fallback to base command is forbidden
in new exact command model. Legacy import.code preserves full filenames
as now confirmed by the owner; raw text and destructive destination clearing
are historical implementation evidence. See MENUPANEL.md for open import details. A19-044 restore definitions before triggers
without accidental firing; A19-067 MP once, CP once/cycle/loop. Current
BOOT validates once only. No test execution in this inventory pass.

Remaining F02: latest project conversation/contracts retrieval, detailed
per-command grammar/effect/permission/resource/target mapping, exact
current registrations outside basic, full legacy feature evidence and
test mapping, adapter/input/output/platform and build closure inventory.
No full parity or implementation completeness claim.

## F02 continuation — CS parser evidence (2026-12-05)

Owner gate: TOTAL 214 | OK 214 | ERROR 0 | 896.743 ms, associated with
runtime baseline 0d7c407. No assistant-side test execution.

Read exact legacy source at 20383e681dd49f3be33070dba41bbcdc4034ef63:

| Source | Demonstrated behavior | Restoration boundary |
|---|---|---|
| system/cs/parser.py | Distinct slash, direct executable symbol expansion, standalone view switch, symbol line, command dispatch; result output target is token 1 for result-producing handlers | Preserve applicable features through protected CS; no recursive execution bypass or unrestricted dynamic loading |
| system/cs/command_args.py | Quoted argv with exact/min/max argument counts, raw command tail, output-symbol plus raw tail | Preserve distinction between tokenized and raw payload; legacy shlex is CP implementation evidence, not an HC dependency requirement |
| system/cs/symbol_rules.py | Roots $ # & % ! @ and pipe, explicit allowed-root checks, optional bare roots, slash routes and view handles | Per-command role and root constraints, not universal write permission |
| system/cs/symbols/assign.py | Split assignment at first equals; preserve subsequent equals in value; target/root/value/raw fields | Direct assignment is a protected CS operation; exact typed value semantics still to inventory |

Read exact current source at aafa066a (runtime unchanged from 0d7c407):
- system/hc/cs/parser.py: MP, no deps/libs; rejects non-string, CR/LF/NUL,
  empty input; splits head and raw tail only.
- system/hc/cs/command_registry.py: MP, no deps/libs; trusted registration,
  seal before resolution, exact names, duplicate rejection, explicit effects
  (unclassified/read/compute/result/write/control) and redaction hook.
- Model/CTRCT/HARDCORE/CS_EXECUTION.cw A19-011: initial surface limited to
  runtime/TER/module needs; do not restore legacy commands merely for compatibility.
  Reconcile initial scope with CLEAN-001 release parity and the owner-confirmed
  foundation restoration direction; no Model mutation or implicit override.
- Model/CTRCT/CS/CS_HARD_FAIL.cw CSO-04/05: ERROR hard-fails CS, shared Error
  System Lib; failure recorded in Error Buffer and one invocation trace in Log Buffer.
- Model/CTRCT/STATE/KV_SYMBOL_ROOT.cw CLEAN-003: dots separate name
  components of named KV lists, while colon separates the list name from
  its key. Owner example: `$system:boot = value`. No conflict identified
  on this point; see owner clarification below.

Open: symbol handler/resolver/value grammar, current dispatch and permission
paths, exact latest per-command input/output conventions, Model pin verification,
and complete feature/test matrix. These findings are development evidence,
not a canonical contract or authorization to change the Model.

## Owner clarification — $ symbol grammar

Owner clarification 2026-12-05: `$` denotes a named KV list. List names
use dot-separated name components; `:` separates the list name from its
key. Owner example: `$system:boot = value` (list `system`, key `boot`,
value `value`). `$system.boot` is a different list name, not a key access.
This is consistent with CLEAN-003's name/key distinction. The previous
blanket prohibition of colon was a misinterpretation and is superseded.
Nested keys, value coercion and other grammar are not decided here.

## Owner clarification — import.code (2026-12-05)

Preserve complete filenames, including extensions, when importing a
file tree through import.code. A STATE reference may end in .json, e.g.
#SETUPS:menupanel:onboarding:dialog:modules.json. Dots in the filename
are not separate structured-address segments. Do not strip extensions or
require a special setup import mode. The former extensionless requirement
was a misinterpretation and is superseded. Historical file-text storage is
source evidence; this clarification does not decide JSON decoding/storage
semantics. The general import.code path remains the only setup importer.
Atomicity and replacement safety remain open implementation requirements.

## F02 source continuation — current CS binding and Model evidence

Read current Model/model.cw: identity version 0.6.4, UNLOCKED,
specification_ref git-blob:Th3Hypn0tist/CW/spec_sets/CW_CORE_v1.6.0.json@3b712798e8a21a15c4981119188f340a335334b7.
Model/README.md lists CCF 2.6.0, NodeTypes 1.19.0, Rules 4.4.0.
Root pin checked, actual CW specification blob and validator not run.
A19-002 preserves applicable existing semantics; CLEAN-001 requires union
of valid selected builds, not every feature in MP. A19-011 initial scope
is not the complete release parity requirement.

Current exact bindings inspected before F03.1:

| Owner/source | Current command surface | Arguments / effect boundary |
|---|---|---|
| basic.py | get, delete, ls, set, state.eq | get/delete/ls one address; ls also >; set/state.eq address + raw JSON; effects read/write/unclassified/write/compute |
| basic.py with TER | run.start, run.stop, run.flush, event.emit | one name, control effect; selected TER only |
| cw.py | cw.revision, cw.entity, cw.property, cw.list, cw.apply | exact bound mount then JSON object, strict required/optional fields; first four read, apply write |
| security.py | ac.grant, ac.revoke, iam.memberships.set | explicit management setup; control effects |
| accesscore/boundary.py | ac.activate | trusted activation setup, control effect |
| test.py | test | exact group or all, CP developer composition |

BOOT supplies guarded state when AC is selected, registers through trusted
composition and seals the registry; TER validates exact names and a
selected predicate allowlist. No source path grants authority. Existing
STATE accepts multiple colon segments in some dollar addresses (e.g.
$ I input tests written as $I:sensor:data); do not rewrite these silently
or infer new nested-key semantics from the KV list clarification. Current
STATE tests also establish dot-named lists and colon keys. Q registrations
remain to inventory without editing Q. F02 overall not complete.

F03.1 restores legacy quote and count behavior for opt-in single-argument
handlers; see FOUNDATION_19.md. No assertion of full parity.

## F02/F03.2 legacy assignment source evidence

Read legacy system/lib/symbols.py, system/state/api.py, engine.py and
request.py at 20383e681dd49f3be33070dba41bbcdc4034ef63. Legacy symbol
spelling uses ASCII [A-Za-z0-9._]+ colon-separated segments; assignment
resolver strips paired outer quotes, resolves a complete bare symbol
and rejects null, otherwise returns literal text. Legacy STATE passes
value to the selected adapter. Restore a bounded exact-entry $/# copy,
not the legacy implicit branch reconstruction or direct recursive
execution. See FOUNDATION_19.md for explicit development decisions.
F02 remains IN_PROGRESS; other roots/handlers and legacy branch semantics
still require evidence and reconciliation.

## F04.1 correspondence increment

The legacy command directory at 20383e681 contains flat get.py, set.py,
import_code.py, export_code.py and other concrete command files. Latest
owner path rule supersedes flat underscore family names. Current BASIC
commands are now bound from concrete paths via register_source; nine
handlers moved, no new command semantics. See FOUNDATION_19.md for
exact migration boundaries. F02 remains incomplete.

## F04.2 correspondence increment

Five selected CW and three management commands now have concrete recursive
paths; test.py uses source binding as well. CW and management shared
helpers preserve existing contracts and are non-executable composition.
Special ac.activate and Q paths not migrated. See FOUNDATION_19.md.
F02 remains incomplete.

## Local entrypoint correspondence

Legacy AIGMos.py at 20383e681 calls bootstrap.build_ctx then core.run.
The 1.9 checkout now has its own real AIGMos.py selecting existing BOOT,
CS, STATE, INPUT, TER and EXPOSE rather than duplicating the legacy core
or depending on development_host. Initial local CP scope only. See
LOCAL_RUNTIME.md and FOUNDATION_19.md; full inventory remains open.

## F02 — Basic capability audit v0.1.0 (2026-12-05)

See [BASIC_CAPABILITY_AUDIT_v0.1.0.md](BASIC_CAPABILITY_AUDIT_v0.1.0.md), pinned to b1cc617. 58 capability rows and 35 legacy command entries compared, nine concrete findings. 4 PRESENT (source evidence only), 29 PARTIAL, 21 MISSING, 3 NOT_SELECTED, 1 UNVERIFIED. Existing 1.8 implementation is migration input, not a reason to invent replacements. P0 includes protected import gap, & and runtime symbol ownership, real TER definition/admission, generic View session, actual Expose providers and full selected artifact closure. Audit-only commit; no code or Model edits. Current expected 267 native tests remain unverified; last owner-confirmed 258. F02 remains IN_PROGRESS pending full command/contract/test correspondence. Proposed sequence in audit, not a new locked contract.

Owner /help screenshot supplement recorded in BASIC_CAPABILITY_AUDIT_v0.1.0.md. Combined evidence 48 distinct command/family labels; exact screenshot revision and full subcommand inventory still open. Includes eval/math/import.table/trig.reset/DMX/OSC/USER/package/web and explicit get output target. Audit only.
