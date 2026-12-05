# deps: ["HC.CS", "DWH"]
# libs: []
# target: CP
"""Concrete CW list command; selected capability only."""


def bind(handler):
    return handler("list", ("expected",), ("after", "limit"))
