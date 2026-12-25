# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: CP
"""Derived local navigation and selected template inventory."""
from system.hc.cs.outcome import success
from system.library.commands.site.support import selected


def bind(errors, state, project, published=None):
    def handle(raw, context):
        try:
            mode = raw.strip()
            if mode not in ("", "published") or (mode and published is None):
                raise ValueError("site.tree takes no arguments" if published is None
                                 else "Invalid site.tree selection")
            templates = selected(state)
            if mode == "published":
                return success(published(templates))
            tree = project(templates)
        except ValueError:
            errors.fail("SITE_DEFINITION", "Selected site rejected", "SITE", cs=context)
        return success({"templates": sorted(templates), "tree": tree})
    return handle
