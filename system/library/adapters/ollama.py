# deps: ["Q"]
# libs: ["STRUCTURED"]
# target: CP
"""Explicit local Ollama adapter, Q-04/08/09. UNLOCKED.

Protocol reference: KnownledgeEngine a1b0b9b588235dc1eb3963c0cb2c66f57cf749bc
adapters/ollama.py and core/model_manager.py. No dependency on KE.
No model download, fallback, tool execution within the adapter, automatic residency policy
or direct storage access. Only trusted composition holds this adapter.
"""
import http.client
import json
import time
from system.lib.structured import decode, encode
from system.cm.q.profiles import _digest
from system.cm.q.queue import alias_name


_ROUTES = {"/api/tags", "/api/ps", "/api/generate", "/api/chat", "/v1/systemone"}
_LIMIT = 16777216


def _normalized(value):
    if not _digest(value):
        return None
    return value[7:] if value.startswith("sha256:") else value


def _local(row):
    name = row.get("name") or row.get("model")
    return (type(name) is str and bool(name)
            and not any(c.isspace() or c == "\x00" for c in name)
            and not row.get("remote_host") and not row.get("remote_model")
            and not name.lower().endswith((":cloud", "-cloud"))
            and _normalized(row.get("digest")) is not None)


def _count(value):
    return value if type(value) is int and value >= 0 else None


def _text(value):
    return value if type(value) is str else None


def _rows(payload):
    if type(payload) is not dict or type(payload.get("models")) is not list:
        raise ValueError("Invalid Ollama model inventory")
    result = {}
    for row in payload["models"]:
        if type(row) is not dict:
            raise ValueError("Invalid Ollama model row")
        if not _local(row):
            continue
        name = row.get("name") or row.get("model")
        digest = _normalized(row["digest"])
        key = (name, digest)
        if key in result:
            raise ValueError("Duplicate Ollama model identity")
        details = row.get("details")
        details = details if type(details) is dict else {}
        result[key] = {
            "model": name, "digest": digest, "size_bytes": _count(row.get("size")),
            "parameter_size": _text(details.get("parameter_size")),
            "quantization": _text(details.get("quantization_level")),
            "family": _text(details.get("family")),
            "size_vram_bytes": _count(row.get("size_vram")),
            "context_length": _count(row.get("context_length")),
            "expires_at": _text(row.get("expires_at"))}
    return result


class LocalHTTP:
    """Direct IPv4 loopback only; no proxy, redirect or external endpoint."""
    def __init__(self, port=11434, clock=None):
        if type(port) is not int or not 1 <= port <= 65535:
            raise ValueError("Invalid Ollama port")
        self.port = port
        self.clock = time.monotonic if clock is None else clock

    def _remaining(self, deadline):
        remaining = deadline - self.clock()
        if remaining <= 0:
            raise TimeoutError("Ollama deadline")
        return remaining

    def __call__(self, route, payload, deadline, on_frame=None):
        if route not in _ROUTES or ((route in ("/api/tags", "/api/ps")) != (payload is None)):
            raise ValueError("Invalid Ollama operation")
        streaming = on_frame is not None
        if streaming != (route == "/api/chat" and type(payload) is dict and payload.get("stream") is True):
            raise ValueError("Invalid Ollama stream selection")
        if streaming and not callable(on_frame):
            raise ValueError("Invalid Ollama frame consumer")
        body = None if payload is None else encode(payload).encode("ascii")
        if body is not None and len(body) > 4194304:
            raise ValueError("Ollama request exceeds limit")
        conn = http.client.HTTPConnection("127.0.0.1", self.port,
                                          timeout=self._remaining(deadline))
        response = None
        try:
            conn.request("GET" if body is None else "POST", route, body=body,
                         headers={"Content-Type": "application/json",
                                  "Accept": "application/x-ndjson" if streaming else "application/json",
                                  "Connection": "close"})
            if conn.sock is not None:
                conn.sock.settimeout(self._remaining(deadline))
            response = conn.getresponse()
            if response.status != 200:
                raise ValueError("Ollama HTTP request rejected")
            raw = bytearray()
            received = 0

            def frame(line):
                if not line.strip():
                    return
                data = decode(line.decode("utf-8"), limit=_LIMIT)
                if type(data) is not dict or "error" in data:
                    raise ValueError("Invalid Ollama stream frame")
                on_frame(data)

            while True:
                remaining = self._remaining(deadline)
                if conn.sock is not None:
                    conn.sock.settimeout(remaining)
                chunk = response.read1(min(65536, _LIMIT + 1 - received))
                if not chunk:
                    break
                received += len(chunk)
                if received > _LIMIT:
                    raise ValueError("Ollama response exceeds limit")
                raw.extend(chunk)
                if streaming:
                    lines = raw.split(b"\n")
                    raw = lines.pop()
                    for line in lines:
                        frame(line)
            self._remaining(deadline)
            if streaming:
                frame(raw)
                return None
            data = decode(raw.decode("utf-8"), limit=_LIMIT)
            if type(data) is not dict or "error" in data:
                raise ValueError("Invalid Ollama reply")
            return data
        finally:
            if response is not None:
                response.close()
            conn.close()


class Ollama:
    tool_streaming = True

    def __init__(self, transport=None, *, mode="generate", port=11434,
                 inventory_timeout=10, clock=None, provider_alias="ollama"):
        if (not alias_name(provider_alias) or mode not in ("generate", "chat")
                or type(inventory_timeout) is not int or not 1 <= inventory_timeout <= 60
                or (transport is not None and not callable(transport))):
            raise ValueError("Invalid Ollama selection")
        self._clock = time.monotonic if clock is None else clock
        self._transport = LocalHTTP(port, self._clock) if transport is None else transport
        self._timeout = inventory_timeout
        self._mode = mode
        self._provider_alias = provider_alias

    def _call(self, route, payload, deadline):
        if self._clock() >= deadline:
            raise TimeoutError("Ollama deadline")
        result = self._transport(route, payload, deadline)
        if self._clock() >= deadline:
            raise TimeoutError("Ollama deadline")
        if type(result) is not dict or "error" in result:
            raise ValueError("Invalid Ollama reply")
        return result

    def installed(self):
        rows = _rows(self._call("/api/tags", None, self._clock() + self._timeout))
        # One exact installed name may not ambiguously identify two digests.
        if len({key[0] for key in rows}) != len(rows):
            raise ValueError("Ambiguous installed model")
        return rows

    def check_pin(self, profile):
        if profile.get("provider") != self._provider_alias:
            return False
        digest = _normalized(profile.get("digest"))
        if digest is None:
            return False
        try:
            return (profile.get("model"), digest) in self.installed()
        except (ValueError, OSError, http.client.HTTPException):
            return False

    def inventory(self):
        installed = self.installed()
        try:
            resident = _rows(self._call("/api/ps", None, self._clock() + self._timeout))
            available = True
        except (ValueError, OSError, http.client.HTTPException):
            resident, available = {}, False
        models = []
        for key in sorted(set(installed) | set(resident)):
            source = installed.get(key) or resident[key]
            row = {k: v for k, v in source.items()
                   if k not in ("size_vram_bytes", "context_length", "expires_at")}
            row.update({"installed": key in installed,
                        "resident": key in resident if available else None,
                        "runtime": resident.get(key)})
            models.append(row)
        total = (sum(r["size_vram_bytes"] for r in resident.values())
                 if available and all(r["size_vram_bytes"] is not None for r in resident.values())
                 else None)
        return {"models": models, "runtime_available": available,
                "installed_count": len(installed),
                "resident_count": len(resident) if available else None,
                "reported_vram_bytes": total, "mode": "read_only"}

    def invoke(self, request, deadline):
        profile = request["profile"]
        role = request["role"]
        data = request["input"]
        number = request["request_id"]
        if (type(number) is not int or number < 1
                or profile.get("provider") != self._provider_alias
                or _normalized(profile.get("digest")) != profile.get("digest")
                or profile.get("digest") is None
                or profile.get("stream") is not False
                or type(profile.get("think")) is not bool
                or type(profile.get("view_thinking")) is not bool
                or type(role.get("system")) is not str
                or type(role.get("schema")) is not dict
                or type(data) is not dict or set(data) != {"TEXT", "DEFINITION"}
                or type(data["TEXT"]) is not str):
            raise ValueError("Unsupported Ollama structured request")
        # No tool descriptors, chat history or untrusted system messages.
        prompt = encode(data)
        payload = {"model": profile["model"], "stream": False,
                   "think": profile["think"], "format": role["schema"],
                   "options": {"num_ctx": profile["num_ctx"],
                               "num_predict": profile["max_tokens"]}}
        payload["options"].update({key: profile[key] for key in ("temperature", "top_p", "presence_penalty") if key in profile})
        if self._mode == "generate":
            payload.update({"system": role["system"], "prompt": prompt})
        else:
            payload["messages"] = [{"role": "system", "content": role["system"]},
                                   {"role": "user", "content": prompt}]
        response = self._call("/api/" + self._mode, payload, deadline)
        if (response.get("model") != profile["model"] or response.get("done") is not True
                or response.get("done_reason") not in (None, "stop")):
            raise ValueError("Incomplete or mismatched Ollama response")
        if self._mode == "generate":
            raw = response.get("response")
        else:
            message = response.get("message")
            if (type(message) is not dict or message.get("role") != "assistant"
                    or message.get("tool_calls")):
                raise ValueError("Invalid structured chat response")
            raw = message.get("content")
        if type(raw) is not str or len(raw.encode("utf-8")) > 4194304:
            raise ValueError("Invalid Ollama output")
        # Correlation is local to this synchronous call, not a wire-level
        # Ollama request ID. Digest is the selected pin, checked by Worker
        # against installed inventory before/after this call.
        # Reasoning/metadata never enter the canonical result.
        return {"request_id": number, "model": response["model"],
                "digest": profile["digest"], "json": raw}

    def _chat_payload(self, request, streaming):
        """One shared admission and wire payload for plain Q chat."""
        profile, role = request["profile"], request["role"]
        number, messages = request["request_id"], request["messages"]
        if (type(number) is not int or number < 1
                or profile.get("provider") != self._provider_alias
                or _normalized(profile.get("digest")) != profile.get("digest")
                or profile.get("digest") is None
                or profile.get("stream") is not streaming
                or type(profile.get("think")) is not bool
                or type(profile.get("view_thinking")) is not bool
                or type(role.get("system")) is not str
                or type(messages) is not list or not 1 <= len(messages) <= 257
                or len(messages) % 2 != 1):
            raise ValueError("Invalid Ollama chat request")
        for index, message in enumerate(messages):
            if (type(message) is not dict or set(message) != {"role", "content"}
                    or message["role"] != ("user" if index % 2 == 0 else "assistant")
                    or type(message["content"]) is not str):
                raise ValueError("Invalid chat message")
        payload = {"model":profile["model"],"stream":streaming,"think":profile["think"],
                   "messages":[{"role":"system","content":role["system"]}]+messages,
                   "options":{"num_ctx":profile["num_ctx"],"num_predict":profile["max_tokens"]}}
        payload["options"]["presence_penalty"] = profile.get("presence_penalty", 0)
        payload["options"].update({key: profile[key] for key in ("temperature", "top_p") if key in profile})
        return payload

    def _chat_result(self, request, response):
        profile, number = request["profile"], request["request_id"]
        message = response.get("message")
        if (response.get("model") != profile["model"] or response.get("done") is not True
                or response.get("done_reason") not in (None,"stop")
                or type(message) is not dict or message.get("role") != "assistant"
                or message.get("tool_calls") or type(message.get("content")) is not str
                or len(message["content"].encode("utf-8")) > 262144):
            raise ValueError("Invalid Ollama chat response")
        # If native telemetry is supplied, reject incompatible budgets.
        for key in ("prompt_eval_count", "eval_count"):
            if key in response and (type(response[key]) is not int or response[key] < 0):
                raise ValueError("Invalid Ollama chat telemetry")
        if ("eval_count" in response and response["eval_count"] > profile["max_tokens"]
                or "eval_count" in response and "prompt_eval_count" in response
                and response["eval_count"] + response["prompt_eval_count"] > profile["num_ctx"]):
            raise ValueError("Ollama chat budget exceeded")
        result = {"request_id":number,"model":response["model"],"digest":profile["digest"],
                  "text":message["content"]}
        if "prompt_eval_count" in response and "eval_count" in response:
            result["usage"] = {key: response[key] for key in ("prompt_eval_count", "eval_count")}
            duration = response.get("eval_duration")
            if type(duration) is int and duration > 0:
                result["usage"]["eval_duration"] = duration
        return result

    def chat(self, request, deadline):
        """Plain Q chat over the pinned local transport; no tool calls."""
        payload = self._chat_payload(request, False)
        return self._chat_result(request, self._call("/api/chat", payload, deadline))

    def stream_chat(self, request, deadline, append):
        """Consume actual Ollama NDJSON fragments, never synthesize thinking."""
        payload = self._chat_payload(request, True)
        return self._chat_result(request, self._stream_reply(payload, deadline, append, tools=False))

    def _stream_reply(self, payload, deadline, append, *, tools):
        if not callable(append) or self._clock() >= deadline:
            raise ValueError("Invalid Ollama stream admission")
        parts, calls, final = [], [], None
        sizes = {"response": 0, "thinking": 0}

        def consume(frame):
            nonlocal final
            if (self._clock() >= deadline or final is not None or type(frame) is not dict
                    or "error" in frame or frame.get("model") != payload["model"]
                    or type(frame.get("done")) is not bool):
                raise ValueError("Invalid Ollama stream frame")
            message = frame.get("message")
            if message is None and frame["done"]:
                message = {"role": "assistant", "content": ""}
            if type(message) is not dict or message.get("role") != "assistant":
                raise ValueError("Invalid Ollama stream message")
            offered = message.get("tool_calls", [])
            if offered:
                if not tools or type(offered) is not list or len(offered) != 1 or calls:
                    raise ValueError("One complete tool call per stream round required")
                calls.extend(offered)
            elif offered not in (None, []):
                raise ValueError("Invalid Ollama stream tool calls")
            for key, kind in (("thinking", "thinking"), ("content", "response")):
                fragment = message.get(key, "")
                if type(fragment) is not str:
                    raise ValueError("Invalid Ollama stream fragment")
                if not fragment:
                    continue
                sizes[kind] += len(fragment.encode("utf-8"))
                if sizes[kind] > 262144:
                    raise ValueError("Ollama stream exceeds bound")
                if kind == "response":
                    parts.append(fragment)
                append(kind, fragment)
            if frame["done"]:
                message = {"role": "assistant", "content": "".join(parts)}
                if calls:
                    message["tool_calls"] = calls
                final = dict(frame, message=message)

        self._transport("/api/chat", payload, deadline, consume)
        if self._clock() >= deadline or final is None:
            raise ValueError("Incomplete Ollama stream")
        return final

    def tool_turn(self, request, deadline, append=None):
        """One native /api/chat turn; only the shared ToolTask executes calls."""
        from system.lib.structured import check_schema
        profile, role = request["profile"], request["role"]
        number, messages, tools = request["request_id"], request["messages"], request["tools"]
        digest = profile.get("digest")
        if (type(number) is not int or number < 1
                or profile.get("provider") != self._provider_alias
                or digest is None or _normalized(digest) != digest
                or type(profile.get("stream")) is not bool
                or profile["stream"] != callable(append)
                or type(profile.get("think")) is not bool
                or type(profile.get("view_thinking")) is not bool
                or type(role.get("system")) is not str
                or type(profile.get("max_tokens")) is not int
                or not 1 <= profile["max_tokens"] <= profile["num_ctx"]
                or type(messages) is not list or not 1 <= len(messages) <= 261
                or len(messages) % 2 != 1
                or type(tools) is not list or len(tools) > 32):
            raise ValueError("Invalid Ollama tool turn")

        def name_valid(name):
            return (type(name) is str and name.startswith("t")
                    and name[1:].isascii() and name[1:].isdigit()
                    and len(name) <= 3)

        names, wire_tools = set(), []
        for tool in tools:
            if (type(tool) is not dict or set(tool) != {"name", "summary", "schema"}
                    or not name_valid(tool["name"]) or tool["name"] in names
                    or type(tool["summary"]) is not str):
                raise ValueError("Invalid tool descriptor")
            check_schema(tool["schema"])
            names.add(tool["name"])
            wire_tools.append({"type": "function", "function": {
                "name": tool["name"], "description": tool["summary"],
                "parameters": tool["schema"]}})
        first = messages[0]
        if (type(first) is not dict or set(first) != {"role", "content"}
                or first["role"] != "user" or type(first["content"]) is not str):
            raise ValueError("Invalid tool prompt")
        wire = [{"role": "system", "content": role["system"]}, first]
        seen = set()
        for i in range(1, len(messages), 2):
            assistant, result = messages[i:i+2]
            if (not seen and type(assistant) is dict and type(result) is dict
                    and set(assistant) == {"role", "content"} and assistant["role"] == "assistant"
                    and set(result) == {"role", "content"} and result["role"] == "user"
                    and type(assistant["content"]) is str and type(result["content"]) is str):
                wire.extend([assistant, result])
                continue
            if (type(assistant) is not dict or set(assistant) != {"role", "call"}
                    or assistant["role"] != "assistant" or type(result) is not dict
                    or set(result) != {"role", "id", "content"} or result["role"] != "tool"
                    or type(result["content"]) is not str):
                raise ValueError("Invalid tool history")
            call = assistant["call"]
            if (type(call) is not dict or set(call) != {"id", "name", "arguments"}
                    or type(call["id"]) is not str or not call["id"]
                    or call["id"] in seen or call["id"] != result["id"]
                    or not name_valid(call["name"]) or type(call["arguments"]) is not dict):
                raise ValueError("Invalid tool correlation")
            seen.add(call["id"])
            wire.extend([{"role": "assistant", "content": "", "tool_calls": [
                {"type": "function", "function": {"index": 0, "name": call["name"],
                                                   "arguments": call["arguments"]}}]},
                {"role": "tool", "tool_name": call["name"], "content": result["content"]}])
        payload = {"model": profile["model"], "stream": profile["stream"], "think": profile["think"],
                   "messages": wire, "options": {"num_ctx": profile["num_ctx"],
                   "num_predict": profile["max_tokens"],
                   "presence_penalty": profile.get("presence_penalty", 0)}}
        payload["options"].update({key: profile[key] for key in ("temperature", "top_p") if key in profile})
        if wire_tools:
            payload["tools"] = wire_tools
        elif "schema" in role:
            check_schema(role["schema"])
            payload["format"] = role["schema"]
        response = (self._stream_reply(payload, deadline, append, tools=True) if profile["stream"]
                    else self._call("/api/chat", payload, deadline))
        message = response.get("message")
        prompt, completion = response.get("prompt_eval_count"), response.get("eval_count")
        if (response.get("model") != profile["model"] or response.get("done") is not True
                or response.get("done_reason") not in (None, "stop", "tool_calls")
                or type(message) is not dict or message.get("role") != "assistant"
                or type(prompt) is not int or prompt < 0
                or type(completion) is not int or not 0 <= completion <= profile["max_tokens"]
                or prompt + completion > profile["num_ctx"]):
            raise ValueError("Invalid Ollama tool response")
        calls, content = message.get("tool_calls", []), message.get("content")
        call, text = None, None
        if calls:
            if (type(calls) is not list or len(calls) != 1 or type(calls[0]) is not dict
                    or calls[0].get("type", "function") != "function" or content not in (None, "")):
                raise ValueError("One tool call per round required")
            function = calls[0].get("function")
            if (type(function) is not dict or not name_valid(function.get("name"))
                    or function["name"] not in names or type(function.get("arguments")) is not dict):
                raise ValueError("Unselected Ollama tool")
            # Native calls lack an ID; correlate deterministically to this request and turn.
            ident = "ollama_" + str(number) + "_" + str(len(seen))
            if ident in seen:
                raise ValueError("Duplicate tool call")
            call = {"id": ident, "name": function["name"], "arguments": function["arguments"]}
        else:
            if (calls not in (None, []) or response.get("done_reason") == "tool_calls"
                    or type(content) is not str or len(content.encode("utf-8")) > 262144):
                raise ValueError("Invalid final tool response")
            text = content
        usage = {"prompt_eval_count": prompt, "eval_count": completion}
        duration = response.get("eval_duration")
        if type(duration) is int and duration > 0:
            usage["eval_duration"] = duration
        return {"request_id": number, "model": response["model"], "digest": digest,
                "text": text, "call": call, "completion_tokens": completion, "usage": usage}
