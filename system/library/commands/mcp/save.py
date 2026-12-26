# deps: ["HC.CS"]
# libs: ["ERROR", "STRUCTURED"]
# target: CP
"""Author an explicit local MCP instance definition; no connection or grant."""
import re
from system.hc.cs.outcome import success
from system.lib.structured import decode

_REF = re.compile(r"#MCP:[A-Za-z0-9_-]+:[A-Za-z0-9_-]+\Z")
_ENDPOINT = re.compile(r"http://127\.0\.0\.1:([1-9][0-9]{0,4})/mcp\Z")
_TOOL = re.compile(r"[A-Za-z0-9_.-]{1,128}\Z")


def instance(ref, value):
    if (type(ref) is not str or not _REF.fullmatch(ref)
            or type(value) is not dict or set(value) != {"endpoint", "tools"}
            or type(value["endpoint"]) is not str):
        raise ValueError("Invalid MCP instance")
    match = _ENDPOINT.fullmatch(value["endpoint"])
    if match is None or not 1024 <= int(match[1]) <= 65535:
        raise ValueError("Only explicit loopback /mcp endpoint supported")
    tools = value["tools"]
    if (type(tools) is not list or len(tools) > 128
            or any(type(name) is not str or not _TOOL.fullmatch(name) for name in tools)
            or len(set(tools)) != len(tools)):
        raise ValueError("Invalid MCP tool selection")
    return int(match[1])


def save(errors, state, ref, definition, context):
    """Selected MCP owner; save an inert definition without discovery."""
    try:
        instance(ref, definition)
    except (ValueError, KeyError, TypeError):
        errors.fail("MCP_DEFINITION", "MCP instance rejected", "MCP", cs=context)
    state.set(ref, definition)
    return success()


def bind(errors, state):
    def handle(raw, context):
        try:
            request = decode(raw, 65536)
            if type(request) is not dict or set(request) != {"symbol", "definition"}:
                raise ValueError("Invalid MCP save request")
        except (ValueError, KeyError, TypeError):
            errors.fail("MCP_DEFINITION", "MCP instance rejected", "MCP", cs=context)
        return save(errors, state, request["symbol"], request["definition"], context)
    return handle
