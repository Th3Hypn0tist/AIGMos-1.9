# deps: []
# libs: ["ERROR"]
# target: MP
"""Selected adapter factories and explicit interface profiles.

A19-058 / CLEAN-008. UNLOCKED development ABI. Trusted BOOT registers
interfaces and factories explicitly. Registration grants no resource
access and does not open storage. No scanning, import by name or fallback.
"""

from system.lib.contracts.errors import Error


_STORAGE_METHODS = ("get_entry", "set", "delete", "list_symbols")
_LIFECYCLE_METHODS = ("close",)


def _valid_name(name):
    if type(name) is not str or not name:
        return False
    if name[0] not in "abcdefghijklmnopqrstuvwxyz":
        return False
    return all(c in "abcdefghijklmnopqrstuvwxyz0123456789_" for c in name)


class AdapterRegistry:
    """Trusted factory inventory with composable interface profiles.

    Factory ABI: factory(**config) -> adapter. Every adapter implements
    close(). The default storage profile preserves get_entry(symbol)
    -> (present, value), set, delete and list_symbols. Other profiles are
    declared by trusted composition and may be combined on one factory.
    The common navigation profile requires list_entries(relative_address),
    returning immediate child segment names. An empty address denotes root.
    Navigation is explicitly selected; storage alone does not grant it.
    Interface declarations describe callable methods, not permissions.
    The mount owner manages lifetimes and verifies distinct bindings.
    """

    def __init__(self, errors):
        self._errors = errors
        self._interfaces = {"storage": _STORAGE_METHODS,
                            "navigation": ("list_entries",)}
        self._factories = {}
        self._sealed = False

    def _fail(self, code, message):
        self._errors.fail(code, message, "ADAPTER_REGISTRY")

    def _ensure_unsealed(self):
        if self._sealed:
            self._fail("ADAPTER_SEALED", "Adapter registration is closed")

    def register_interface(self, name, methods):
        """Declare a named, immutable set of required public methods."""
        self._ensure_unsealed()
        if (not _valid_name(name) or type(methods) not in (tuple, list)
                or not methods or any(not _valid_name(m) for m in methods)):
            self._fail("ADAPTER_REGISTRATION", "Invalid adapter interface")
        if len(set(methods)) != len(methods):
            self._fail("ADAPTER_REGISTRATION", "Duplicate interface method")
        if name in self._interfaces:
            self._fail("ADAPTER_DUPLICATE", "Adapter interface already registered")
        self._interfaces[name] = tuple(sorted(methods))

    def register(self, name, factory, interfaces=("storage",), binding_keys=None):
        """Bind a factory to explicit profiles and optional pre-open ownership keys.

        binding_keys(**config) is a trusted, side-effect-free factory operation.
        Its opaque keys describe physical overlap, not logical authorization.
        A factory without this operation supplies no physical alias evidence.
        """
        self._ensure_unsealed()
        if (not _valid_name(name) or not callable(factory)
                or (binding_keys is not None and not callable(binding_keys))):
            self._fail("ADAPTER_REGISTRATION", "Invalid adapter registration")
        if name in self._factories:
            self._fail("ADAPTER_DUPLICATE", "Adapter already registered")
        if (type(interfaces) not in (tuple, list) or not interfaces
                or any(not _valid_name(i) for i in interfaces)):
            self._fail("ADAPTER_REGISTRATION", "Invalid adapter interface selection")
        if len(set(interfaces)) != len(interfaces):
            self._fail("ADAPTER_REGISTRATION", "Duplicate adapter interface")
        if any(i not in self._interfaces for i in interfaces):
            self._fail("ADAPTER_INTERFACE", "Unknown adapter interface")
        self._factories[name] = (factory, tuple(sorted(interfaces)), binding_keys)

    def seal(self):
        self._sealed = True

    def names(self):
        return tuple(sorted(self._factories))

    def interface_names(self):
        return tuple(sorted(self._interfaces))

    def profile_contracts(self):
        """Detached sealed metadata for trusted build correspondence only.

        No factory loading, registration, permission, or adapter creation.
        """
        if not self._sealed:
            self._fail("ADAPTER_UNSEALED", "Adapter registration is not closed")
        return {"profiles": {name: tuple(methods) for name, methods in self._interfaces.items()},
                "lifecycle_methods": tuple(_LIFECYCLE_METHODS)}

    def interfaces(self, name):
        """Return declared profiles, not inferred methods or access rights."""
        if not _valid_name(name) or name not in self._factories:
            self._fail("ADAPTER_UNKNOWN", "Adapter is not available")
        return self._factories[name][1]

    def _required_methods(self, profiles):
        methods = set(_LIFECYCLE_METHODS)
        for profile in profiles:
            methods.update(self._interfaces[profile])
        return tuple(sorted(methods))

    def binding_keys(self, name, config):
        """Resolve selected factory ownership keys before opening any mount."""
        if not self._sealed:
            self._fail("ADAPTER_UNSEALED", "Adapter registration is not closed")
        self.interfaces(name)
        identify = self._factories[name][2]
        if identify is None:
            return ()
        try:
            keys = identify(**config)
            if (type(keys) is not tuple or not keys
                    or any(type(key) is not tuple or not key
                           or any(type(part) not in (str, int) for part in key)
                           for key in keys)
                    or len(set(keys)) != len(keys)):
                raise ValueError("Invalid binding keys")
            return keys
        except Error:
            raise
        except Exception:
            self._fail("ADAPTER_BINDING", "Adapter physical binding unavailable")

    def create_adapter(self, name, **config):
        """Create and verify a fresh adapter; no implicit mount."""
        if not self._sealed:
            self._fail("ADAPTER_UNSEALED", "Adapter registration is not closed")
        profiles = self.interfaces(name)
        factory = self._factories[name][0]
        required = self._required_methods(profiles)
        try:
            instance = factory(**config)
        except Error:
            raise
        except Exception:
            self._fail("ADAPTER_CREATE", "Adapter construction failed")
        try:
            valid = all(callable(getattr(instance, method, None))
                        for method in required)
        except Exception:
            valid = False
        if not valid:
            try:
                close = getattr(instance, "close", None)
                if callable(close):
                    close()
            except Exception:
                pass  # Preserve the primary invalid-interface failure.
            self._fail("ADAPTER_INTERFACE", "Invalid adapter interface")
        return instance
