# Historical command trace v0.1.0

2026-12-05 | UNLOCKED development evidence | W00.02

Pinned source: Th3Hypn0tist/AIGMos@20383e681dd49f3be33070dba41bbcdc4034ef63. Recursive tree not truncated. Read all 35 concrete registered-command files' handler excerpts and help_short, plus command_surface.md, symbols.md, HELP_AUDIT_v40.md, command_registry.py, parser.py and targeted argument/symbol/test inventory. This is a migration index, not full helper-body validation or new normative grammar. Source path below is relative to system/cs/commands/ of that exact commit. Legacy targets are CP source evidence; no MP certification or current selected implementation implied. Effect descriptions describe observed legacy behavior, not new 1.9 effect declarations. Test references are inspected historical test function names or existing 1.9 test identifiers, not newly executed tests; dash means no mapped test in this pass.

## 35 source-confirmed command labels

| Label | File | Historical syntax | Effect/root evidence | Worklist | Test reference |
| --- | --- | --- | --- | --- | --- |
| / | slash.py | /help, /time, /exit, /greeting, /clear, /monitor[.suffix], /q[.suffix], /health q[.alias] | View selection/control or informational result; /cs trace needs further verification | W01.07/W05.02 | phase24/25 View smoke (partial) |
| add | add.py | add <target> <source> | $ # numeric-key dictionary append; & list append; no .val/.line evidenced | W02.03 | — |
| bind | bind.py | bind alt-1..alt-9/alt-0 <command...> | Persist raw CS key binding; force render | W05.07 | phase24 bind_alt_slot |
| binds | binds.py | binds | Inspect stored key bindings | W05.07 | — |
| cat | cat.py | cat <target> | Read exact state, trigger/event or View projection; reject bare runtime roots | W02.02/W05.01 | — |
| cp | cp.py | cp <src> <dst> | State-only copy, same-root subtree and #/$ conversion, cross-root scalar | W02.04 | phase24 cp_hash_and_dollar |
| cycle | cycle.py | cycle <source> | & $ # source snapshot; persist cycle Runner, legacy worker | W04.07 | — |
| echo | echo.py | echo <message> | Display raw tail; no state mutation | W02.07 | — |
| emit | emit.py | emit @event / emit !trigger | Event admission or trigger bus; control | W04.04 | — |
| export.code | export_code.py | export.code <src> <dst> | Delegate tree/file export to file_export.export_code | W03.05 | — |
| export.file | export_file.py | export.file <src> <dst> | Delegate text export to file_export.export_text | W03.05 | — |
| export.json | export_json.py | export.json <src> <dst> | Exact symbol read; JSON text to symbol or file; no raw protected configuration in 1.9 | W03.05 | — |
| get | get.py | get <output> <symbol> | Handler result; legacy parser writes second token output; null skipped historically | W01.05/W02.02 | — |
| hget | hget.py | hget <output> <url or symbol> | Resolve URL, HTTP GET, parser result write | W06.08 | — |
| hpost | hpost.py | hpost <output> <url or symbol> <raw-body...> | HTTP POST; lone symbol body resolves, otherwise raw tail; parser result write | W06.08 | — |
| import.code | import_code.py | import.code <src> <dst> | Literal/symbol path; UTF-8 tree to #; preserve full filename; legacy destructive clear replaced in 1.9 | W03.02 | 1.9 BUILD.local_import_code / protected_config |
| import.file | import_file.py | import.file <src> <target> | File UTF-8 to $ # &; legacy clears target before write | W03.02 | — |
| import.json | import_json.py | import.json <input> <output> | $ # & direct string leaf to # recursively; list index; legacy clears output before writing | W03.03 | — |
| import.list | import_list.py | import.list <source> <target> | Semicolon CSV to & ordered list; row mapping helper needs exact verification | W03.03 | — |
| loop | loop.py | loop &name | Snapshot & and persist loop Runner; legacy worker | W04.07 | — |
| ls | ls.py | ls [target or prefix*] | No arg lists primitive roots; !/@ inventories; View children; wildcard prefix or ordinary navigation | W02.02/W05.01 | phase24 startup_cs_template_and_ls |
| map.files | map_files.py | map.files #input [$output] | build_file_rows; newline text to display or $ | W03.06 | — |
| map.structure | map_structure.py | map.structure #input [$output] | build_directory_rows; newline text to display or $ | W03.06 | — |
| mk | mk.py | mk <target> | Create empty list for &, dict otherwise; reject % ! @; existing target rejected | W02.02 | — |
| mv | mv.py | mv <src> <dst> | State-only structural move with #/$ conversion or scalar transfer | W02.04 | — |
| new | new.py | new <View handle> /<module-or-layout> | Parse template, bind and switch; old module fallback not automatic 1.9 authority | W05.02 | phase24 q_template_instantiation (partial) |
| on | on.py | on !trigger @event "command" | Delegate event definition; map to current TER rather than legacy dispatch | W04.04 | — |
| q | q.py | q[.profile] <target> <prompt...> | Resolve View query target; enqueue Q | W05.10 / deferred Q | phase24 q_and_qc_commands |
| qc | qc.py | qc[.profile] <output> <prompt...> | $ # & output; raw prompt; enqueue QC | deferred Q | phase24 q_and_qc_commands |
| reload | reload.py | reload [help/roles/role <name>/prompts/routines/layout/config/commands/adapters/inputs/all] | Actual help/roles/role/prompts/routines branches and all branch; verify remaining paths and protected owner reload | W01.07/W07.05–06 | — |
| rm | rm.py | rm <target> | State/subtree and owner-specific runtime deletion incl ! @ %; legacy View handling to inspect | W02.04/W04.06/W05.02 | — |
| run | run.py | run <command or &source> | Legacy direct dispatch or snapshot once; restore via current Runner admission | W04.05 | — |
| set | set.py | set <symbol> <value> | JSON decode else raw string; owner write helper | W02.02/W01.02 | — |
| trig | trig.py | trig !name <expr> / onchange <ref> / cron "spec" | Delegate definition; grouped logical predicates, initial onchange seed, !name:pulse control field per help | W04.02–03 | — |
| unbind | unbind.py | unbind alt-1..alt-9/alt-0 | Remove stored binding and force render | W05.07 | — |

## 13 additional screenshot labels (original Git-pin search, superseded by supplemental archive)

| Label | Screenshot evidence (not authoritative syntax) | Worklist | Retrieval state |
| --- | --- | --- | --- |
| bot | bot.role.train/validate per screenshot | W07.04 | No handler located; Q deferred |
| dmx.out | validated #MEM:DMX frame | W06.05 | No handler located |
| eval | expression input/output per screenshot | W03.09 | No handler located |
| export | export exp [replace] | W03.09 | export.code/file/json confirmed separately; no EXP export handler |
| import.table | CSV dry-run and # table | W03.04 | No handler located |
| math | math.<op> <output> <values...> | W03.07 | No operation list/handler located |
| osc | osc.send host port address args | W06.05 | OSC adapter/input/runtime files present; command handler not located |
| package | status/list/install/remove/check | W07.03 | No handler located |
| shopping | shopping.<op> [payload_symbol] | W07.04 | No handler located |
| test | contracts/system/exp/usermodules/tools/all | W00.00/W08.08 | 1.9 native test command present and owner tested; historical exact groups not recovered |
| trig.reset | trig.reset !trigger | W04.03 | No separate handler located |
| um | check/add/update/ls/info/rm/pack | W07.02 | No handler located |
| web | start/stop/status | W06.07 | No handler located |

Search evidence: pinned tree includes only empty extension command package init; no matching additional concrete command file in the pinned core command directory. OSC files system/adapters/osc.py, system/inputs/osc.py and system/runtime/osc.py are present but do not alone prove osc.send. Branch search returned main; commit-message searches for import.table, trig.reset, math and shopping returned no matches. Tags endpoint rejected by connector. Search is not exhaustive history proof; exact screenshot revision remains unknown. Additional add.val/add.line, scope/role variants of q/qc, EXP reload/export also remain unresolved. Do not equate missing evidence with absent historical capability.

## Migration constraints exposed by this pass

- Legacy parser writes non-None HandlerResponse.result to second token if it starts with one of $ # & % @ ! or View root. Thus get/hget/hpost explicit output behavior is established, not just help wording. Current typed CSo, missing/null distinction and authorized output write must prevail; no generic write to arbitrary runtime root.
- Legacy command registry falls back to first dotted component; do not port that fallback. 1.9 exact recursive system/user paths and trusted selected binding supersede it.
- Legacy help says colon separates structural path and dot remains part of name. View is independent symbol space; current owner-specific grammar and named KV rules supersede any old generic object semantics.
- Legacy command metadata is per-command short/full; family help derives from selected registry. No second authoritative catalog.
- Legacy import.list is specifically semicolon CSV, not assumed generic JSON array import. Recover row helper before implementation. Legacy import.json requires direct text with no children. Legacy destructive clears must not replace current atomic mutation.
- Legacy run executes directly, cycle/loop create worker runners, on/emit access runtime internals. Preserve supported behavior through current protected CS and indivisible TER, not old bypasses.
- Tests inspected: tests/modules/test_phase24_release_candidate_smoke.py (startup ls, structural cp, q/qc, key binding), test_phase25_cleanup_and_q_regressions.py (registry, View, Q), test_phase26_layout_persistence_store.py (chat and binding persistence), test_phase23_final_cleanup.py (vocabulary). Full per-handler correspondence remains W00.03/W08.08.
- No new runtime or test changes. W00.02 IN_PROGRESS: 35/48 labels mapped to source, 13 supplemental labels still lack exact historical command implementation at pin. Continue targeted helper/contract mapping and W00.03 for verified subset; no speculative implementation of unresolved variants.

## Supplemental source recovery (2026-12-05)

Owner supplied `new(2).zip`, SHA-256 `9c4d1a0223549f501eca64e3cc35b01d9cb00cabee2710ee608504f5df5145f9`. All 13 formerly unresolved labels now mapped to actual Python source, including USER reference dmx.out. See [HISTORICAL_ARCHIVE_TRACE_v0.1.0.md](HISTORICAL_ARCHIVE_TRACE_v0.1.0.md) for precise file paths, digests, behavior, candidate tests and conflicts. The original search and limitations above are retained as historical evidence, not current unresolved-label counts. W00.02 accepted as source mapping only (48/48); exact upstream commit of ZIP and complete helper/contract correspondence remain open.
