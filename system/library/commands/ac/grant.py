# deps: ["HC.CS", "AC", "IAM"]
# libs: []
# target: MP
"""Concrete AC grant command through selected management authority."""


def bind(grant_handler):
    return grant_handler(True)
