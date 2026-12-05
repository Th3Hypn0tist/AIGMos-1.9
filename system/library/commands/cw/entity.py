# deps: ["HC.CS", "DWH"]
# libs: []
# target: CP
"""Concrete CW entity command; selected capability only."""


def bind(handler):
    return handler("entity", ("expected", "address"))
