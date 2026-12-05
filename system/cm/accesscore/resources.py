# deps: []
# libs: []
# target: MP
"""Selected exact resource/action declarations, UNLOCKED.

Declaration is not a grant, resolver, hierarchy or storage mount.
Only trusted composition may register; dynamic domains need their own
authoritative declaration provider. No prefix or wildcard expansion.
"""


def _id(value):
    return (type(value) is str and bool(value)
            and not any(c.isspace() or c in "\x00*" for c in value))


class ResourceRegistry:
    def __init__(self):
        self._entries = {}
        self._sealed = False

    def register(self, resource, actions):
        if (self._sealed or not _id(resource) or resource in self._entries
                or type(actions) not in (tuple, list) or not actions
                or not all(_id(action) for action in actions)
                or len(set(actions)) != len(actions)):
            raise ValueError("Invalid resource declaration")
        self._entries[resource] = tuple(actions)

    def seal(self):
        self._sealed = True

    def allows(self, resource, action):
        return (self._sealed and _id(resource) and _id(action)
                and action in self._entries.get(resource, ()))
