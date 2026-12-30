# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: CP
"""Private selected Studio authoring projection, never a public asset."""
from system.hc.cs.parser import parse_arguments
from system.hc.cs.outcome import success
from system.library.commands.site.support import draft_symbol, selected, symbol


def bind(errors, state, draft_type, resolve_template, root_seed, editor_seed):
    def handle(raw, context):
        try:
            args = parse_arguments(raw, min_args=1, max_args=2)
            path = args[0]
            symbol(path)
            templates = selected(state)
            if len(args) == 2:
                if args[1] != "draft":
                    raise ValueError("Invalid Studio source mode")
                present, source = state.get_entry(draft_symbol(path))
                if not present:
                    raise ValueError("Missing Studio draft")
                saved = True
            elif path in templates:
                source = templates[path]
                saved = True
            elif path == "index.tmpl":
                # Explicit new root draft; independent installed SITE roots
                # do not constitute a published top-level index.
                source = root_seed
                saved = False
            else:
                raise ValueError("Template not selected")
            editor = (resolve_template(templates, "studio.tmpl")
                      if "studio.tmpl" in templates else
                      (editor_seed() if callable(editor_seed) else editor_seed))
            projection = {"path": path, "templates": sorted(templates),
                          "saved": saved, "editor": draft_type(editor).projection(),
                          "draft": draft_type(source).projection()}
        except (ValueError, RecursionError):
            errors.fail("SITE_DEFINITION", "Selected Studio source rejected", "SITE", cs=context)
        return success(projection)
    return handle
