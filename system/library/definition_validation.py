# deps: []
# libs: ["ERROR", "TOOL_DEFINITIONS"]
# target: CP
"""Inert definition validators used by the single BASIC publication path."""
import re
from system.lib.tools import Tools, _segment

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


def validate_mcp(errors, ref, definition, context):
    """Validate an explicit local MCP definition without discovery or STATE writes."""
    try:
        instance(ref, definition)
    except (ValueError, KeyError, TypeError):
        errors.fail("MCP_DEFINITION", "MCP instance rejected", "MCP", cs=context)
    return definition


def allowed_handler(registry, name):
    return (type(name) is str and all(_segment(part) for part in name.split("."))
            and registry.effect(name) in ("read", "compute", "result"))


def handler_inventory(registry):
    """Selected effect-class inventory; descriptors still need owner validation."""
    return [name for name in registry.names() if allowed_handler(registry, name)]


def validate_tool(errors, registry, ref, row, context):
    """Validate and normalize an inert definition without writing STATE."""
    try:
        if (type(ref) is not str or not ref.startswith("#T:") or
                ref[3:].split(":")[0].casefold() == "system"):
            raise ValueError("System tools are read only")
        selected = Tools({ref: row}).resolve(ref)
        if not allowed_handler(registry, selected["handler"]["ref"]):
            raise ValueError("Tool handler is not selected read/compute/result CS")
    except (ValueError, KeyError, TypeError):
        errors.fail("TOOL_DEFINITION", "Tool definition rejected", "TOOL", cs=context)
    return selected

