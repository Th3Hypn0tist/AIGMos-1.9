# Historical archive trace v0.1.0

2026-12-05 | W00.02 supplemental source evidence | UNLOCKED

Owner-supplied conversation attachment `new(2).zip`, SHA-256 `9c4d1a0223549f501eca64e3cc35b01d9cb00cabee2710ee608504f5df5145f9`, 1010 archive entries including directories and bytecode caches. Source root `new/`. Read archive members directly, no archive execution or wholesale extraction. Exact upstream Git commit/date not established. This content-addressed snapshot supplements (does not replace) pinned legacy Git commit 20383e681dd49f3be33070dba41bbcdc4034ef63. All 13 previously unresolved labels have concrete source. The earlier 35 mappings remain pinned to Git; differing archive versions must not silently overwrite them. Archive binary, config, state, caches and code are not copied into the repository in this evidence-only increment; retain the attachment for future implementation.

## Recovered command bodies

Paths relative to `new/system/cs/commands/` unless noted (DMX is `new/library/commands/DMX_out.py`). Test paths relative to `new/tests/`. Test files and selected test declarations inspected, not executed; some related tests are mapped as candidates only. Historical CP Python evidence, not MP certification.

| Label | Source | Syntax | Observed behavior / migration constraint | Worklist | Historical test evidence |
| --- | --- | --- | --- | --- | --- |
| bot | bot.py | bot.role.train/validate <role_ref> q.<alias> <goal_ref> [suite_ref] [scope_ref] [output_ref] | Inert candidate/report under #BOT; no #ROLES overwrite, automatic promotion, weight training or root #T/#MCP grant. Weight operations reserved. | W07.04 | contracts/test_bot_trainer_runtime_gates.py |
| dmx.out | new/library/commands/DMX_out.py | dmx.out #MEM:DMX:<universe>:<sub> [host] [port] | Stateless ArtDMX external output; frame validation channels 1..512 values 0..255; UDP. Historical USER reference, not built-in authority; reconcile current output manifest/CS name, do not port reflective lookup. | W06.05/W07.01 | modules/test_user_module_reference_dmx_out.py; modules/test_artnet_reference_module.py |
| eval | eval.py | eval [<$\|#\|& output>] <?expression> [inputs...] | Typed input bindings, inert definition, local scratch, optional owner materialization; delegates dynamic_data. | W03.09 | modules/test_dynamic_data_eval_contract.py |
| export | export.py | export exp [replace] | Export ? definitions to numbered .cs resource directories under library/exp; no evaluation; default refuses overwrite. Historical replace aliases force/--replace/--force. Current family naming must follow existing 1.9 rules. | W03.09 | modules/test_dynamic_data_authored_exp_library.py |
| import.table | import_table.py | import.table [--dry-run] <csv_source> #target:table | Path or text symbol; comma/semicolon/tab detection, UTF-8/BOM/Latin-1, one-based row/cell, typed scalars; dry-run counts only. Legacy clear-then-write is not acceptable 1.9 atomicity. | W03.04 | modules/test_import_table.py; contracts/test_table_import_pipeline_runtime_gates.py |
| math | math.py | math.<op> <output> <values...> | sum, avg, min, max, count, add, minus, multiply, divide, mod. $/#/& output accepted by handler; one list or explicit values. count measures length without numeric validation; other aggregations reject bool/string/nonfinite inputs; empty sum/count 0; empty avg/min/max and zero divisor error. | W03.07 | modules/test_dynamic_math_commands.py |
| osc | osc.py | osc.send <host> <port> <address> <arg1> [arg2...] | External OSC send; embedded symbol expansion, bool/int32/float32/string, explicit b:/i:/f:/s: coercions; delegate osc_out. | W06.05 | modules/test_native_osc_out.py |
| package | package.py | package.status [name]; list; check/install/remove <name> | Optional data package lifecycle; ls/rm aliases; install not execution; ledger and #SYSTEM:packages index. Reserved packages do not imply content. | W07.03 | modules/test_optional_packages.py |
| shopping | shopping.py | shopping.<op> [payload_symbol] | List add/update/delete/list; trip start/current/finish/history; cart current/add/update/price/remove/clear/checkout; inventory list/add/remove/update/move/locations; day/week/month; stats average/trend/inflation. #SHOPPING owner + $result; history and inventory update at checkout, not list planning. | W07.04 | modules/test_shopping_command.py; modules/test_shopping_inventory.py |
| test | test.py | test <contracts\|system\|exp\|usermodules\|tools\|all> | Explicit groups, test user reserved; legacy live output, single active run, $TEST:errors JSON cleared on success; no tool execution during tool validation. Preserve native 1.9 test engine and groups; add only missing accepted coverage, never revive development_host. | W00.00/W08.08 | modules/test_test_error_output.py; contracts/test_test_runner_discovery_sync.py |
| trig.reset | trig_reset.py | trig.reset !trigger | Reset state, reseed onchange, restart after predicate from now, clear fired/last-fire; preserve definition, bindings, pulse. Delegates reset_trigger_from_command. | W04.03 | modules/test_trigger_expression_contract.py (related, reset-specific test not established) |
| um | um.py | um.check/add/update <type> #source; ls [type]; info/rm <type> <name>; pack <type> <name> #destination | Five types command/input/output/adapter/layout; check inert, atomic install/update rollback, info/ledger/digest. Old test help says four types; conflict resolved only by current reused contracts, not assumed. | W07.02 | modules/test_um_commands.py; modules/test_um_all_types.py |
| web | web.py | web.start [port] [bind_ip]; web.stop; web.status | Static frontend only, default 127.0.0.1:8000, explicit wildcard bind, REST separate. Delegate web_static lifecycle; current Expose/AC governs. | W06.07 | modules/test_static_web_command.py |

### Exact source digests (SHA-256)

- `new/system/cs/commands/bot.py`: `80eb751b921cfbc39099961779cfb1b858e1b756d1bc8d96aef9b16484d8c9bc`
- `new/library/commands/DMX_out.py`: `2b273e89b423b87918b2996bb3bd24d3eed01c72d57d12a48a167a1d39ec4db4`
- `new/system/cs/commands/eval.py`: `c00f25e1fb1664b6e643cb201949ca9d316440995c8f6ad53f6d66049a434f51`
- `new/system/cs/commands/export.py`: `0a9736cd565ad6567762d34a91c893993c6d55af0808b844356817db1cff748e`
- `new/system/cs/commands/import_table.py`: `6a0bda2c3b4328fe70a80738efe1f0f3eb76992a535a6767441ff606d548fcb5`
- `new/system/cs/commands/math.py`: `e60164522fd8656818fe8670e3d72d817edc6cb078cf58586690af690b0f94a9`
- `new/system/cs/commands/osc.py`: `cf26e994e686acae601be93990624345fe5d31cd67ac887fdf47e006460ba389`
- `new/system/cs/commands/package.py`: `f077d9c591e148a494152349209146a394a1f921b752f917adefbc019cc9706d`
- `new/system/cs/commands/shopping.py`: `8e1f932ae52282c074efcddec7aa9c25a943870765ed8352b88d365698ab2032`
- `new/system/cs/commands/test.py`: `49c5160e5db334e79c1b598020972d69cf136a1c3d26fd39598ee930a25a7494`
- `new/system/cs/commands/trig_reset.py`: `da56b202aa378cbc9f5c4e0f2cbb69ae7cce6c7c23bb5da842d09197a2a69be4`
- `new/system/cs/commands/um.py`: `d4a7bb2bb19e873c6712d12bd2e0a0d0207de218fc1b0ce7cb3a3381ef031c6f`
- `new/system/cs/commands/web.py`: `206c53566010abe69687fbc0213f331390ad2c6d30acddc63a0a6fa6d605d6b6`

## Additional variants recovered within already mapped labels

- `add.py` (SHA-256 fbbeb7965afb9cdaafeea2c67dd9b7b44ad086af1753b0460c0b5602835930b4): add literal append, add.val resolves embedded symbol references, add.line resolves raw payload tail and appends text line to $/# only. & ordered list and $/# numeric append; reject mixed nonnumeric children; tests/modules/test_add_val_command.py covers raw, resolved, missing ref and text cases.
- `q.py` (a75d00b1d84d3a67f96b8f9a78afd2e8d54798c745fab90251978cc74ec00a7a): optional scope_binding; stateful target and raw prompt. `qc.py` (5753d121aa0c047a0098c3560dd81500cea3da6b3a0d28406208f50e056930ce): optional scope binding and qc.<alias>.r.<role_path> syntax, stateless output. Related test files test_q_tool_scoped_loop.py and test_qc_role_structured_output.py. Q changes still deferred; historical scope binding must not grant runtime authority in 1.9.
- `reload.py` (d508516c77a33991241ede3aa87384e07f42af4ff3d16317296af669d4eaf22c): reload exp [path], reload all integration, delegates exp_library. Authored resource reload/export test file test_dynamic_data_authored_exp_library.py includes exact ownership, invalid replacement, deletion and replace tests.
- `test` historical usermodules help is inconsistent with um's five types and includes an older four-type statement. Preserve this conflict for W00.03; current pinned USER contract is the authority.

## Further reusable source and spec inventory

Found source paths `new/system/lib/dynamic_data.py`, `exp_library.py`, `bot/role_training.py`, `contracts/table_import.py`, `contracts/bot_trainer.py`, `new/system/runtime/web_static.py`; inspect exact helper implementation before each migration. Archive includes docs/specs/EXPRESSION_ENGINE.md, COMMANDS.md, IMPORT_EXPORT.md, USER_MODULES.md, REST_AND_WEB.md and docs/contracts/ symbols_EXP.json, table_import_pipeline_contract.json, runtime_TRIGGERS_EVENTS_RUNNERS.json, test_runner_contract.json, modules_user_output.json, native_io_contracts.json, core_features_bot_trainer.json, app_features_shopping_calendar_contract.json, reload_import_mapping.json. Presence verified; full contract content and current Model correspondence not established by this pass. W00.03 must compare against current pinned Model and reused contracts. Do not copy obsolete resolver fallback, unbounded file access, reflection, legacy raw write authority or direct network execution into HardCore.

## W00.02 evidence acceptance

48/48 historical labels mapped to a concrete source file (35 Git pin + 13 supplemental archive). Evidence mapping accepted, not implementation acceptance or proof the original screenshot came from exactly this archive. Helper-level and current contract correspondence remain W00.03 and per-feature gates. No runtime changes, no new tests, no archive execution. Latest owner suite remains 271/271.
