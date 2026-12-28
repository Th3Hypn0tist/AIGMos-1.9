# deps: []
# libs: []
# target: CP
"""Bounded transient stream mailbox; no actor, CS, STATE or persistence."""
from threading import Lock


class Live:
    def __init__(self, view_thinking):
        self._lock = Lock()
        self._view = view_thinking is True
        self._response = ""
        self._thinking = ""
        self._closed = False
        self._tools = []

    def append(self, kind, text):
        if kind not in ("response", "thinking") or type(text) is not str:
            raise ValueError("Invalid live fragment")
        with self._lock:
            if self._closed:
                raise ValueError("Live stream closed")
            if kind == "thinking" and not self._view:
                return
            field = "_response" if kind == "response" else "_thinking"
            old = getattr(self, field)
            if len(old) + len(text) > 262144:
                raise ValueError("Live stream exceeds bound")
            value = old + text
            if len(value.encode("utf-8")) > 262144:
                raise ValueError("Live stream exceeds bound")
            if kind == "response" and any(tag in value.lower() for tag in ("<think>", "</think>")):
                raise ValueError("Mixed reasoning and response")
            setattr(self, field, value)

    def trace_tools(self, event):
        # Trusted ToolTask supplies only wire-name/ref/status metadata, never
        # model arguments, tool results, credentials or inferred capability.
        with self._lock:
            if self._closed:
                raise ValueError("Live stream closed")
            if len(self._tools) >= 16:
                raise ValueError("Tool trace exceeds bound")
            self._tools.append(dict(event))

    def snapshot(self):
        with self._lock:
            if self._closed:
                raise ValueError("Live stream closed")
            result = {"response": self._response, "thinking": self._thinking}
            if self._tools:
                result["tools"] = list(self._tools)
            return result

    def close(self):
        with self._lock:
            self._closed = True
            self._response = self._thinking = ""
            self._tools.clear()
