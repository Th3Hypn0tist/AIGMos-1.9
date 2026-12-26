# AIGMos — Final OneShot Implementation Protocol

## Source of truth
REPOSITORY = Th3Hypn0tist/AIGMos-1.9
BRANCH = coderunner
LAST_KNOWN_IMPLEMENTATION_COMMIT = 2ae8efd049581c78377112fe7a8a28b1afb4a6dd
BACKUP_REPOSITORY = Th3Hypn0tist/AIGMos-metamodules

Read current HEAD, HANDOVER.md, WORKLIST.md, ONESHOT_IMPLEMENTATION.md, GUI_ARCHITECTURE.md, ROUTINE_COMPOSITION.md, STUDIO_COMPOSITION.md in development/coderunner and root AGENTS.md. Latest explicit owner decisions override historical documentation. Inspect implementation; documentation is not proof.

## Execution
MODE = ONESHOT
PRIMARY_TASK = IMPLEMENTATION
ARCHITECTURE_REDESIGN = FORBIDDEN
NEW_DEPENDENCIES = FORBIDDEN
AUTONOMOUS_TEST_EXECUTION = FORBIDDEN
INTERMEDIATE_REPORTS = DISABLED
COMMIT = AUTHORIZED
FORCE_PUSH = FORBIDDEN
MAIN_MERGE = FORBIDDEN

Use remaining budget for implementation, not repeated planning. Batch source reads and related modifications. Prefer coherent atomic commits. Stop for clarification only for genuine structural blockers; continue independent work. Preserve working implementations.

## Invariants
CS is the common execution interface. Commands delegate to resource owners. CLI/TUI/WebEngine share parser semantics. Routines compose existing CS, one command per .cs line, including subroutines. .tmpl defines presentation/composition. #SITE interactive site, #WEB static, $ KV, # hierarchical symbols, & routines. MetaModules compose capabilities. Editors and projectors do not own independent persistence. System Library RO. No new editor authorization layer; never bypass active AccessCore. Secure by limitations.

## Priority 0 — Preserve current implementation
Inspect shared browser definition editor, ordered command bindings, native routine CRUD, typed navigation, project-scoped memory tools, shared chat submission, generic SITE navigation, Studio composition. Correct concrete defects. Manifest existence is not completion.

## Priority 1 — Canonical navigation
All editors use shared ls/cat:
- ls: primitive inventory
- ls # / $ / &: respective inventories
- ls #P: immediate children
- ls $foo*: prefix selection
- ls ! / @ / % / > / |: trigger/event/runner/expose/layout inventories through owners
- cat <resource>: typed inspection through owner
Colon hierarchy, dot-separated names. Stored JSON documents are not directories. No editor-specific directory walkers. Consult 1.8 reference for exact legacy semantics; do not invent missing behavior. Complete #T hierarchy using existing tool ownership.

## Priority 2 — Declarative editor operations
Enumerate via ls, inspect via cat, display editable representation, store input through existing state, invoke operation routine, validate through resource owner, display outcome, refresh projection. Move resource semantics, validation, persistence and execution out of browser-specific code into existing CS/routines and .tmpl composition. Generic browser presentation only. Editor action routines visible in Routine Editor subject to ownership/mutability. Use run, cp, ls, cat and existing resource operations. No second action framework.

## Priority 3 — Routine Editor
Actual inventory: native, installed MetaModule, System Library, editor action routines and nested compositions. Show ownership/RO and full ordered CS sequence. Preserve dotted names. User-owned CRUD through existing CS. Immutable system routines remain RO.

## Priority 4 — Prompt Editor and QC
Edit #P only; no parallel registry or orchestration. qc.<alias> <output> <prompt1> ... <promptN>. First argument output, all subsequent arguments ordered prompt composition regardless of #/$.
Example: qc.coder #project:output #P:system:command:module-def $tasks:make_command $task:command-def
Use existing Q/QC backend; no invented argument categories.

## Priority 5 — Tool and MCP Editors
Shared definition editor: hierarchical #T selection, existing command selection, ordered argument definitions, dynamic argument count, bindings, generated CS preview, existing input/output and resource scope contracts, CS validation/persistence. Tools bind existing capabilities. MCP uses existing adapter and definitions; discovery explicit; no implicit grants, automatic execution or authority expansion.

## Priority 6 — Project-scoped symbolic memory
Integrate existing project-relative ls/cat tools into normal local Q. Trusted runtime selects root, e.g. #project:coder. Tool ls -> ls #project:coder; ls tasks -> ls #project:coder:tasks; cat tasks:current -> cat #project:coder:tasks:current.
Model cannot supply/change root or escape via absolute references. Read-only, existing ToolDispatch admission, structural scope independent of AC activation, active AC enforced. No parallel memory store or commands. If project/chat binding is undefined, report blocker rather than invent registry; continue independent work.

## Priority 7 — Chat, ChatRole, Alias
Chat owns ChatRole/history. #CHAT owner-directed address subject to existing contracts; no speculative migration. Role Editor edits ChatRole, Alias Editor edits model bindings, SymbolViewer displays bound history, CS Panel submits commands. Default input q <role> <prompt>; explicit run <command> follows existing CS semantics. No chat-specific parser. Alias changes preserve history. Provider and profile separate. Context meter uses actual provider token accounting, no extra inference or character estimates.

## Priority 8 — Studio
Composed MetaModule; independent Layout, Routine, Prompt, Alias, Tool, MCP, Symbolic Memory, Role editors, chat composition controls, SymbolViewer, CS Panel. No duplicate implementations. Layout Editor exports .tmpl only. Existing install/publication; no silent overwrite of installed user definitions.

## Priority 9 — Jeeves
Normal composition, no special runtime. LEFT projects/chats; CENTER Context Meter, SymbolViewer, CS Panel; RIGHT active chat model settings. Independently collapsible sides; center expands. Independent history scrolling, compact input, readable model selection, context/output limits, shared history, generic breadcrumb and immediate-child SITE navigation. Fix generic geometry at owner, not Jeeves-specific CSS.

## Tests
Test.owner = Contract.owner
Test.requirement ∈ Contract.requirements
Test.fixture ∈ SupportedInstances
Jeeves/Studio are fixtures, not personalized generic requirements. Correct invalid ownership, obsolete assertions, masking, implementation coupling. Add regression coverage in existing framework. Never weaken valid assertions. Owner executes runtime tests locally; do not run suite.

## Exclusions
External AIGMos MCP server, Unsloth delegation/#UNSLOTH, OSC trace, new AC architecture, persistence engines, parsers, editor frameworks, dependencies, unrelated refactoring.

## Completion
Inspect complete diff; static syntax/definition consistency, manifests/bindings vs implementation, duplicates, authority expansion, locked contracts. Update WORKLIST.md and HANDOVER.md with actual status: IMPLEMENTED / PARTIAL / BLOCKED / NOT_STARTED / OWNER_VERIFICATION_REQUIRED. No runtime verified claim without owner verification. Commit to coderunner using current HEAD as expected parent; no force. If MetaModule definitions change, synchronize complete changed package directories to backup repository with exact source commit/blob provenance. AIGMos-1.9 remains SSOT; backup not runtime dependency.

## Final report
Commit SHA, implemented functionality, incomplete functionality, blockers, decisions without explicit owner guidance, backup status, owner verification instructions. No new plan instead of code. No claims of uncommitted work.

START IMPLEMENTATION IMMEDIATELY.
