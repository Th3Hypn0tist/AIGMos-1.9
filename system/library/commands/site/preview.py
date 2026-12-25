# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: CP
"""Preview stored or draft .tmpl geometry, without publishing."""
from system.hc.cs.parser import parse_arguments
from system.hc.cs.outcome import success
from system.library.commands.site.support import candidate, selected, symbol


def bind(errors, state, project, layout):
    def handle(raw, context):
        try:
            parts = parse_arguments(raw)
            if len(parts) not in (1, 2) or (len(parts) == 2 and parts[1] != "draft"):
                raise ValueError("Invalid preview arguments")
            path = parts[0]
            symbol(path)
            templates = candidate(state, path) if len(parts) == 2 else selected(state)
            tree = project(templates)
            geometry = layout(templates, path)
        except ValueError:
            errors.fail("SITE_DEFINITION", "Selected template rejected", "SITE", cs=context)
        return success({"path": path, "tree": tree, "layout": geometry})
    return handle
