# deps: []
# libs: ["ERROR", "LOGGING"]
# target: MP
"""HC.CS synchronous execution path. A19-011 / CSO-04/05.

UNLOCKED local non-AC development composition. No transport or STATE
access in this stage. Handler ABI: handler(raw_arguments, safe_context)
returns Outcome. Only the dispatcher projects CSo.
"""

from system.hc.cs.parser import parse_line
from system.hc.cs.outcome import Outcome, failure
from system.lib.contracts.errors import Error
from system.lib.contracts.logging import LogSystem


class Dispatcher:
    def __init__(self, registry, errors, logging):
        if not isinstance(logging, LogSystem):
            errors.fail("CS_CONFIG", "Invalid Logging service", "HC.CS")
        self._registry = registry
        self._errors = errors
        self._logging = logging
        self._counter = 0
        self._restriction_depth = 0

    def restricted(self):
        return self._restriction_depth > 0

    def execute_restricted(self, line):
        """Generic synchronous read/compute/result effect ceiling."""
        self._restriction_depth += 1
        try:
            return self.execute(line)
        finally:
            self._restriction_depth -= 1

    def execute(self, line):
        self._counter += 1
        context = {"invocation_id": self._counter,
                   "command": "", "parameters": "[REDACTED]"}
        previous = self._errors.begin_cs(context)
        try:
            try:
                name, arguments = parse_line(line)
            except ValueError:
                self._errors.fail("CS_PARSE", "Invalid command input",
                                  "HC.CS", cs=context)
            context["command"] = name
            definition = self._registry.resolve_execution(name, context)
            if definition is None:
                self._errors.fail("CS_UNKNOWN", "Unknown command",
                                  "HC.CS", cs=context)
            handler, redact, effect = definition
            if self.restricted() and effect not in ("read", "compute", "result"):
                self._errors.fail("CS_EFFECT", "Command effect not permitted",
                                  "HC.CS", cs=context)
            if redact is not None:
                context["parameters"] = redact(arguments)
            result = handler(arguments, context)
            if not isinstance(result, Outcome):
                self._errors.fail("CS_RESULT", "Invalid command outcome",
                                  "HC.CS", cs=context)
            result.require_success()
            self._logging.record_success(context, self._errors.current_actor())
            return result
        except Error as error:
            # ErrorSystem may already have recorded the trace. Logging
            # deduplicates on the invocation ID. Never re-report the Error.
            try:
                self._logging.record_failure(context, self._errors.current_actor())
            except Exception:
                pass
            return failure(error)
        except Exception:
            try:
                self._errors.fail("CS_EXECUTION", "Command execution failed",
                                  "HC.CS", cs=context)
            except Error as error:
                return failure(error)
        finally:
            self._errors.end_cs(previous)
