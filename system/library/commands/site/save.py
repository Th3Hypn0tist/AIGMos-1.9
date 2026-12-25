# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: CP
"""Validate a whole-site candidate before saving the path-scoped layout draft."""
from system.hc.cs.outcome import success
from system.library.commands.site.support import candidate_text, draft_symbol, request


def bind(errors, state, project):
    def handle(raw, context):
        try:
            path, source = request(raw)
            project(candidate_text(state, path, source))
        except (ValueError, RecursionError):
            errors.fail("SITE_DEFINITION", "Studio draft rejected", "SITE", cs=context)
        state.set(draft_symbol(path), source)
        return success()
    return handle
