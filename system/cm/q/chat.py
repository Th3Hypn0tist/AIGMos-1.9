# deps: ["HC.CS"]
# libs: ["STRUCTURED"]
# target: CP
"""Explicit q target and completed chat history, UNLOCKED.

The selected root is provisioned by trusted composition. History lives
in STATE, not the queue or adapter. Only complete turns are committed.
No layout resolver, tool loop, stream cache or implicit history reset.
"""
from system.cm.q.profiles import _digest
from system.lib.structured import encode, decode

from system.hc.cs.parser import is_hierarchical_name


class Chat:
    def __init__(self, root, role, digest, *, prompt_selection=None, prompt_scope=None, history=None):
        if (type(root) is not str or not root.startswith("$Q")
                or not root or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_$-:." for c in root)
                or any(not p for p in root.split(":"))
                or type(role) is not str or not (role.startswith("#ROLE:")
                    or (role.startswith("#ROLES:") and role.endswith(".role"))) or not _digest(digest) or len(digest) != 64):
            raise ValueError("Invalid selected chat binding")
        self.root, self.role, self.digest = root, role, digest
        self.target = root + ":ch" if history is None else history
        if history is not None and (type(self.target) is not str or not self.target.startswith("$Q:")
                or not self.target.endswith(":ch")
                or not is_hierarchical_name(self.target[3:-3])):
            raise ValueError("Invalid chat history symbol")
        self.prompt_selection, self.prompt_scope = prompt_selection, prompt_scope

    def prompt_reference(self, value):
        if value == "":
            return value
        if type(value) is str and value == "#P:system:development":
            return value
        if type(value) is str and self.prompt_scope and value.startswith(self.prompt_scope + ":"):
            name = value[len(self.prompt_scope) + 1:]
            if is_hierarchical_name(name):
                return value
        raise ValueError("Unselected chat prompt")

    def history(self, value):
        value = decode(encode(value), 1048576)
        if type(value) is not dict or len(value) >= 128:
            raise ValueError("Chat history exceeds bound or is invalid")
        for key, row in value.items():
            if (not key.isascii() or not key.isdigit() or len(key) > 12
                    or str(int(key)) != key or int(key) < 1
                    or type(row) is not dict or set(row) != {"prompt", "response", "done"}
                    or type(row["done"]) is not int or row["done"] != 1
                    or type(row["prompt"]) is not str or not row["prompt"].strip()
                    or type(row["response"]) is not str
                    or any(mark in row["response"].lower() for mark in ("<think>", "</think>"))):
                raise ValueError("Invalid completed chat turn")
        return value

    def messages(self, history, prompt):
        if (type(prompt) is not str or not prompt.strip()
                or len(prompt.encode("utf-8")) > 262144):
            raise ValueError("Invalid chat prompt")
        messages = []
        for key in sorted(history, key=int):
            row = history[key]
            messages.extend([{"role": "user", "content": row["prompt"]},
                             {"role": "assistant", "content": row["response"]}])
        messages.append({"role": "user", "content": prompt})
        return messages

    def append(self, history, prompt, response):
        if (type(response) is not str or not response.strip()
                or len(response.encode("utf-8")) > 262144
                or any(mark in response.lower() for mark in ("<think>", "</think>"))):
            raise ValueError("Invalid chat response")
        updated = self.history(history)
        key = str(max((int(k) for k in updated), default=0) + 1)
        if len(key) > 12:
            raise ValueError("Chat key exceeds bound")
        updated[key] = {"prompt": prompt, "response": response, "done": 1}
        if len(encode(updated).encode("ascii")) > 1048576:
            raise ValueError("Chat history exceeds bound")
        return updated, key
