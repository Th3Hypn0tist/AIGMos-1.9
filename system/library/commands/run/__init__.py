# deps: ["HC.CS"]
# libs: []
# target: MP
"""Run an existing CS command or an ordered symbolic routine via TER."""


def bind(errors, state, ter):
    def handle(raw, context):
        if not raw.strip():
            errors.fail("CS_ARGUMENT", "Command or routine required", "CS.BASIC")
        return ter.run_once(raw, state.get_entry)
    return handle
