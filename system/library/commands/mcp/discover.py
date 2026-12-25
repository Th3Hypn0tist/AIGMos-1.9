# deps: ["HC.CS"]
# libs: ["ERROR", "STRUCTURED"]
# target: CP
"""Operator-selected loopback JSON-RPC discovery. No tools/call, no listener."""
from http.client import HTTPConnection, HTTPException
from system.hc.cs.parser import parse_arguments
from system.hc.cs.outcome import success
from system.lib.structured import encode, decode
from system.library.commands.mcp.save import instance, _TOOL, _REF

_LIMIT = 1024 * 1024


def _rpc(port, method, params, identity):
    request = {"jsonrpc": "2.0", "method": method, "params": params}
    if identity is not None:
        request["id"] = identity
    client = HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        client.request("POST", "/mcp", encode(request).encode("ascii"),
                       {"Content-Type": "application/json", "Accept": "application/json"})
        response = client.getresponse()
        raw = response.read(_LIMIT + 1)
        if len(raw) > _LIMIT:
            raise ValueError("MCP response too large")
        if identity is None:
            if response.status not in (200, 202, 204):
                raise ValueError("MCP notification rejected")
            return None
        if response.status != 200 or response.getheader("Content-Type", "").split(";")[0].strip() != "application/json":
            raise ValueError("MCP JSON response required")
        value = decode(raw.decode("utf-8"), _LIMIT)
        if (type(value) is not dict or value.get("jsonrpc") != "2.0"
                or type(value.get("id")) is not int or value["id"] != identity
                or "error" in value or type(value.get("result")) is not dict):
            raise ValueError("Invalid MCP result")
        return value["result"]
    finally:
        client.close()


def discover(port):
    initialized = _rpc(port, "initialize", {"protocolVersion": "2025-06-18",
        "capabilities": {}, "clientInfo": {"name": "AIGMos", "version": "1.9"}}, 1)
    if initialized.get("protocolVersion") != "2025-06-18":
        raise ValueError("Unselected MCP protocol version")
    _rpc(port, "notifications/initialized", {}, None)
    result = _rpc(port, "tools/list", {}, 2)
    tools = result.get("tools")
    if (type(tools) is not list or len(tools) > 128 or result.get("nextCursor")
            or any(type(row) is not dict or type(row.get("name")) is not str
                   or not _TOOL.fullmatch(row["name"]) or type(row.get("inputSchema")) is not dict
                   for row in tools)
            or len({row["name"] for row in tools}) != len(tools)):
        raise ValueError("Unsupported MCP discovery response")
    return tools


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
