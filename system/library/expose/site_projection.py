# deps: ["HC.CS"]
# libs: ["ERROR", "REST"]
# target: CP
"""One trusted local SITE projection using the existing WebEngine/REST transport.

Only approved panel capabilities leave the host; no browser-selected CS,
addresses, role pins or model configuration. No access when AC is selected.
"""
import json
from system.hc.cs.outcome import PendingOutcome, success
from system.library.expose.rest import Rest
from system.library.expose.rest_http_cp import ShareableRESTBinding


class SiteProjection:
    def __init__(self, port, errors, execute, restricted, select, assets, chats, jobs, sharing=None):
        self.errors, self.execute, self.restricted = errors, execute, restricted
        self.select, self.assets, self.chats, self.jobs = select, assets, chats, jobs
        self.routes = {}
        self.binding = ShareableRESTBinding(Rest("#", self.read, errors, self.write,
            lambda _: False, max_body_bytes=65536), port, self.project, sharing or {})

    def project(self):
        site, specs = self.select()
        routes, projectors = {}, {}
        for page, panels in specs.items():
            projectors[page] = {}
            for kind, panel, attrs in panels:
                if kind != "chat":
                    continue
                if set(attrs) != {"alias"} or attrs["alias"] not in self.chats:
                    raise ValueError("Unselected chat projector")
                alias = attrs["alias"]
                target = str(len(routes))
                routes[target] = alias
                projectors[page][panel] = {"kind": "chat", "role": self.chats[alias]["label"], "route": target}
        self.routes = routes
        return self.assets(site, projectors)

    def _select(self, address, prefix, operations):
        if address.startswith(prefix):
            parts = address[len(prefix):].split(":")
            if len(parts) == 2 and parts[0] in self.routes and parts[1] in operations:
                return self.routes[parts[0]], parts[1]
        self.errors.fail("EXP_MISSING", "Unselected SITE panel route", "WEBENGINE")

    def _status(self, alias):
        job = self.jobs.get(alias)
        if job is None:
            return "ready"
        result = job.poll()
        if result is None:
            return "pending"
        return ("error: " + result.error.record["code"] if result.is_failure() else "complete")

    def read(self, address):
        alias, operation = self._select(address, "?REST:panel:", ("history", "status"))
        if operation == "status":
            return success(self._status(alias))
        return self.restricted("get " + self.chats[alias]["history"])

    def write(self, address, value):
        alias, _ = self._select(address, "#REST:panel:", ("send",))
        if (type(value) is not str or not value.strip() or len(value.encode("utf-8")) > 16384
                or self._status(alias) == "pending"):
            raise ValueError("Invalid or busy chat turn")
        chat = self.chats[alias]
        self.execute("set " + chat["input"] + " " + json.dumps(value, ensure_ascii=True)).require_success()
        pending = self.execute(chat["command"] + " " + chat["root"] + " " + chat["input"]).require_success()
        if not isinstance(pending, PendingOutcome):
            raise ValueError("Selected Q command did not admit a deferred turn")
        self.jobs[alias] = pending
        return success()
