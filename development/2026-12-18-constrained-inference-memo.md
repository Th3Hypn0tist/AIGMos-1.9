# Constrained Inference Development — memo

Date: 2026-12-18
Status: Working agreement; not a locked architecture specification.

## Objective
Continue AIGMos development under constrained inference capacity without changing the architecture to accommodate external tooling limitations.

## Workflow
- Read relevant specifications, source files and tests directly from GitHub.
- Resolve prerequisites and report specification conflicts before implementation.
- Implement bounded changes without unauthorized architectural decisions or dependencies.
- Validate deterministically; distinguish executed tests from unexecuted tests.
- Record modified files, blockers, deviations and next action.
- Use repository-based handoffs rather than relying on chat history.

## Delivery
Prefer direct repository commits when write access is available. Otherwise deliver complete modified files with exact repository-relative paths, tests and execution commands. For larger changes, use a ZIP preserving the directory structure. The Structure Architect integrates files locally and supplies actual test results as needed.

## Current baseline
Repository: Th3Hypn0tist/AIGMos-1.9
Branch: dev/backend-manifest-integration
GitHub read access verified. This memo is the write-access probe. Runtime and test status have not yet been audited.

Next action: inspect existing development documentation, backend manifest contracts, runtime integration and tests before selecting the next implementation task.

Intelligence is a replaceable resource. Structure is the continuity layer.
