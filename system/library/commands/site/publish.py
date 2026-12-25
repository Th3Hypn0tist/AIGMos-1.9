# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: CP
"""Explicit local owner publication of one validated Studio draft."""
from system.hc.cs.parser import parse_arguments
from system.hc.cs.outcome import success
from system.library.commands.site.support import candidate, symbol


def bind(errors, state, project):
    def handle(raw, context):
        try:
            path, = parse_arguments(raw, exact=1)
            address = symbol(path)
            templates = candidate(state, path)
            project(templates)
        except ValueError:
            errors.fail("SITE_DEFINITION", "Studio draft rejected", "SITE", cs=context)
        state.set(address, templates[path])
        return success()
    return handle
