# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: CP
"""Derived local navigation and selected template inventory."""
from system.hc.cs.outcome import success
from system.library.commands.site.support import selected


def bind(errors, state, project):
    def handle(raw, context):
        try:
            if raw.strip():
                raise ValueError("site.tree takes no arguments")
            templates = selected(state)
            tree = project(templates)
        except ValueError:
            errors.fail("SITE_DEFINITION", "Selected site rejected", "SITE", cs=context)
        return success({"templates": sorted(templates), "tree": tree})
    return handle
