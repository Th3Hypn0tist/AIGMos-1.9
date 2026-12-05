# deps: ["HC.CS", "AC", "IAM"]
# libs: []
# target: MP
"""Concrete AC revoke command through selected management authority."""


def bind(grant_handler):
    return grant_handler(False)
