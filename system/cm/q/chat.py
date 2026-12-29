# deps: ["HC.CS"]
# libs: ["STRUCTURED", "SYMBOL_SYNTAX"]
# target: CP
"""Explicit q target and completed chat history, UNLOCKED.

The selected root is provisioned by trusted composition. History lives
in STATE, not the queue or adapter. Only complete turns are committed.
No layout resolver, tool loop, stream cache or implicit history reset.
"""
from system.cm.q.profiles import _digest
from system.cm.q.queue import alias_name
from system.lib.structured import encode, decode

from system.hc.cs.parser import is_hierarchical_name
from system.lib.contracts.symbol_syntax import SYSTEM_PROMPT_ROOTS, prompt_collection, system_prompt_reference

def bot_identity(value):
    return (alias_name(value) and len(value) <= 64
            and value.casefold() not in ("system", "q", "sm"))

def bot_root(value):
    """Exact BOT root; IAM qualification is address identity, not a grant."""
    if type(value) is not str or not value.startswith("#BOT."):
        return False
    parts = value[5:].split(".")
    return (len(parts) in (1, 2) and bot_identity(parts[-1])
            and all(alias_name(part) and len(part) <= 64 for part in parts))


class Chat:
    def __init__(self, root, role, digest, *, prompt_selection=None, prompt_scope=None, history=None, system_prompts=(), collection=None):
        bot = bot_root(root)
        legacy = (type(root) is str and root.startswith("$Q")
                  and all(c in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_$-:." for c in root)
                  and all(root.split(":")))
        if (not (bot or legacy)
                or type(role) is not str or not (role.startswith("#ROLE:")
                    or (role.startswith("#ROLES:") and role.endswith(".role"))) or not _digest(digest) or len(digest) != 64):
            raise ValueError("Invalid selected chat binding")
        self.root, self.role, self.digest = root, role, digest
        self.own_target = root + (":chat" if bot else ":ch")
        self.target = self.own_target if history is None else history
        valid_history = (type(self.target) is str and
                         (self.target.endswith(":chat")
                          and bot_root(self.target[:-5]) if bot else
                          self.target.startswith("$Q:") and self.target.endswith(":ch")
                          and is_hierarchical_name(self.target[3:-3])))
        if history is not None and not valid_history:
            raise ValueError("Invalid chat history symbol")
        self.prompt_selection, self.prompt_scope = prompt_selection, prompt_scope
        self.prompt_collection = None if collection is None else prompt_collection(collection)
        if (type(system_prompts) not in (tuple, list) or len(system_prompts) > 16
                or any(type(ref) is not str or not ref.startswith("#P:system:")
                       or not is_hierarchical_name(ref[len("#P:system:"):]) for ref in system_prompts)
                or len(set(system_prompts)) != len(system_prompts)):
            raise ValueError("Invalid selected system prompts")
        self.system_prompts = tuple(system_prompts)

    def prompt_reference(self, value):
        if bot_root(self.root):
            return system_prompt_reference(value, self.prompt_collection)
        if value == "":
            return value
        if type(value) is str and value == "#P:system:development":
            return value
        if type(value) is str and self.prompt_scope and value.startswith(self.prompt_scope + ":"):
            name = value[len(self.prompt_scope) + 1:]
            if is_hierarchical_name(name):
                return value
        raise ValueError("Unselected chat prompt")

    @staticmethod
    def history(value):
        value = decode(encode(value), 1048576)
        if type(value) is not dict or len(value) >= 128:
            raise ValueError("Chat history exceeds bound or is invalid")
        for key, row in value.items():
            if (not key.isascii() or not key.isdigit() or len(key) > 12
                    or str(int(key)) != key or int(key) < 1
                    or type(row) is not dict or not {"prompt", "response", "done"}.issubset(row)
                    or not set(row).issubset({"prompt", "response", "done", "timestamp", "debug"})
                    or type(row["done"]) is not int or row["done"] != 1
                    or type(row["prompt"]) is not str or not row["prompt"].strip()
                    or type(row["response"]) is not str
                    or any(mark in row["response"].lower() for mark in ("<think>", "</think>"))):
                raise ValueError("Invalid completed chat turn")
            if "timestamp" in row and (type(row["timestamp"]) is not int or row["timestamp"] < 0):
                raise ValueError("Invalid turn timestamp")
            if "debug" in row:
                Chat._debug(row["debug"])
        return value

    @staticmethod
    def _debug(debug):
        if (type(debug) is not dict or set(debug) != {"streams", "omitted"}
                or type(debug["omitted"]) is not int or debug["omitted"] < 0
                or type(debug["streams"]) is not list or len(debug["streams"]) > 32):
            raise ValueError("Invalid chat debug metadata")
        for stage in debug["streams"]:
            if (type(stage) is not dict or set(stage) not in (
                    {"kind", "command", "status", "thinking", "response"},
                    {"kind", "command", "status", "thinking", "response", "tools"})
                    or stage["kind"] not in ("q", "qc")
                    or stage["status"] not in ("ok", "error", "cancelled", "timeout", "rejected")
                    or any(type(stage[key]) is not str or len(stage[key].encode("utf-8")) > 262144
                           for key in ("command", "thinking", "response"))
                    or (stage["kind"] == "q" and stage["response"])):
                raise ValueError("Invalid chat debug stream")
            tools = stage.get("tools", [])
            if type(tools) is not list or len(tools) > 16:
                raise ValueError("Invalid tool trace")
            for event in tools:
                if type(event) is not dict or type(event.get("round")) is not int or not 0 <= event["round"] <= 3:
                    raise ValueError("Invalid tool trace event")
                if event.get("event") == "request":
                    if (set(event) != {"event", "round", "tools"} or type(event["tools"]) is not list
                            or len(event["tools"]) > 32 or any(type(tool) is not dict
                                or set(tool) != {"wire", "symbol"}
                                or any(type(v) is not str or len(v) > 512 for v in tool.values())
                                for tool in event["tools"])):
                        raise ValueError("Invalid tool trace request")
                elif (event.get("event") != "call"
                      or set(event) != {"event", "round", "wire", "symbol", "status"}
                      or event["status"] not in ("start", "ok", "error")
                      or any(type(event[key]) is not str or len(event[key]) > 512 for key in ("wire", "symbol"))):
                    raise ValueError("Invalid tool trace call")
        return debug

    def messages(self, history, prompt):
        if (type(prompt) is not str or not prompt.strip()
                or len(prompt.encode("utf-8")) > 262144):
            raise ValueError("Invalid chat prompt")
        if bot_root(self.root) and history:
            # One compact model-facing text projection, with the system/role
            # prompt still admitted separately by the worker. Metadata is never
            # interpreted, and timestamps are not invented for existing turns.
            lines = []
            for key in sorted(history, key=int):
                row = history[key]
                stamp = str(row["timestamp"]) + " " if "timestamp" in row else ""
                lines.append(stamp + ">Q< " + row["prompt"] + " >A< " + row["response"])
            lines.append(">Q< " + prompt)
            return [{"role": "user", "content": "\n".join(lines)}]
        messages = []
        for key in sorted(history, key=int):
            row = history[key]
            messages.extend([{"role": "user", "content": row["prompt"]},
                             {"role": "assistant", "content": row["response"]}])
        messages.append({"role": "user", "content": prompt})
        return messages

    def append(self, history, prompt, response, *, timestamp=None, debug=None):
        if (type(response) is not str or not response.strip()
                or len(response.encode("utf-8")) > 262144
                or any(mark in response.lower() for mark in ("<think>", "</think>"))):
            raise ValueError("Invalid chat response")
        updated = self.history(history)
        key = str(max((int(k) for k in updated), default=0) + 1)
        if len(key) > 12:
            raise ValueError("Chat key exceeds bound")
        row = updated[key] = {"prompt": prompt, "response": response, "done": 1}
        if timestamp is not None:
            if type(timestamp) is not int or timestamp < 0:
                raise ValueError("Invalid turn timestamp")
            row["timestamp"] = timestamp
        if debug is not None:
            self._debug(debug)
            # Preserve the existing history bound and every previous turn.
            # Omit whole excess debug stages explicitly, not partial strings.
            row["debug"] = {"streams": [], "omitted": debug["omitted"] + len(debug["streams"])}
            for stage in debug["streams"]:
                row["debug"]["streams"].append(stage)
                row["debug"]["omitted"] -= 1
                if len(encode(updated).encode("ascii")) > 1048576:
                    row["debug"]["streams"].pop()
                    row["debug"]["omitted"] += 1
        if len(encode(updated).encode("ascii")) > 1048576:
            raise ValueError("Chat history exceeds bound")
        return updated, key
