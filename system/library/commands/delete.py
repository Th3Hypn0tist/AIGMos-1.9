# deps: ["HC.CS"]
# libs: []
# target: MP
"""Selected delete command. Trusted binding; UNLOCKED."""
from system.hc.cs.outcome import success
from system.hc.cs.parser import parse_arguments
from system.library.commands.get import target_arguments, indexed_array, read_mutation_request


def bind(errors, state, publish, before_delete=None):
    def handle(raw, context):
        try:
            args = parse_arguments(raw, min_args=1, max_args=3)
        except ValueError:
            errors.fail("CS_ARGUMENT", "Invalid command arguments", "CS.BASIC")
        if len(args) == 2 and args[0] == "--selected":
            address, _ = read_mutation_request(errors, state, args[1], deleting=True)
            index = None
        else:
            address, index = target_arguments(errors, args)
        if index is not None:
            # Element deletion is a typed value update, not deletion of
            # the array symbol. Re-enter the existing publication owner.
            current = indexed_array(errors, state, address, index)
            publish(address, current[:index] + current[index + 1:], context)
            return success()
        if before_delete is not None:
            before_delete(address, context)
        state.delete(address)
        return success()
    return handle
