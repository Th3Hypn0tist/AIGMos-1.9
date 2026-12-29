# deps: ["HC.CS"]
# libs: []
# target: MP
"""Inspect an exact symbol through its selected owner; typed CSo."""
from system.hc.cs.outcome import success
from system.library.commands.get import read_target, read_value, indexed_array


def bind(errors, state, expressions, ter):
    def handle(raw, context):
        address, index = read_target(errors, raw)
        if index is not None:
            return success(indexed_array(errors, state, address, index)[index])
        if address[0] in "!@%":
            if ter is None or len(address) == 1:
                errors.fail("CS_ARGUMENT", "Runtime target required", "CS.BASIC")
            return success(ter.inspect(address))
        return success(read_value(errors, state, address, expressions))
    return handle
