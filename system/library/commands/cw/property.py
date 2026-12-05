# deps: ["HC.CS", "DWH"]
# libs: []
# target: CP
"""Concrete CW property command; selected capability only."""


def bind(handler):
    return handler("property", ("expected", "address", "key"))
