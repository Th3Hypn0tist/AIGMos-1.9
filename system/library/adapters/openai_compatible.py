# deps: []
# libs: []
# target: CP
"""Shared OpenAI-compatible Chat Completions protocol (Q-04/06/08/09).

Protocol is independent of the provider, endpoint, model, alias and AC.
Native Ollama inventory supplies local pins. Remote providers do not
invent a digest. No SDK, tool invocation, fallback or automatic retry.
Initial structured, non-streaming common subset; UNLOCKED.
"""
import http.client
import os
import ssl
import time
from urllib.parse import urlsplit
from system.lib.structured import check_schema, decode, encode, validate
from system.cm.q.profiles import _digest


class CompatibleHTTP:
    """Explicit loopback HTTP or verified HTTPS remote endpoint.

    Credentials come from a named environment binding, never profiles.
    Direct connection, fixed routes, no redirect or proxy. The installation
    selects endpoint and transport; requests cannot change them.
    """
    def __init__(self, endpoint, *, remote=False, key_env=None, clock=None):
        url = urlsplit(endpoint)
        if (type(remote) is not bool or not url.hostname or url.username
                or url.password or url.query or url.fragment or url.path != "/v1"):
            raise ValueError("Invalid compatible endpoint")
        if remote:
            if (url.scheme != "https" or not key_env or type(key_env) is not str
                    or any(c not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_" for c in key_env)):
                raise ValueError("Explicit HTTPS credential binding required")
        elif url.scheme != "http" or url.hostname != "127.0.0.1" or key_env is not None:
            raise ValueError("Local endpoint must be credential-free IPv4 loopback")
        self.remote = remote
        self._host = url.hostname
        self._port = url.port or (443 if remote else 80)
        self._key_env = key_env
        self._clock = time.monotonic if clock is None else clock

    def _remaining(self, deadline):
        remaining = deadline - self._clock()
        if remaining <= 0:
            raise TimeoutError("Compatible protocol deadline")
        return remaining

    def __call__(self, route, payload, deadline):
        return self._exchange(route, payload, deadline)

    def stream(self, payload, deadline, consume):
        return self._exchange('/v1/chat/completions', payload, deadline, consume)

    def _exchange(self, route, payload, deadline, consume=None):
        if route not in ("/v1/models", "/v1/chat/completions"):
            raise ValueError("Unsupported compatible route")
        if (route == "/v1/models") != (payload is None):
            raise ValueError("Invalid compatible operation")
        headers = {"Accept": "application/json", "Content-Type": "application/json",
                   "Connection": "close"}
        if consume is not None:
            if not callable(consume) or payload.get("stream") is not True:
                raise ValueError("Invalid stream operation")
            headers["Accept"] = "text/event-stream"
        if self.remote:
            key = os.environ.get(self._key_env)
            if not key or any(c.isspace() or ord(c) < 33 or ord(c) > 126 for c in key):
                raise ValueError("Remote credential unavailable")
            headers["Authorization"] = "Bearer " + key
        body = None if payload is None else encode(payload).encode("ascii")
        if body is not None and len(body) > 4194304:
            raise ValueError("Compatible request exceeds limit")
        timeout = self._remaining(deadline)
        conn = (http.client.HTTPSConnection(self._host, self._port, timeout=timeout,
                    context=ssl.create_default_context()) if self.remote else
                http.client.HTTPConnection(self._host, self._port, timeout=timeout))
        response = None
        try:
            conn.request("GET" if body is None else "POST", route, body=body, headers=headers)
            if conn.sock is not None:
                conn.sock.settimeout(self._remaining(deadline))
            response = conn.getresponse()
            if response.status != 200:
                raise ValueError("Compatible HTTP request rejected")
            if consume is not None:
                if response.getheader("Content-Type", "").split(";")[0].strip().lower() != "text/event-stream":
                    raise ValueError("Expected SSE response")
                def chunks():
                    total = 0
                    while True:
                        remaining = self._remaining(deadline)
                        if conn.sock is not None:
                            conn.sock.settimeout(remaining)
                        chunk = response.read1(65536)
                        if not chunk:
                            break
                        total += len(chunk)
                        if total > 16777216:
                            raise ValueError("Stream exceeds bound")
                        yield chunk
                return consume(chunks())
            raw = bytearray()
            while True:
                remaining = self._remaining(deadline)
                if conn.sock is not None:
                    conn.sock.settimeout(remaining)
                chunk = response.read1(min(65536, 16777217 - len(raw)))
                if not chunk:
                    break
                raw.extend(chunk)
                if len(raw) > 16777216:
                    raise ValueError("Compatible response exceeds limit")
            self._remaining(deadline)
            data = decode(raw.decode("utf-8"), limit=16777216)
            if type(data) is not dict or "error" in data:
                raise ValueError("Invalid compatible reply")
            return data
        finally:
            if response is not None:
                response.close()
            conn.close()


def _strict_schema(schema):
    """Reject schemas outside the selected strict wire subset, not repair."""
    check_schema(schema)
    if schema["type"] == "object":
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is not False or set(schema.get("required", [])) != set(props):
            raise ValueError("Strict object schema requires closed required properties")
        for child in props.values():
            _strict_schema(child)
    elif schema["type"] == "array":
        if "uniqueItems" in schema:
            raise ValueError("Unsupported strict wire keyword")
        _strict_schema(schema["items"])


class OpenAIChat:
    """One shared protocol implementation, selected provider binding.

    context_limits is the trusted installed/configured model context
    capacity, not a tokenizer or a per-request context setting. The
    compatible protocol cannot set num_ctx. Reasoning modes require
    explicit supported effort mapping; absent mapping supports only
    a deployment-selected non-thinking model. Never infer capabilities
    from a model name. Remote inference must be enabled per profile.
    """
    def __init__(self, provider, transport, context_limits, *, remote=False,
                 pin=None, token_field="max_tokens", reasoning=None, clock=None):
        if (type(provider) is not str or not provider or not callable(transport)
                or type(remote) is not bool or type(context_limits) is not dict
                or not context_limits
                or any(type(k) is not str or not k or type(v) is not int or v < 1
                       for k, v in context_limits.items())
                or token_field not in ("max_tokens", "max_completion_tokens")
                or (not remote and not callable(pin))
                or (pin is not None and not callable(pin))):
            raise ValueError("Invalid compatible provider binding")
        if isinstance(transport, CompatibleHTTP) and transport.remote != remote:
            raise ValueError("Transport locality mismatch")
        if reasoning is not None and (type(reasoning) is not dict
                or any(type(k) is not bool or type(v) is not str or not v
                       for k, v in reasoning.items())):
            raise ValueError("Invalid reasoning capability")
        self._provider = provider
        self._transport = transport
        self._contexts = dict(context_limits)
        self._remote = remote
        self._pin = pin
        self._token_field = token_field
        self._reasoning = None if reasoning is None else dict(reasoning)
        self._clock = time.monotonic if clock is None else clock

    def _call(self, route, payload, deadline):
        if self._clock() >= deadline:
            raise TimeoutError("Compatible protocol deadline")
        result = self._transport(route, payload, deadline)
        if self._clock() >= deadline:
            raise TimeoutError("Compatible protocol deadline")
        if type(result) is not dict or "error" in result:
            raise ValueError("Invalid compatible reply")
        return result

    def _selected(self, profile):
        return (profile.get("provider") == self._provider
                and profile.get("model") in self._contexts
                and type(profile.get("num_ctx")) is int
                and profile["num_ctx"] == self._contexts[profile["model"]]
                and (not self._remote or profile.get("remote_enabled") is True))

    def check_pin(self, profile):
        if not self._selected(profile):
            return False
        digest = profile.get("digest")
        if self._pin is not None:
            if not _digest(digest):
                return False
            return self._pin(dict(profile)) is True
        if not self._remote or digest is not None:
            return False
        # Exact remote model ID availability, not a revision/digest proof.
        try:
            data = self._call("/v1/models", None, self._clock() + 10).get("data")
            return (type(data) is list and all(type(row) is dict for row in data)
                    and sum(row.get("id") == profile["model"] for row in data) == 1)
        except (ValueError, OSError, http.client.HTTPException):
            return False

    def invoke(self, request, deadline):
        profile, role, data = request["profile"], request["role"], request["input"]
        number = request["request_id"]
        if (not self._selected(profile) or type(number) is not int or number < 1
                or profile.get("stream") is not False
                or type(profile.get("think")) is not bool
                or type(profile.get("view_thinking")) is not bool
                or type(profile.get("max_tokens")) is not int
                or not 1 <= profile["max_tokens"] <= profile["num_ctx"]
                or type(role.get("system")) is not str
                or type(data) is not dict or set(data) != {"TEXT", "DEFINITION"}
                or type(data["TEXT"]) is not str):
            raise ValueError("Unsupported compatible request")
        digest = profile.get("digest")
        if ((self._pin is not None and not _digest(digest))
                or (self._pin is None and digest is not None)):
            raise ValueError("Unsupported model pin")
        schema = role["schema"]
        _strict_schema(schema)
        # Wire-level envelope only: OpenAI strict requires object root.
        # All original typed values are recovered without coercion.
        wire = {"type": "object", "properties": {"result": schema},
                "required": ["result"], "additionalProperties": False}
        system = (role["system"] + "\nFor this transport only, place the JSON value "
                  "specified above in the sole field result of a JSON object.")
        payload = {"model": profile["model"],
                   "messages": [{"role": "system", "content": system},
                                {"role": "user", "content": encode(data)}],
                   "stream": False, self._token_field: profile["max_tokens"],
                   "response_format": {"type": "json_schema", "json_schema": {
                       "name": "qc_result", "strict": True, "schema": wire}}}
        if self._reasoning is None:
            if profile["think"]:
                raise ValueError("Reasoning not selected for this binding")
        elif profile["think"] not in self._reasoning:
            raise ValueError("Unsupported reasoning selection")
        else:
            payload["reasoning_effort"] = self._reasoning[profile["think"]]
        response = self._call("/v1/chat/completions", payload, deadline)
        choices = response.get("choices")
        if (response.get("model") != profile["model"]
                or response.get("object") != "chat.completion"
                or type(choices) is not list or len(choices) != 1
                or type(choices[0]) is not dict or choices[0].get("index") != 0
                or choices[0].get("finish_reason") != "stop"):
            raise ValueError("Incomplete or mismatched compatible response")
        message = choices[0].get("message")
        if (type(message) is not dict or message.get("role") != "assistant"
                or message.get("refusal") or message.get("tool_calls")
                or message.get("function_call") or type(message.get("content")) is not str):
            raise ValueError("Invalid structured response")
        usage = response.get("usage")
        if type(usage) is not dict:
            raise ValueError("Missing completion budget telemetry")
        prompt, completion = usage.get("prompt_tokens"), usage.get("completion_tokens")
        if (type(prompt) is not int or type(completion) is not int
                or prompt < 0 or completion < 0 or completion > profile["max_tokens"]
                or prompt + completion > profile["num_ctx"]):
            raise ValueError("Reported budget exceeded")
        value = validate(wire, decode(message["content"]))["result"]
        return {"request_id": number, "model": response["model"],
                "digest": digest, "json": encode(value)}


    def _chat_payload(self, request, streaming=False):
        profile, role, messages = request["profile"], request["role"], request["messages"]
        number = request["request_id"]
        if (not self._selected(profile) or type(number) is not int or number < 1
                or profile.get("stream") is not streaming
                or type(profile.get("think")) is not bool
                or type(profile.get("view_thinking")) is not bool
                or type(profile.get("max_tokens")) is not int
                or not 1 <= profile["max_tokens"] <= profile["num_ctx"]
                or type(role.get("system")) is not str
                or type(messages) is not list or not messages
                or len(messages) > 255 or len(messages) % 2 != 1):
            raise ValueError("Invalid compatible chat")
        for i, message in enumerate(messages):
            if (type(message) is not dict or set(message) != {"role", "content"}
                    or message["role"] != ("user" if i % 2 == 0 else "assistant")
                    or type(message["content"]) is not str):
                raise ValueError("Invalid chat message")
        digest = profile.get("digest")
        if ((self._pin is not None and not _digest(digest))
                or (self._pin is None and digest is not None)):
            raise ValueError("Unsupported model pin")
        payload = {"model": profile["model"], "stream": streaming,
                   self._token_field: profile["max_tokens"],
                   "messages": [{"role": "system", "content": role["system"]}] + messages}
        if self._reasoning is None:
            if profile["think"]:
                raise ValueError("Reasoning not selected for this binding")
        elif profile["think"] not in self._reasoning:
            raise ValueError("Unsupported reasoning selection")
        else:
            payload["reasoning_effort"] = self._reasoning[profile["think"]]
        return payload

    def chat(self, request, deadline):
        profile = request['profile']
        number, digest = request['request_id'], profile['digest']
        payload = self._chat_payload(request)
        response = self._call("/v1/chat/completions", payload, deadline)
        choices = response.get("choices")
        if (response.get("model") != profile["model"]
                or response.get("object") != "chat.completion"
                or type(choices) is not list or len(choices) != 1
                or type(choices[0]) is not dict or choices[0].get("index") != 0
                or choices[0].get("finish_reason") != "stop"):
            raise ValueError("Incomplete compatible chat")
        message = choices[0].get("message")
        if (type(message) is not dict or message.get("role") != "assistant"
                or message.get("refusal") or message.get("tool_calls")
                or message.get("function_call") or type(message.get("content")) is not str):
            raise ValueError("Invalid chat response")
        usage = response.get("usage")
        if type(usage) is not dict:
            raise ValueError("Missing completion budget telemetry")
        prompt, completion = usage.get("prompt_tokens"), usage.get("completion_tokens")
        if (type(prompt) is not int or type(completion) is not int
                or prompt < 0 or completion < 0 or completion > profile["max_tokens"]
                or prompt + completion > profile["num_ctx"]):
            raise ValueError("Reported budget exceeded")
        return {"request_id": number, "model": response["model"],
                "digest": digest, "text": message["content"]}


    def tool_turn(self, request, deadline):
        profile, role = request["profile"], request["role"]
        number = request["request_id"]
        messages, tools = request["messages"], request["tools"]
        if (not self._selected(profile) or type(number) is not int or number < 1
                or profile.get("stream") is not False
                or type(profile.get("think")) is not bool
                or type(profile.get("view_thinking")) is not bool
                or type(profile.get("max_tokens")) is not int
                or not 1 <= profile["max_tokens"] <= profile["num_ctx"]
                or type(role.get("system")) is not str
                or type(messages) is not list or not 1 <= len(messages) <= 261
                or len(messages) % 2 != 1
                or type(tools) is not list or len(tools) > 32):
            raise ValueError("Invalid compatible tool turn")
        digest = profile.get("digest")
        if ((self._pin is not None and not _digest(digest))
                or (self._pin is None and digest is not None)):
            raise ValueError("Unsupported model pin")
        names, wire_tools = set(), []
        for tool in tools:
            if (type(tool) is not dict or set(tool) != {"name", "summary", "schema"}
                    or type(tool["name"]) is not str or not tool["name"].startswith("t")
                    or not tool["name"][1:].isascii() or not tool["name"][1:].isdigit()
                    or tool["name"] in names or type(tool["summary"]) is not str):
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
        system = role["system"]
        schema = role.get("schema")
        if schema is not None:
            _strict_schema(schema)
            system += "\nFor this transport only, place the final JSON value in the sole field result."
        wire = [{"role": "system", "content": system}, first]
        seen = set()
        in_tools = False
        for i in range(1, len(messages), 2):
            assistant, result = messages[i:i+2]
            if (not in_tools and type(assistant) is dict and type(result) is dict
                    and set(assistant) == {"role", "content"} and assistant["role"] == "assistant"
                    and set(result) == {"role", "content"} and result["role"] == "user"
                    and type(assistant["content"]) is str and type(result["content"]) is str):
                wire.extend([assistant, result])
                continue
            in_tools = True
            if (type(assistant) is not dict or set(assistant) != {"role", "call"}
                    or assistant["role"] != "assistant" or type(result) is not dict
                    or set(result) != {"role", "id", "content"} or result["role"] != "tool"
                    or type(result["content"]) is not str):
                raise ValueError("Invalid tool history")
            call = assistant["call"]
            if (type(call) is not dict or set(call) != {"id", "name", "arguments"}
                    or type(call["id"]) is not str or not call["id"]
                    or call["id"] in seen or call["id"] != result["id"]
                    or type(call["name"]) is not str or type(call["arguments"]) is not dict):
                raise ValueError("Invalid tool correlation")
            seen.add(call["id"])
            wire.extend([{"role": "assistant", "content": None, "tool_calls": [
                {"id": call["id"], "type": "function", "function": {
                    "name": call["name"], "arguments": encode(call["arguments"])}}]},
                {"role": "tool", "tool_call_id": result["id"], "content": result["content"]}])
        payload = {"model": profile["model"], "stream": False,
                   self._token_field: profile["max_tokens"], "messages": wire}
        if schema is not None:
            envelope = {"type": "object", "properties": {"result": schema},
                        "required": ["result"], "additionalProperties": False}
            payload["response_format"] = {"type": "json_schema", "json_schema": {
                "name": "qc_result", "strict": True, "schema": envelope}}
        if wire_tools:
            payload["tools"] = wire_tools
        if self._reasoning is None:
            if profile["think"]:
                raise ValueError("Reasoning not selected for this binding")
        elif profile["think"] not in self._reasoning:
            raise ValueError("Unsupported reasoning selection")
        else:
            payload["reasoning_effort"] = self._reasoning[profile["think"]]
        response = self._call("/v1/chat/completions", payload, deadline)
        choices = response.get("choices")
        if (response.get("model") != profile["model"]
                or response.get("object") != "chat.completion"
                or type(choices) is not list or len(choices) != 1
                or type(choices[0]) is not dict or choices[0].get("index") != 0):
            raise ValueError("Invalid compatible tool response")
        choice = choices[0]
        message = choice.get("message")
        if (type(message) is not dict or message.get("role") != "assistant"
                or message.get("refusal") or message.get("function_call")):
            raise ValueError("Invalid tool message")
        usage = response.get("usage")
        if type(usage) is not dict:
            raise ValueError("Missing completion budget telemetry")
        prompt, completion = usage.get("prompt_tokens"), usage.get("completion_tokens")
        if (type(prompt) is not int or type(completion) is not int
                or prompt < 0 or completion < 0 or completion > profile["max_tokens"]
                or prompt + completion > profile["num_ctx"]):
            raise ValueError("Reported budget exceeded")
        call, text = None, None
        if choice.get("finish_reason") == "stop":
            if message.get("tool_calls") or type(message.get("content")) is not str:
                raise ValueError("Invalid final tool response")
            text = message["content"]
            if schema is not None:
                text = encode(validate(envelope, decode(text))["result"])
        elif choice.get("finish_reason") == "tool_calls":
            calls = message.get("tool_calls")
            if (message.get("content") not in (None, "") or type(calls) is not list
                    or len(calls) != 1 or type(calls[0]) is not dict
                    or calls[0].get("type") != "function"):
                raise ValueError("One tool call per round required")
            raw = calls[0]
            fn = raw.get("function")
            if (type(fn) is not dict or type(fn.get("name")) is not str
                    or fn["name"] not in names or type(raw.get("id")) is not str
                    or raw["id"] in seen or type(fn.get("arguments")) is not str):
                raise ValueError("Unknown tool call")
            args = decode(fn["arguments"])
            if type(args) is not dict:
                raise ValueError("Tool arguments must be object")
            call = {"id": raw["id"], "name": fn["name"], "arguments": args}
        else:
            raise ValueError("Incomplete compatible tool response")
        return {"request_id": number, "model": response["model"], "digest": digest,
                "text": text, "call": call, "completion_tokens": completion}


    def stream_chat(self, request, deadline, emit):
        from system.library.adapters.compatible_sse import assemble
        payload = self._chat_payload(request, streaming=True)
        profile = request["profile"]
        if not callable(getattr(self._transport, "stream", None)) or not callable(emit):
            raise ValueError("Streaming capability unavailable")
        payload["stream_options"] = {"include_usage": True}
        text = self._transport.stream(payload, deadline,
            lambda chunks: assemble(chunks, profile, emit,
                                    lambda: self._clock() < deadline))
        if self._clock() >= deadline:
            raise TimeoutError("Compatible stream deadline")
        return {"request_id": request["request_id"], "model": profile["model"],
                "digest": profile["digest"], "text": text}
