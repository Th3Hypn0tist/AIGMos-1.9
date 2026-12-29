# deps: ["HC.CS"]
# libs: []
# target: MP
"""Selected delete command. Trusted binding; UNLOCKED."""
from system.hc.cs.outcome import success
from system.library.commands.get import read_target, indexed_array


def bind(errors, state, publish, before_delete=None):
    def handle(raw, context):
        address, index = read_target(errors, raw)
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
