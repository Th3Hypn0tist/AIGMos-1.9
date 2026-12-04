# deps: []
# libs: ["ERROR"]
# target: MP
"""Cooperative round-robin scheduler. A19-068. UNLOCKED."""
from system.lib.contracts.errors import Error


class Scheduler:
    def __init__(self, steps):
        self.steps = tuple(steps)
        if not all(callable(step) for step in self.steps):
            raise ValueError("Invalid scheduler step")
        self.cursor = 0

    def step(self):
        if not self.steps:
            return
        step = self.steps[self.cursor]
        self.cursor = (self.cursor + 1) % len(self.steps)
        try:
            return step()
        except Error as error:
            return error
