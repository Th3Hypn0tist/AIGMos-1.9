# deps: ["HC.CS", "DWH"]
# libs: []
# target: CP
"""Concrete CW revision command; selected capability only."""


def bind(handler):
    return handler("revision", ())
