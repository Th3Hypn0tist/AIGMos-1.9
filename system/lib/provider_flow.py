# deps: []
# libs: []
# target: CP
"""Drive a trusted provider-operation generator synchronously.

Only the provider callable and its arguments cross the operation
boundary. The generator retains all authority and publication state.
"""
def drive(flow):
    value, error = None, None
    while True:
        try:
            fn, args = flow.send(value) if error is None else flow.throw(error)
        except StopIteration as end:
            return end.value
        value, error = None, None
        try:
            value = fn(*args)
        except Exception as exc:
            error = exc
