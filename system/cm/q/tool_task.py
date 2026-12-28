# deps: []
# libs: ["STRUCTURED","PROVIDER_FLOW"]
# target: CP
"""Shared bounded Q/QC tool loop. Model output is inert.

The selected binding names exact relevant tools, also present in the
pinned role. ToolDispatch owns live authorization and restricted CS.
One tool call per round, at most three rounds by default. No fallback,
automatic retries, model-selected permissions or tool state writes.
"""
from system.lib.provider_flow import drive
from system.cm.q.profiles import _digest
from system.lib.structured import encode, decode, validate


class ToolFlowError(ValueError):
    """Fixed diagnostic from the bounded tool flow, not remote response text."""


class ToolTask:
    def __init__(self, role, digest, selection, max_rounds=3, *, system_selected=False):
        if ((not (system_selected and role is None and digest is None) and (type(role) is not str or not (role.startswith("#ROLE:")
                or (role.startswith("#ROLES:") and role.endswith(".role")))
                or not _digest(digest) or len(digest) != 64))
                or type(selection) not in (tuple, list) or len(selection) > 32
                or any(type(ref) is not str or not ref.startswith(("#T:", "#MCP:") if system_selected else ("#T:",)) for ref in selection)
                or len(set(selection)) != len(selection)
                or (role is None and any(not ref.startswith("#MCP:") for ref in selection))
                or type(max_rounds) is not int or not 1 <= max_rounds <= 3):
            raise ToolFlowError("Invalid Q tool binding")
        self.role, self.digest = role, digest
        self.selection, self.max_rounds = tuple(selection), max_rounds
        self.system_selected = system_selected

    def run(self, *args, **kwargs):
        return drive(self.flow(*args, **kwargs))

    def flow(self, number, profile, role, prompt, provider, dispatch, actor, allowed, deadline, history=None, usage=None, append=None, trace=None):
        if (role.get("digest") != self.digest or profile["stream"] != callable(append)
                or not callable(getattr(provider, "tool_turn", None))
                or type(prompt) is not str or not prompt.strip()
                or len(prompt.encode("utf-8")) > (1048576 if history is not None else 262144)
                or not {ref for ref in self.selection if ref.startswith("#T:")}.issubset(role.get("tool_grants", []))):
            raise ToolFlowError("Invalid Q tool request")
        # Selected references must be exact leaves: no implicit branch
        # expansion in this initial model-facing composition.
        allowed()
        rows = dispatch.select(list(self.selection), actor)
        if (len(rows) > 32 or (not self.system_selected and any(row["symbol"] not in self.selection for row in rows))
                or (self.system_selected and not {ref for ref in self.selection if ref.startswith("#T:")}
                    .issubset({row["symbol"] for row in rows}))
                or (self.system_selected and any(not any(row["symbol"].startswith(ref + ":") for row in rows)
                    for ref in self.selection if ref.startswith("#MCP:")))):
            raise ToolFlowError("Q tool requires exact tool leaves")
        mapped = {"t" + str(i): row for i, row in enumerate(rows)}
        messages = ([{"role": "user", "content": prompt}] if history is None
                    else decode(encode(history)))
        if (type(messages) is not list or not 1 <= len(messages) <= 255
                or len(messages) % 2 != 1
                or any(type(row) is not dict or set(row) != {"role", "content"}
                       or row["role"] != ("user" if i % 2 == 0 else "assistant")
                       or type(row["content"]) is not str
                       for i, row in enumerate(messages))
                or messages[-1]["content"] != prompt or len(encode(messages)) > 1048576):
            raise ToolFlowError("Invalid tool conversation")
        wire_role = {"system": role["system"]}
        if "schema" in role:
            wire_role["schema"] = decode(encode(role["schema"]))
        seen = set()
        remaining = profile["max_tokens"]
        for turn in range(self.max_rounds + 1):
            allowed()
            current = dispatch.select(list(self.selection), actor)
            if encode(current) != encode(rows):
                raise ToolFlowError("Q tool tool authority changed")
            if (yield (provider.check_pin, (dict(profile),))) is not True:
                raise ToolFlowError("Q tool model pin changed")
            allowed()
            if encode(dispatch.select(list(self.selection), actor)) != encode(rows):
                raise ToolFlowError("Q tool tool authority changed")
            if remaining <= 0:
                raise ToolFlowError("Q tool completion budget exhausted")
            exposed = mapped if turn < self.max_rounds else {}
            request = {"request_id": number, "profile": dict(profile, max_tokens=remaining),
                       "role": wire_role, "messages": messages,
                       "tools": [{"name": name, "summary": (row["symbol"] + ": " if self.system_selected else "") + row["summary"],
                                  "schema": row["input_schema"]} for name, row in exposed.items()]}
            args = (decode(encode(request)), deadline)
            if profile["stream"]:
                args += (append,)
            if trace is not None:
                trace({"event": "request", "round": turn, "tools": [
                    {"wire": name, "symbol": row["symbol"]} for name, row in exposed.items()]})
            try:
                reply = yield (provider.tool_turn, args)
            except TimeoutError:
                raise
            except (ValueError, TypeError, KeyError, OSError):
                raise ToolFlowError("Provider rejected tool turn " + str(turn)) from None
            allowed()
            fields = {"request_id", "model", "digest", "text", "call", "completion_tokens"}
            if (type(reply) is not dict or set(reply) not in (fields, fields | {"usage"})
                    or type(reply["request_id"]) is not int or reply["request_id"] != number
                    or reply["model"] != profile["model"] or reply["digest"] != profile["digest"]
                    or type(reply["completion_tokens"]) is not int
                    or not 0 <= reply["completion_tokens"] <= remaining):
                raise ToolFlowError("Q tool response correlation")
            measured = reply.get("usage")
            if "usage" in reply and (type(measured) is not dict
                    or set(measured) not in ({"prompt_eval_count", "eval_count"},
                                              {"prompt_eval_count", "eval_count", "eval_duration"})
                    or any(type(n) is not int or n < 0 for n in measured.values())
                    or measured["eval_count"] != reply["completion_tokens"]
                    or measured["prompt_eval_count"] + measured["eval_count"] > profile["num_ctx"]
                    or ("eval_duration" in measured and measured["eval_duration"] <= 0)):
                raise ToolFlowError("Invalid Q tool usage")
            remaining -= reply["completion_tokens"]
            if (yield (provider.check_pin, (dict(profile),))) is not True:
                raise ToolFlowError("Q tool model pin changed")
            allowed()
            if encode(dispatch.select(list(self.selection), actor)) != encode(rows):
                raise ToolFlowError("Q tool tool authority changed")
            call = reply["call"]
            if call is None:
                text = reply["text"]
                if (type(text) is not str or not text.strip()
                        or len(text.encode("utf-8")) > 262144
                        or ("schema" not in role and any(mark in text.lower()
                            for mark in ("<think>", "</think>")))):
                    raise ToolFlowError("Invalid Q tool result")
                if "schema" in role:
                    validate(role["schema"], decode(text))
                if usage is not None and measured is not None:
                    usage(dict(measured))
                return text
            if (reply["text"] is not None or type(call) is not dict
                    or set(call) != {"id", "name", "arguments"}
                    or type(call["id"]) is not str or not 1 <= len(call["id"]) <= 128
                    or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for c in call["id"])
                    or call["id"] in seen or type(call["name"]) is not str
                    or call["name"] not in exposed or type(call["arguments"]) is not dict):
                raise ToolFlowError("Invalid Q tool tool request")
            name, ident = call["name"], call["id"]
            row = exposed[name]
            validate(row["input_schema"], call["arguments"])
            seen.add(ident)
            allowed()
            if trace is not None:
                trace({"event": "call", "round": turn, "wire": name, "symbol": row["symbol"], "status": "start"})
            status = "error"
            try:
                result = dispatch.invoke(list(self.selection) if self.system_selected else [row["symbol"]], row["symbol"],
                                         call["arguments"], actor).require_success()
                allowed()
                status = "ok"
            finally:
                if trace is not None:
                    trace({"event": "call", "round": turn, "wire": name, "symbol": row["symbol"], "status": status})
            # Tool results are data, never CS or system instructions.
            messages.extend([{"role": "assistant", "call": call},
                             {"role": "tool", "id": ident, "content": encode(result.value)}])
            if len(encode(messages)) > 1048576:
                raise ToolFlowError("Q tool context exceeds bound")
        raise ToolFlowError("Q tool round limit")
