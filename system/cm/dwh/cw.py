# deps: []
# libs: ["ERROR", "MOUNT_REGISTRY"]
# target: CP
"""Scoped CW operations at the selected DWH/CS boundary. UNLOCKED.

The declaration provider owns exact canonical resource identity and
structural admissibility. It must explicitly admit full entity reads,
model-wide revision/list disclosure, and each concrete mutation including
its indirect effects. A property read is not permission to read an entity.
The batch validator is a separate trusted semantic/evidence authority,
not a replacement for AccessCore or cw.apply's atomic revision check.
"""
import json
from system.library.adapters.psql_cw import batch, integer, string


CW_INTERFACE = ("revision", "entity", "property", "list", "apply")


class CWAccess:
    def __init__(self, mounts, mount, declare, authorize, restricted, errors,
                 validate_batch=None):
        if (type(mount) is not str or not mount.startswith("#")
                or not all(callable(fn) for fn in (declare, authorize, restricted))
                or (validate_batch is not None and not callable(validate_batch))):
            raise ValueError("Invalid CW access composition")
        self._mounts = mounts
        self._mount = mount
        self._declare = declare
        self._authorize = authorize
        self._restricted = restricted
        self._errors = errors
        self._validate = validate_batch

    def _fail(self, code):
        self._errors.fail(code, "CW operation rejected", "DWH")

    def _adapter(self):
        mount, adapter, key = self._mounts.resolve_typed(self._mount, "cw", "psql_cw")
        if mount != self._mount or key != "":
            self._fail("DWH_DENIED")
        return adapter

    def _require(self, adapter, action, operation, address=None, prop=None):
        try:
            resource = self._declare(self._mount, adapter.database, adapter.model_id,
                                     operation, address, prop)
            admissible = (type(resource) is str and bool(resource)
                          and not any(c.isspace() or c in "\x00*" for c in resource))
        except Exception:
            admissible = False
        if not admissible:
            self._fail("DWH_DENIED")
        try:
            allowed = self._authorize(action, resource) is True
        except Exception:
            allowed = False
        if not allowed:
            self._fail("AC_DENIED")

    def revision(self):
        adapter = self._adapter()
        self._require(adapter, "read", "revision")
        return adapter.revision()

    def entity(self, expected, address):
        integer(expected)
        string(address)
        adapter = self._adapter()
        self._require(adapter, "read", "entity", address)
        return adapter.entity(expected, address)

    def property(self, expected, address, key):
        integer(expected)
        string(address)
        string(key)
        adapter = self._adapter()
        self._require(adapter, "read", "property", address, key)
        return adapter.property(expected, address, key)

    def list(self, expected, after=None, limit=100):
        integer(expected)
        integer(limit, 1, 1000)
        if after is not None:
            string(after)
        adapter = self._adapter()
        # Explicit model-wide address enumeration right. The provider
        # must not grant this to a partially visible model.
        self._require(adapter, "read", "list")
        return adapter.list(expected, after, limit)

    def apply(self, expected, request_id, operations):
        if self._restricted() is not False:
            self._fail("CS_EFFECT")
        if self._validate is None:
            self._fail("DWH_DENIED")
        integer(expected)
        string(request_id, 128)
        encoded = batch(operations)
        adapter = self._adapter()
        for op in json.loads(encoded):
            action = op["op"]
            prop = (op["data"]["id"] if action == "property.set"
                    else op.get("property_id"))
            self._require(adapter, "write", action, op["address"], prop)
        try:
            valid = self._validate(self._mount, adapter.database, adapter.model_id,
                                   expected, request_id, json.loads(encoded)) is True
        except Exception:
            valid = False
        if not valid:
            self._fail("DWH_DENIED")
        # No mutation of the checked request by a validation callback.
        return adapter.apply(expected, request_id, json.loads(encoded))
