# deps: ["Q", "HC.CS"]
# libs: ["ERROR"]
# target: CP
"""Native QC worker and strict structured-output regressions."""
from system.cm.q.queue import AliasQueue
from system.cm.q.profiles import Profiles
from system.cm.q.roles import Roles
from system.cm.q.worker import Worker
from system.cm.q.structured import decode, validate, check_schema
from system.hc.cs.outcome import success
from system.lib.contracts.errors import ErrorSystem

REF = "#ROLES:review.role"


def fixture(schema, raw):
    errors = ErrorSystem()
    queue = AliasQueue(("default",), 8, 8, errors)
    profiles = Profiles({"default": {"provider": "ollama", "model": "fixture",
        "digest": "a" * 64, "timeout_seconds": 10, "max_tokens": 128,
        "num_ctx": 1024, "stream": False, "think": False,
        "view_thinking": False}}, {"ollama": "local"})
    roles = Roles({REF: {"kind": "role", "protocol": "fixture", "version": 1,
        "role_id": "review", "system_prompt": "Review data only.",
        "output_schema": schema}})
    trace = []
    state = {"source": "initial", "allowed": True, "clock": 0,
             "pin": True, "result": raw, "offset": 0, "valid": True}
    class Provider:
        def check_pin(self, profile):
            return state["pin"]

        def invoke(self, request, deadline):
            trace.append(("invoke", request))
            if state.get("revoke"):
                state["allowed"] = False
            if state.get("change_pin"):
                state["pin"] = False
            if state.get("timeout"):
                state["clock"] = deadline
            return {"request_id": request["request_id"] + state["offset"],
                    "model": "fixture", "digest": "a" * 64,
                    "json": state["result"]}

    def prepare(job, prompt):
        assert prompt == "$source"
        return {"role": REF, "role_digest": roles.pin(REF),
                "TEXT": state["source"], "DEFINITION": {"ids": ["a", "b"]}}

    def publish(job, target, value):
        trace.append(("publish", job.context, target, value))
        return success()

    worker = Worker(queue, profiles, roles, {"ollama": Provider()},
        prepare, lambda *args: state["allowed"], lambda *args: None,
        lambda *args: state["valid"], publish, errors, lambda: state["clock"])
    return queue, worker, state, trace


def run(queue, worker):
    number = queue.enqueue("qc $out $source", "actor")
    actual, outcome = worker.step("default")
    assert actual == number
    assert queue.inventory() == (("default", 0, None),)
    return outcome


def test_typed():
    for kind, raw, expected in (("boolean", "false", False),
                                ("integer", "0", 0),
                                ("null", "null", None),
                                ("string", '"ERROR"', "ERROR"),
                                ("array", "[]", [])):
        schema = {"type": kind}
        if kind == "array":
            schema["items"] = {"type": "string"}
        queue, worker, state, trace = fixture(schema, raw)
        number = queue.enqueue("qc $out $source", "actor")
        state["source"] = "changed after enqueue"
        actual, outcome = worker.step("default")
        assert actual == number and not outcome.is_failure()
        request = trace[0][1]
        assert request["input"]["TEXT"] == "changed after enqueue"
        assert request["input"]["DEFINITION"] == {"ids": ["a", "b"]}
        assert "changed after enqueue" not in request["role"]["system"]
        assert trace[1][:3] == ("publish", "actor", "$out")
        assert type(trace[1][3]) is type(expected) and trace[1][3] == expected
        assert queue.history()[-1][3] == "ok"


def test_invalid_output():
    for raw in ("true", "1.0", '"0"', "NaN", "1e999", "0 1", chr(96)*3+"0"+chr(96)*3):
        queue, worker, _, trace = fixture({"type": "integer"}, raw)
        assert run(queue, worker).is_failure()
        assert not any(row[0] == "publish" for row in trace)
    schema = {"type": "object", "properties": {"id": {"type": "string",
        "enum": ["a", "b"]}}, "required": ["id"], "additionalProperties": False}
    for raw in ('{"id":"a","id":"b"}', '{"id":"c"}', '{}', '{"id":"a","x":0}'):
        queue, worker, _, trace = fixture(schema, raw)
        assert run(queue, worker).is_failure()
        assert len(trace) == 1


def test_authority_correlation_and_deadline():
    for key, value, status in (("allowed", False, "rejected"),
                               ("revoke", True, "rejected"),
                               ("offset", 1, "error"),
                               ("pin", False, "error"),
                               ("change_pin", True, "error"),
                               ("timeout", True, "timeout"),
                               ("valid", False, "error")):
        queue, worker, state, trace = fixture({"type": "boolean"}, "false")
        state[key] = value
        assert run(queue, worker).is_failure()
        assert queue.history()[-1][3] == status
        assert not any(row[0] == "publish" for row in trace)
        if key in ("allowed", "pin"):
            assert trace == []


def test_schema_subset():
    schema = {"type": "array", "items": {"type": "number", "minimum": 0,
              "maximum": 1}, "minItems": 1, "uniqueItems": True}
    assert validate(schema, decode("[0,0.5,1]")) == [0,0.5,1]
    for raw in ("[]", "[false]", "[1,1.0]", "[2]"):
        try:
            validate(schema, decode(raw))
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid value accepted")
    for schema in ({"type": "string", "pattern": "x"},
                   {"type": "array"}, {"type": "number", "minimum": True}):
        try:
            check_schema(schema)
        except ValueError:
            pass
        else:
            raise AssertionError("Unsupported schema accepted")


QC_CASES = (("QC.typed", test_typed), ("QC.invalid_output", test_invalid_output),
            ("QC.authority_correlation_deadline", test_authority_correlation_and_deadline),
            ("QC.schema_subset", test_schema_subset))
