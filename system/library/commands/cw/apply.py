# deps: ["HC.CS", "DWH"]
# libs: []
# target: CP
"""Concrete CW apply command; selected capability only."""


def bind(handler):
    return handler("apply", ("expected", "request_id", "operations"))
