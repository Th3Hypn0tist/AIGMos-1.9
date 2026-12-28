# deps: ["HC.CS"]
# libs: []
# target: MP
"""Selected get command. Trusted binding; UNLOCKED."""
from system.hc.cs.outcome import success


def bind(errors, state, one, expressions):
    def handle(raw, context):
        address = one(raw)
        if address.startswith("?") and expressions is not None:
            return success(expressions.evaluate(address))
        present, value = state.get_entry(address)
        if not present:
            # Only a bounded symbolic address, never arbitrary arguments or values.
            message = "State entry does not exist"
            if (len(address) <= 256 and address[:1] in ("#", "$", "&", "%", "!", "@", "|", ">")
                    and all(part and all(c in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-" for c in part)
                            for part in address[1:].split(":"))):
                message += ": " + address
            errors.fail("STATE_MISSING", message, "CS.BASIC")
        return success(value)
    return handle
