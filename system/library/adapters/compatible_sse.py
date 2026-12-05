# deps: []
# libs: ["STRUCTURED"]
# target: CP
"""Bounded strict SSE subset for plain compatible chat. UNLOCKED."""
from system.lib.structured import decode


def assemble(chunks, profile, emit, alive):
    buffer = bytearray()
    lines = []
    total = 0
    response = ""
    stream_id = None
    finished = False
    usage_seen = False
    done = False
    for chunk in chunks:
        if not alive():
            raise TimeoutError("Stream deadline")
        if type(chunk) is not bytes:
            raise ValueError("Invalid stream bytes")
        total += len(chunk)
        if total > 16777216:
            raise ValueError("Stream bound")
        buffer.extend(chunk)
        while b"\n" in buffer:
            line, _, rest = buffer.partition(b"\n")
            buffer = bytearray(rest)
            line = line.rstrip(b"\r")
            if len(line) > 1048576:
                raise ValueError("SSE line bound")
            if line.startswith(b":"):
                continue
            if line.startswith(b"data:"):
                if done:
                    raise ValueError("Data after terminal marker")
                lines.append(bytes(line[5:]).lstrip(b" "))
                if sum(map(len, lines)) > 1048576 or len(lines) > 1024:
                    raise ValueError("SSE event bound")
                continue
            if line:
                raise ValueError("Unsupported SSE field")
            if not lines:
                continue
            raw = b"\n".join(lines)
            lines = []
            if raw == b"[DONE]":
                if not finished or not usage_seen:
                    raise ValueError("Incomplete stream")
                done = True
                continue
            obj = decode(raw.decode("utf-8"), 1048576)
            if (type(obj) is not dict or "error" in obj
                    or obj.get("object") != "chat.completion.chunk"
                    or obj.get("model") != profile["model"]
                    or type(obj.get("id")) is not str or not obj["id"]
                    or len(obj["id"]) > 256):
                raise ValueError("Stream identity mismatch")
            if stream_id is None:
                stream_id = obj["id"]
            if obj["id"] != stream_id:
                raise ValueError("Stream correlation mismatch")
            choices = obj.get("choices")
            usage = obj.get("usage")
            if choices == []:
                if not finished or usage_seen or type(usage) is not dict:
                    raise ValueError("Unexpected stream usage")
                p, c = usage.get("prompt_tokens"), usage.get("completion_tokens")
                if (type(p) is not int or type(c) is not int or p < 0 or c < 0
                        or c > profile["max_tokens"] or p+c > profile["num_ctx"]):
                    raise ValueError("Reported stream budget exceeded")
                usage_seen = True
                continue
            if (finished or usage is not None or type(choices) is not list
                    or len(choices) != 1 or type(choices[0]) is not dict
                    or choices[0].get("index") != 0):
                raise ValueError("Invalid stream choice")
            choice = choices[0]
            delta = choice.get("delta")
            if (type(delta) is not dict or delta.get("role", "assistant") != "assistant"
                    or delta.get("tool_calls") or delta.get("function_call")
                    or delta.get("refusal")):
                raise ValueError("Unsupported stream delta")
            for key, kind in (("reasoning_content", "thinking"), ("content", "response")):
                value = delta.get(key)
                if value is None:
                    continue
                if type(value) is not str:
                    raise ValueError("Invalid stream fragment")
                if kind == "response":
                    response += value
                    if (len(response.encode("utf-8")) > 262144
                            or any(tag in response.lower() for tag in ("<think>", "</think>"))):
                        raise ValueError("Invalid stream response")
                if value and (kind == "response" or profile["think"] and profile["view_thinking"]):
                    emit(kind, value)
            finish = choice.get("finish_reason")
            if finish is not None:
                if finish != "stop":
                    raise ValueError("Incomplete stream finish")
                finished = True
        if len(buffer) > 1048576:
            raise ValueError("SSE buffer bound")
    if buffer or lines or not done or not response.strip():
        raise ValueError("Incomplete stream")
    if not alive():
        raise TimeoutError("Stream deadline")
    return response
