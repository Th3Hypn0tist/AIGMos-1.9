# deps: []
# libs: ["ERROR"]
# target: MP
"""Selected storage adapter factories, separate from mount bindings.

A19-058 / CLEAN-008. UNLOCKED development ABI. Trusted BOOT registers
factories explicitly. Registration grants no resource access and does not
open storage. No scanning, import by name, or fallback backend.
"""

from system.lib.contracts.errors import Error


_REQUIRED_METHODS = ("get_entry", "set", "delete", "list_symbols", "close")


def _valid_name(name):
    if type(name) is not str or not name:
        return False
    if name[0] not in "abcdefghijklmnopqrstuvwxyz":
        return False
    return all(c in "abcdefghijklmnopqrstuvwxyz0123456789_" for c in name)


class AdapterRegistry:
    """Factory inventory owned by the trusted composition.

    Factory ABI: factory(**config) -> storage adapter. get_entry(symbol)
    returns (present, value), so missing differs from stored null. The
    remaining methods are set, delete, list_symbols and close. The mount
    owner manages instance lifetimes and verifies distinct bindings.
    """

    def __init__(self, errors):
        self._errors = errors
        self._factories = {}
        self._sealed = False

    def _fail(self, code, message):
        self._errors.fail(code, message, "ADAPTER_REGISTRY")

    def register(self, name, factory):
        if self._sealed:
            self._fail("ADAPTER_SEALED", "Adapter registration is closed")
        if not _valid_name(name) or not callable(factory):
            self._fail("ADAPTER_REGISTRATION", "Invalid adapter registration")
        if name in self._factories:
            self._fail("ADAPTER_DUPLICATE", "Adapter already registered")
        self._factories[name] = factory

    def seal(self):
        self._sealed = True

    def names(self):
        return tuple(sorted(self._factories))

    def create_adapter(self, name, **config):
        """Create a fresh adapter via a selected factory; no implicit mount."""
        if not self._sealed:
            self._fail("ADAPTER_UNSEALED", "Adapter registration is not closed")
        if not _valid_name(name) or name not in self._factories:
            self._fail("ADAPTER_UNKNOWN", "Adapter is not available")
        try:
            instance = self._factories[name](**config)
        except Error:
            raise
        except Exception:
            self._fail("ADAPTER_CREATE", "Adapter construction failed")
        try:
            valid = all(callable(getattr(instance, method, None))
                        for method in _REQUIRED_METHODS)
        except Exception:
            valid = False
        if not valid:
            try:
                close = getattr(instance, "close", None)
                if callable(close):
                    close()
            except Exception:
                pass  # Preserve the primary invalid-interface failure.
            self._fail("ADAPTER_INTERFACE", "Invalid storage adapter interface")
        return instance
