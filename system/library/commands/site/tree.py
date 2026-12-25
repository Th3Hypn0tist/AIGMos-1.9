# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: CP
"""Derived local navigation and selected template inventory."""
from system.hc.cs.outcome import success
from system.library.commands.site.support import selected


def bind(errors, state, project, published=None):
    def handle(raw, context):
        try:
            args = raw.split()
            if len(args) == 1 and args[0].startswith("#SITE:"):
                templates = selected(state, args[0])
                return success({"templates": sorted(templates), "tree": project(templates)})
            if (args and (args[0] != "published" or len(args) > 2 or published is None)):
                raise ValueError("site.tree takes no arguments" if published is None
                                 else "Invalid site.tree selection")
            root = args[1] if len(args) == 2 else "#SITE"
            templates = selected(state, root)
            if args:
                return success(published(templates))
            tree = project(templates)
        except ValueError:
            errors.fail("SITE_DEFINITION", "Selected site rejected", "SITE", cs=context)
        return success({"templates": sorted(templates), "tree": tree})
    return handle
