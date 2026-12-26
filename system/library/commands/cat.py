# deps: ["HC.CS"]
# libs: []
# target: MP
"""Inspect an exact symbol through its selected owner; typed CSo."""
from system.hc.cs.outcome import success
from system.library.commands.get import bind as bind_get


def bind(errors, state, one, expressions, ter):
    read = bind_get(errors, state, one, expressions)

    def handle(raw, context):
        address = one(raw)
        if address[0] in "!@%":
            if ter is None or len(address) == 1:
                errors.fail("CS_ARGUMENT", "Runtime target required", "CS.BASIC")
            return success(ter.inspect(address))
        return read(raw, context)
    return handle
