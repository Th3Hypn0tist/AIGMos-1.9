# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: CP
"""Explicit local owner publication of one validated Studio draft."""
from system.hc.cs.parser import parse_arguments
from system.hc.cs.outcome import success
from system.library.commands.site.support import candidate, candidate_text, request, symbol


def bind(errors, state, project):
    def handle(raw, context):
        try:
            if raw.lstrip().startswith("{"):
                # The exact confirmed source travels with the publication.
                # Never read another operator's mutable draft slot here.
                path, source = request(raw)
                templates = candidate_text(state, path, source)
            else:
                path, = parse_arguments(raw, exact=1)
                templates = candidate(state, path)
            address = symbol(path)
            project(templates)
        except (ValueError, RecursionError):
            errors.fail("SITE_DEFINITION", "Studio draft rejected", "SITE", cs=context)
        state.set(address, templates[path])
        return success()
    return handle
