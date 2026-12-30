# deps: ["HC.CS"]
# libs: []
# target: MP
"""Selected get command. Trusted binding; UNLOCKED."""
from system.hc.cs.outcome import success
from system.hc.cs.parser import parse_arguments, is_symbol_reference, mutation_request, snapshot_matches, editor_reference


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


def read_snapshot(errors, state, address):
    if not editor_reference(address):
        errors.fail("CS_ARGUMENT", "Invalid snapshot symbol", "CS.BASIC")
    present, value = state.get_entry(address)
    return {"present": present, "expected": value}


def read_mutation_request(errors, state, source, deleting=False):
    if not is_symbol_reference(source, "$#&"):
        errors.fail("CS_ARGUMENT", "Invalid mutation input symbol", "CS.BASIC")
    request = read_value(errors, state, source)
    try:
        target, value = mutation_request(request, deleting)
    except ValueError:
        errors.fail("CS_ARGUMENT", "Invalid selected mutation request", "CS.BASIC")
    current = read_snapshot(errors, state, target)
    if not snapshot_matches(request["present"], request["expected"], current["present"], current["expected"]):
        errors.fail("STATE_CHANGED", "Selected symbol changed", "CS.BASIC")
    return target, value


def array_index(errors, address, token):
    """One explicit zero-based selector, never part of a symbol address."""
    if (not is_symbol_reference(address, "&") or type(token) is not str
            or not 1 <= len(token) <= 10
            or any(c not in "0123456789" for c in token)
            or (len(token) > 1 and token[0] == "0")):
        errors.fail("CS_ARGUMENT", "Invalid ordered array index", "CS.BASIC")
    return int(token)


def read_target(errors, raw):
    try:
        args = parse_arguments(raw, min_args=1, max_args=3)
    except ValueError:
        errors.fail("CS_ARGUMENT", "Invalid command arguments", "CS.BASIC")
    return target_arguments(errors, args)


def target_arguments(errors, args):
    if len(args) == 1 and args[0]:
        return args[0], None
    if len(args) == 3 and args[1] == "--index":
        return args[0], array_index(errors, args[0], args[2])
    errors.fail("CS_ARGUMENT", "Invalid command arguments", "CS.BASIC")


def indexed_array(errors, state, address, index):
    value = read_value(errors, state, address)
    if type(value) is not list:
        errors.fail("STATE_LIST", "Ordered list required", "CS.BASIC")
    if not 0 <= index < len(value):
        errors.fail("STATE_INDEX", "Ordered array index out of range", "CS.BASIC")
    return value


def bind(errors, state, expressions):
    def handle(raw, context):
        try:
            args = parse_arguments(raw, min_args=1, max_args=3)
        except ValueError:
            errors.fail("CS_ARGUMENT", "Invalid command arguments", "CS.BASIC")
        if len(args) == 2 and args[1] == "--snapshot":
            return success(read_snapshot(errors, state, args[0]))
        address, index = target_arguments(errors, args)
        if index is None:
            return success(read_value(errors, state, address, expressions))
        return success(indexed_array(errors, state, address, index)[index])
    return handle
