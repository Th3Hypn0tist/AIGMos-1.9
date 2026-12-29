## Owner decision — native routine LIB and MetaModule namespace (2026-12-28)

See `developer/contracts/AIGMos_1.9_Routine_LIB_MetaModule_v0.1.0.json` (UNLOCKED). `#R` (RW) and `#R:system` (RO) use existing LIB, hierarchical directories and terminal `.cs` files, one CS command per line; omit `.cs` from symbolic addresses. `&` is a distinct ordinary STATE zero-based ordered array. Load a library routine explicitly with `cp #R:<name> &<name>`; run the active array only. MetaModule-owned routines use `&MM.<module>.` prefix, e.g. `&MM.chat.main`; Studio generates it and scopes the inventory. No duplicate library store or automatic synchronization between library and active array. `install all` prepares definitions only; explicitly start REST, then WebEngine. Latest owner clarification 2026-12-29; fresh development cutover only. This supersedes conflicting older development naming/storage examples, not locked contracts.

# Routine composition — Studio reference use case

Date: 2026-12-25. Status: UNLOCKED development contract / owner clarification; not a new locked canonical contract. Existing pinned contracts remain authoritative. No runtime changes.

## Routine invariants
- A routine is only an ordered list of registered CS OneShot commands. It accepts no continuous operation or open-ended wait.
- A command may invoke another routine; composition can nest. The runner does not interpret domain semantics.
- QC, lint, payload transfer, bounded retry and branching use existing command mechanisms; do not add a workflow language or engine primitives merely for Studio. Exact command/binding mapping must be audited before implementation.
- A user decision is outside the completed OneShot routine. Preview generation terminates; acceptance initiates a separate authorized operation.

## Studio / WebEngine
- Studio's protected original layout is .tmpl in System Library (RO to user). Studio consumes the same layout projection as other interfaces. Any editable instance layout is separate; exact selection mechanism must be reconciled with existing library rules.
- #SITE is .tmpl data; WebEngine is its static display/projector, with JavaScript interaction allowed (local UI state, drag/drop, dynamic rendering and selected action bindings). Static transport does not mean passive UI. No editor-specific HTTP service or domain logic in WebEngine.
- Studio consumes existing routines, prompts and chat. Its sole export format is .tmpl. One dedicated .tmpl linter tool suffices for the AI-assisted use case; reuse the existing validator. No separate HTML/JS/code generation tools.

## Reference routine: propose a layout
1. Read existing .tmpl and the selected chat's own history.
2. Invoke summarization subroutine: chat history -> QC -> summary, once.
3. Invoke generation QC with summary, original .tmpl and system prompt containing strict .tmpl output specification.
4. Pass complete generated .tmpl to deterministic linter tool.
5. On failure, next QC receives the exact previous generated .tmpl as result and exact linter errors as error, alongside the original generation inputs. No intermediate summarization, rewriting or accumulated retry history. QC returns a complete replacement .tmpl, not a diff.
6. Maximum three total generation/lint attempts (initial + two retries). Third failure terminates with controlled ERROR and last result/error. No preview or publication on failure.
7. On lint success, project the validated candidate for preview and end the routine. User rejection leaves original unchanged. Explicit user acceptance starts a separate CS publication operation, subject to existing authority boundaries. QC has no direct #SITE write authority.

Conceptual retry payload (not a new wire schema):
```json
{"result":"<exact previous .tmpl>","error":"<exact linter errors; preserve actual type>"}
```

## Acceptance and open reconciliation
- Test owner-reported baseline: TOTAL 320 | OK 320 | ERROR 0 | 10202.331 ms, following static projection commit 57f8c1e. No tests run by assistant.
- Audit current OneShot admission, nested routine execution, payload binding, QC result/error handling, retry/branch commands, preview and publication before coding. Do not invent command names or change locked contracts.
- Exact system library seed path, instance selection, stale proposal handling, protected LAN action ingress and final IAM/AC mappings remain open. No implicit grants. Keep public static snapshot free of private data.
- Preserve implementation order: WebEngine/Studio base, Routine, Prompt, Tool, MCP, Project/Symbolic Memory, Chat, then AI-assisted Studio composition and owner verification before KE.


## Latest owner decisions — Studio composition

Read [STUDIO_COMPOSITION.md](STUDIO_COMPOSITION.md) first for the updated MetaModule hierarchy, bootstrap, TOOL clarification and unified delivery. It supersedes conflicting earlier Studio/Coder naming and delivery order.

## Owner clarification — clean development-instance cutover (2026-12-28)

**PRESERVE_USER_DATA = FALSE for this development cutover.** The owner explicitly waived preservation of old runtime user data. This supersedes earlier preservation/migration requirements in worklists and handovers. Do not develop or retain legacy readers, migration utilities, dual stores, aliases or fallback paths merely to preserve old installations. Remove replaced code/data formats and update tracked package definitions, system routines, manifests, BOT/TER references and fixtures together. Acceptance uses a fresh development instance with the new definitions, `install all`, and explicit REST then WebEngine startup. Any old local runtime data may be discarded by the operator; no automatic deletion of volumes, databases, configuration or unrelated files on boot. Repository source, locked contracts, access/validation boundaries and one-way source backup obligations remain protected. NO_AUTONOMOUS_TESTING remains in force.
