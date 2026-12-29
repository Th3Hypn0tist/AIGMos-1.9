# deps: ["HC.CS"]
# libs: ["ERROR", "STRUCTURED"]
# target: CP
"""Operator-selected loopback JSON-RPC discovery. No tools/call, no listener."""
from http.client import HTTPConnection, HTTPException
import time
from system.hc.cs.parser import parse_arguments
from system.hc.cs.outcome import success
from system.lib.structured import encode, decode
from system.library.definition_validation import instance, _TOOL, _REF

_LIMIT = 1024 * 1024


class Session:
    """Bounded selected Streamable HTTP session. No endpoint from model output."""
    def __init__(self, port, deadline=None):
        self.port = port
        self.deadline = deadline
        self.session = None
        self.version = None
        self.number = 0

    def rpc(self, method, params, notification=False):
        self.number += 1
        identity = None if notification else self.number
        request = {"jsonrpc": "2.0", "method": method, "params": params}
        if identity is not None:
            request["id"] = identity
        headers = {"Content-Type": "application/json",
                   "Accept": "application/json, text/event-stream"}
        if self.session is not None:
            headers["Mcp-Session-Id"] = self.session
        if self.version is not None:
            headers["MCP-Protocol-Version"] = self.version
        timeout = 5 if self.deadline is None else min(5, self.deadline - time.monotonic())
        if timeout <= 0:
            raise TimeoutError("MCP deadline")
        client = HTTPConnection("127.0.0.1", self.port, timeout=timeout)
        try:
            client.request("POST", "/mcp", encode(request).encode("ascii"), headers)
            response = client.getresponse()
            session = response.getheader("Mcp-Session-Id")
            if session is not None:
                if (not session or len(session) > 256 or any(not 33 <= ord(c) <= 126 for c in session)
                        or (self.session is not None and session != self.session)):
                    raise ValueError("Invalid MCP session")
                self.session = session
            if notification:
                if response.status not in (200, 202, 204):
                    raise ValueError("MCP notification rejected")
                return None
            if response.status != 200:
                raise ValueError("MCP request rejected")
            kind = response.getheader("Content-Type", "").split(";")[0].strip()
            if kind == "application/json":
                raw = response.read(_LIMIT + 1)
                if len(raw) > _LIMIT:
                    raise ValueError("MCP response too large")
                value = decode(raw.decode("utf-8"), _LIMIT)
            elif kind == "text/event-stream":
                # A POST SSE stream may stay open after the correlated reply.
                # Ignore unrelated notifications, never execute server requests.
                remaining, data = _LIMIT, []
                while remaining > 0:
                    if self.deadline is not None and time.monotonic() >= self.deadline:
                        raise TimeoutError("MCP deadline")
                    line = response.readline(remaining + 1)
                    remaining -= len(line)
                    if not line or remaining < 0:
                        raise ValueError("Incomplete MCP event stream")
                    if line.startswith(b"data:"):
                        data.append(line[5:].strip())
                    elif not line.strip() and data:
                        value = decode(b"\n".join(data).decode("utf-8"), _LIMIT)
                        data = []
                        if type(value) is dict and value.get("id") == identity:
                            break
                else:
                    raise ValueError("MCP event exceeds bound")
            else:
                raise ValueError("Unsupported MCP response transport")
            if (type(value) is not dict or value.get("jsonrpc") != "2.0"
                    or type(value.get("id")) is not int or value["id"] != identity
                    or "error" in value or type(value.get("result")) is not dict):
                raise ValueError("Invalid MCP result")
            return value["result"]
        except HTTPException as error:
            raise ValueError("MCP HTTP protocol rejected") from error
        finally:
            client.close()

    def initialize(self):
        initialized = self.rpc("initialize", {"protocolVersion": "2025-06-18",
            "capabilities": {}, "clientInfo": {"name": "AIGMos", "version": "1.9"}})
        if initialized.get("protocolVersion") not in ("2025-06-18", "2025-03-26"):
            raise ValueError("Unselected MCP protocol version")
        self.version = initialized["protocolVersion"]
        self.rpc("notifications/initialized", {}, notification=True)

    def tools(self):
        tools, cursors, params = [], set(), {}
        for _ in range(16):
            result = self.rpc("tools/list", params)
            page = result.get("tools")
            if (type(page) is not list or len(tools) + len(page) > 128
                    or any(type(row) is not dict or type(row.get("name")) is not str
                           or not _TOOL.fullmatch(row["name"]) or type(row.get("inputSchema")) is not dict
                           for row in page)):
                raise ValueError("Unsupported MCP discovery response")
            tools.extend(page)
            cursor = result.get("nextCursor")
            if not cursor:
                if len({row["name"] for row in tools}) != len(tools):
                    raise ValueError("Duplicate MCP tool")
                return tools
            if type(cursor) is not str or len(cursor) > 1024 or cursor in cursors:
                raise ValueError("Invalid MCP cursor")
            cursors.add(cursor)
            params = {"cursor": cursor}
        raise ValueError("MCP discovery page limit")

    def call(self, name, arguments):
        result = self.rpc("tools/call", {"name": name, "arguments": arguments})
        if result.get("isError") is True:
            raise ValueError("MCP tool reported failure")
        return result


    def close(self):
        if self.session is None:
            return
        client = HTTPConnection("127.0.0.1", self.port, timeout=1)
        try:
            client.request("DELETE", "/mcp", headers={"Mcp-Session-Id": self.session,
                           "MCP-Protocol-Version": self.version or "2025-06-18"})
            client.getresponse().close()
        except (OSError, HTTPException):
            pass
        finally:
            client.close()
            self.session = None


def discover(port):
    session = Session(port, time.monotonic() + 15)
    try:
        session.initialize()
        return session.tools()
    finally:
        session.close()


def bind(errors, state, inspect=discover):
    def handle(raw, context):
        try:
            ref, = parse_arguments(raw, exact=1)
            if not _REF.fullmatch(ref):
                raise ValueError("Invalid MCP reference")
            present, definition = state.get_entry(ref)
            if not present:
                raise ValueError("Missing selected MCP instance")
            port = instance(ref, definition)
            tools = inspect(port)
        except (OSError, HTTPException, ValueError, UnicodeError, KeyError):
            errors.fail("MCP_DISCOVERY", "Selected local MCP discovery rejected", "MCP", cs=context)
        selected = set(definition["tools"])
        return success({"symbol": ref, "tools": tools,
                        "selected": sorted(selected),
                        "missing": sorted(selected - {row["name"] for row in tools})})
    return handle
