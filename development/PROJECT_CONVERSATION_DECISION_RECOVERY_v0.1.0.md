# Project conversation decision recovery — W00.04

2026-12-06 | UNLOCKED development evidence | source review, no runtime changes

Owner clarified that the prior project conversations should contain the decisions needed for restoration. Treat prior owner decisions as a source of requirements alongside current Model and pinned implementation/specification evidence. Search relevant conversations before treating an apparent documentation gap as an undecided design. Distinguish an owner decision from an assistant proposal, and a retrieval gap from an actual open decision.

## Retrieved owner-decision evidence

The following are paraphrases from conversation retrieval, not verbatim transcript excerpts or newly approved schemas. Dates use the retrieved message dates; timestamps below are UTC. The search did not return full original threads or stable message URLs.

| Retrieved date/time (UTC) | Owner decision | Correspondence |
|---|---|---|
| 2026-11-23 09:35:24 | Logger modes off/cs/ac; off default; one unified Error mechanism. | LOG mode, ERROR shared mechanism |
| 2026-11-23 09:39:32 | Error Buffer length configured in config.json, 1..n or 0=all; error causes CS command/parameter logging; Log Buffer has same count semantics; cannot fully disable error-triggered logging. | LOG/ERROR independent buffers and failure trace |
| 2026-11-23 09:41:00 | Error carries AC identity whenever active; same mechanism applies to BOOT and user modules. | ERROR-05, shared ErrorSystem |
| 2026-11-25 06:44:21 | Error is a shared System Lib, not HC.CS; Error owns Error Buffer, Logging owns Log Buffer. | ERROR-03, LOG-01 |
| 2026-11-27 17:13:03 | ERROR always HARD FAIL. | ERROR-06, CSO hard-fail delta |
| 2026-11-22 07:58:05 | INPUT uses MEM; FILE used separately for persistent storage. | General storage boundary; not a diagnostic-specific persistence mandate |
| 2026-11-22 08:19:47 | Optional AC at CS; checks STATE read/write, CSi/CSo. | A19-007/012/072; no parallel authorization path |
| 2026-12-04 13:24:32 and 13:25:38 | KE registers commands/EXPOSE/resource branches; user rights determine use; SQLite remains basic STATE. | General composition/authorization context, not a diagnostic command declaration |

The diagnostic decisions above agree with existing retrieved Model/CTRCT/ERROR and LOGGING shards and developer/contracts/AIGMos_1.9_CS_Logging_v0.1.0.json / AIGMos_1.9_Unified_Error_Record_CSo_Context_v0.1.2.json. Do not reopen them as new design questions. The generic read/write and explicit FILE boundary must be reused for applicable functionality; it does not by itself name a diagnostic resource or authorize its disclosure.

## Not located in retrieved owner messages

Exact runtime address/command for diagnostic read/clear/export, canonical diagnostic resource declarations for AC, exact secret classification/parameter masking, diagnostic-specific automatic FILE policy, non-CS deferred actor attribution details. Prior assistant notes saying that these were open are not themselves owner decisions. The available search returned relevant excerpts/summaries, not an exhaustive project transcript; failure to retrieve a decision does not establish that it was never made. CW #LOGIC identifiers must not be interpreted as runtime buffer addresses without evidence.

W00.04 remains IN_PROGRESS, with current scoped diagnostics implementation awaiting the owner native suite. Continue source recovery for missing details as relevant; do not invent commands, duplicate authorization, or stop unrelated tasks. No changes to Model, main, code, tests or task acceptance.

## 2026-12-10 checkpoint — directly observed owner clarifications in the current conversation

- Static HTML: `library/statichtml`, content unchanged, configurable port (default 80), start/stop from Expose tool; user runs on a server. D-022.
- "työkalu expose.tmpl ja paneelin nimi exposes"; "view templatet on nyt hakemisto/view.tmpl, kun ne pitäs olla vaan nimi.tmpl". D-023.
- "kaikki configit /config alle ja exposet omaan exposes.json"; "config.jsonin puute pitäs vaan laukasta onboarding". D-020/021.
- 2026-12-09: "triggerit lukee statea. eventit triggereitä ja ne käynnistää käskyn cs:ssä. CS = runner käytännössä." D-024. Semantic read direction and actual execution ownership; no inference of new private STATE API, scheduler deletion or EXP dependence.
- 2026-12-10: images deferred; preserve development notes in GitHub. Diagrams are exploratory only. No additional native test result located in the conversation recovery; do not infer acceptance from the user's qualitative feedback.

This checkpoint covers the accessible conversation and reviewed branch, not an exhaustive audit of every historical conversation or all repositories.
