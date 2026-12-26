# deps: ["HC.CS"]
# libs: []
# target: MP
"""Compatibility spelling; canonical implementation belongs to cp."""
from system.library.commands.cp import bind as bind_cp


def bind(errors, state, fail):
    copy = bind_cp(errors, state, fail)
    def handle(raw, context):
        return copy(raw, context)
    return handle
