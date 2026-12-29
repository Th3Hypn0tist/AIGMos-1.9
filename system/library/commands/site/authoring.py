# deps: []
# libs: []
# target: CP
"""Trusted selected Studio action bridge; no listener or authority of its own."""
import json
from system.library.commands.site.support import symbol, request, draft_symbol


class StudioActions:
    """Bind only the four selected Studio operations to authenticated BOOT.

    The credential is provided by the owning ingress, never by request
    data. Each command is independently admitted by the injected live
    IAM/AC ingress. No arbitrary command or URL is accepted.
    """
    def __init__(self, restricted, execute):
        if not callable(restricted) or not callable(execute):
            raise ValueError("Authenticated Studio ingress required")
        self._restricted, self._execute = restricted, execute

    def invoke(self, action, payload, credential):
        if type(payload) is not dict:
            raise ValueError("Invalid Studio action payload")
        if action == "open":
            if set(payload) not in ({"path"}, {"path", "draft"}):
                raise ValueError("Invalid Studio source request")
            path = payload["path"]
            symbol(path)
            draft = payload.get("draft", False)
            if type(draft) is not bool:
                raise ValueError("Invalid Studio source mode")
            return self._restricted("site.open " + path + (" draft" if draft else ""), credential)
        if action not in ("edit", "save", "publish"):
            raise ValueError("Studio action not selected")
        raw = json.dumps(payload, ensure_ascii=True, allow_nan=False, separators=(",", ":"))
        if len(raw) > 512 * 1024:
            raise ValueError("Layout request too large")
        if action == "edit":
            if set(payload) not in ({"raw"}, {"raw", "action"}):
                raise ValueError("Invalid Studio edit request")
            return self._restricted("site.edit " + raw, credential)
        path, source = request(raw)
        command = ("set " + draft_symbol(path) + " " + json.dumps(source, ensure_ascii=True)
                   if action == "save" else "site.publish " + raw)
        return self._execute(command, credential)
