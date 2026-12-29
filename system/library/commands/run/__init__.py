# deps: ["HC.CS"]
# libs: []
# target: MP
"""Run an existing CS command or an ordered symbolic routine via TER."""


def bind(errors, state, ter):
    def handle(raw, context):
        if not raw.strip():
            errors.fail("CS_ARGUMENT", "Command or routine required", "CS.BASIC")
        target = raw.strip()
        if target.startswith("#R:") and not any(c.isspace() for c in target):
            errors.fail("CS_ARGUMENT", "Load a library routine into & using cp before run", "CS.BASIC")
        return ter.run_once(raw, state.get_entry)
    return handle
