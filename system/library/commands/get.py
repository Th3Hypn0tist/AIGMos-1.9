# deps: ["HC.CS"]
# libs: []
# target: MP
"""Selected get command. Trusted binding; UNLOCKED."""
from system.hc.cs.outcome import success


def read_value(errors, state, address, expressions=None):
    """One exact typed read through the selected symbol owner."""
    if address.startswith("?"):
        if expressions is None:
            errors.fail("CS_UNAVAILABLE", "Expression facility not selected", "CS.BASIC")
        return expressions.evaluate(address)
    present, value = state.get_entry(address)
    if not present:
        # Only a bounded symbolic address, never arbitrary arguments or values.
        message = "State entry does not exist"
        if (len(address) <= 256 and address[:1] in ("#", "$", "&", "%", "!", "@", "|", ">")
                and all(part and all(c in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-" for c in part)
                        for part in address[1:].split(":"))):
            message += ": " + address
        errors.fail("STATE_MISSING", message, "CS.BASIC")
    return value


def bind(errors, state, one, expressions):
    def handle(raw, context):
        return success(read_value(errors, state, one(raw), expressions))
    return handle
