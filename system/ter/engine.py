# deps: ["HC.CS"]
# libs: ["ERROR"]
# target: MP
"""Cooperative TER, once-mode development ABI. UNLOCKED."""
from system.lib.contracts.errors import Error
from system.cs.parser import parse_line


class TER:
    def __init__(self, errors, execute, event_capacity, runner_capacity, validate_command):
        self.errors = errors
        self.execute = execute
        self.validate_command = validate_command
        if any(type(n) is not int or n < 1 for n in (event_capacity, runner_capacity)):
            self.fail("TER_CONFIG")
        self.event_capacity = event_capacity
        self.runner_capacity = runner_capacity
        self.events = []
        self.runners = {}
        self.definitions = ({}, {}, {})
        self.previous = {}
        self.cursor = 0

    def fail(self, code):
        self.errors.fail(code, "TER operation rejected", "HC.TER")

    def reload(self, triggers, events, runners):
        # Candidate definitions: trigger -> (read-only predicate CS, event);
        # event -> runner; runner -> ordered CS routine.
        if any(type(x) is not dict for x in (triggers, events, runners)):
            self.fail("TER_DEFINITION")
        if any(type(k) is not str or not k for d in (triggers, events, runners) for k in d):
            self.fail("TER_DEFINITION")
        r = {}
        for name, commands in runners.items():
            if type(commands) not in (tuple, list) or not commands:
                self.fail("TER_ROUTINE")
            for command in commands:
                if self.validate_command(command, False) is not True:
                    self.fail("TER_COMMAND")
            r[name] = tuple(commands)
        e = dict(events)
        if any(type(v) is not str or v not in r for v in e.values()):
            self.fail("TER_REFERENCE")
        t = {}
        previous = {}
        for name, spec in triggers.items():
            if type(spec) not in (tuple, list) or len(spec) != 2:
                self.fail("TER_TRIGGER")
            command, event = spec
            if type(event) is not str or event not in e or self.validate_command(command, True) is not True:
                self.fail("TER_REFERENCE")
            t[name] = (command, event)
            previous[name] = self.predicate(command)
        # Keep old runner state for admitted snapshots, including removed definitions.
        for name in r:
            if name not in self.runners:
                self.runners[name] = {"started": False, "queue": [], "job": None, "index": 0}
        self.definitions = (t, e, r)
        self.previous = previous

    def predicate(self, command):
        result = self.execute(command).require_success()
        if not result.payload_present or type(result.value) is not bool:
            self.fail("TER_PREDICATE")
        return result.value

    def emit(self, name):
        _, events, routines = self.definitions
        if name not in events:
            self.fail("TER_EVENT")
        if len(self.events) >= self.event_capacity:
            self.fail("TER_EVENT_FULL")
        runner = events[name]
        self.events.append((runner, routines[runner]))

    def trigger_step(self):
        for name in sorted(self.definitions[0]):
            command, event = self.definitions[0][name]
            current = self.predicate(command)
            old = self.previous[name]
            self.previous[name] = current
            if current and not old:
                self.emit(event)

    def start(self, name):
        if name not in self.definitions[2]:
            self.fail("TER_RUNNER")
        self.runners[name]["started"] = True

    def stop(self, name, flush=False):
        if name not in self.runners:
            self.fail("TER_RUNNER")
        runner = self.runners[name]
        runner["started"] = False
        runner["job"] = None
        runner["index"] = 0
        if flush:
            runner["queue"][:] = []

    def admit(self, name, routine):
        runner = self.runners.get(name)
        if runner is None or not runner["started"]:
            self.fail("TER_STOPPED")
        if len(runner["queue"]) >= self.runner_capacity:
            self.fail("TER_RUNNER_FULL")
        runner["queue"].append(routine)

    def event_step(self):
        if self.events:
            name, routine = self.events.pop(0)
            self.admit(name, routine)

    def runner_step(self):
        names = sorted(self.runners)
        if not names:
            return
        name = names[self.cursor % len(names)]
        self.cursor = (self.cursor + 1) % len(names)
        runner = self.runners[name]
        if not runner["started"]:
            return
        if runner["job"] is None:
            if not runner["queue"]:
                return
            runner["job"] = runner["queue"].pop(0)
            runner["index"] = 0
        try:
            self.execute(runner["job"][runner["index"]]).require_success()
        except Exception:
            runner["job"] = None
            runner["index"] = 0
            raise
        if runner["job"] is not None:
            runner["index"] += 1
            if runner["index"] >= len(runner["job"]):
                runner["job"] = None
                runner["index"] = 0
