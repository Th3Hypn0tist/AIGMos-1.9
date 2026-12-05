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
| Build | source header / CodeMarkup contracts | bounded ordinary-source selected closure; tests pending | F11/F12 |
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
in new exact command model. Legacy import.code uses filename incl suffix
and raw text and clears destination first. See MENUPANEL.md for conflict
with new setup requirement. A19-044 restore definitions before triggers
without accidental firing; A19-067 MP once, CP once/cycle/loop. Current
BOOT validates once only. No test execution in this inventory pass.

Remaining F02: latest project conversation/contracts retrieval, detailed
per-command grammar/effect/permission/resource/target mapping, exact
current registrations outside basic, full legacy feature evidence and
test mapping, adapter/input/output/platform and build closure inventory.
No full parity or implementation completeness claim.
