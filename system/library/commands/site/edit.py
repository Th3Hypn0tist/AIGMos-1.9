# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: CP
"""Pure Studio edit of an explicitly supplied draft; no STATE mutation."""
import json
from system.hc.cs.outcome import success
from system.library.commands.site.support import text


def bind(errors, draft_type):
    def handle(raw, context):
        try:
            if len(raw.encode("utf-8")) > 512 * 1024:
                raise ValueError("Layout request too large")
            request = json.loads(raw)
            if type(request) is not dict or set(request) not in ({"raw"}, {"raw", "action"}):
                raise ValueError("Invalid layout request")
            draft = draft_type(text(request["raw"]))
            selection = draft.apply(request["action"]) if "action" in request else ()
            result = draft.projection(selection)
        except (ValueError, RecursionError):
            errors.fail("SITE_DEFINITION", "Selected layout edit rejected", "SITE", cs=context)
        return success(result)
    return handle
