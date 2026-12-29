# deps: ["HC.CS", "Q"]
# libs: ["ERROR"]
# target: CP
"""Native Q alias queue regressions; no backend or network."""
from system.cm.q.queue import AliasQueue, Job
from system.lib.contracts.errors import Error, ErrorSystem


def fails(fn, code):
    try:
        fn()
    except Error as error:
        assert error.record["code"] == code
    else:
        raise AssertionError("Expected failure: " + code)


def fixture(capacity=8, history=32):
    return AliasQueue(("default", "local", "remote"), capacity, history,
                      ErrorSystem())


def test_priority():
    queue = fixture()
    first = queue.enqueue("qc $out first")
    active = queue.take("default")
    assert active.number == first
    qc_first = queue.enqueue("qc.default $out second")
    q1 = queue.enqueue("q $chat third")
    qc = queue.enqueue("qc.default $out fourth")
    q2 = queue.enqueue("q.default $chat fifth")
    assert queue.take("default") is None
    queue.finish(active, "ok")
    for number in (q1, q2, qc_first, qc):
        job = queue.take("default")
        assert job.number == number
        queue.finish(job, "ok")
    assert queue.take("default") is None
    assert [row[0] for row in queue.history()] == [first, q1, q2, qc_first, qc]
    queue.close()


def test_independent_aliases():
    queue = fixture(2)
    a = queue.enqueue("qc.local $out one")
    b = queue.enqueue("qc.remote $out two")
    c = queue.enqueue("q.local $chat three")
    fails(lambda: queue.enqueue("qc.local $out overflow"), "Q_CAPACITY")
    local = queue.take("local")
    remote = queue.take("remote")
    assert local.number == c and remote.number == b
    assert queue.inventory() == (("default", 0, None), ("local", 1, c),
                                 ("remote", 0, b))
    assert queue.take("local") is None
    queue.finish(remote, "error")
    queue.finish(local, "ok")
    job = queue.take("local")
    assert job.number == a
    queue.finish(job, "ok")
    queue.close()


def test_raw_and_correlation():
    queue = fixture()
    context = object()
    line = "  qc.local  $output  $source  "
    number = queue.enqueue(line, context)
    job = queue.take("local")
    assert job.line == line and job.context is context and job.number == number
    forged = Job(number, "qc", "local", line, context)
    fails(lambda: queue.finish(forged, "ok"), "Q_COMPLETION")
    fails(lambda: queue.finish(job, "pending"), "Q_COMPLETION")
    queue.finish(job, "timeout")
    assert job.line is None and job.context is None
    next_number = queue.enqueue("qc.local $out next")
    next_job = queue.take("local")
    fails(lambda: queue.finish(job, "ok"), "Q_COMPLETION")
    assert queue.inventory()[1] == ("local", 0, next_number)
    queue.finish(next_job, "ok")
    assert "$source" not in repr(queue.history())
    queue.close()


def test_terminal_cleanup():
    queue = fixture(history=3)
    for status in ("ok", "error", "cancelled", "timeout", "rejected"):
        number = queue.enqueue("qc $out input")
        job = queue.take("default")
        assert job.number == number
        queue.finish(job, status)
        assert queue.inventory()[0] == ("default", 0, None)
    assert [row[3] for row in queue.history()] == ["cancelled", "timeout", "rejected"]
    queue.close()


def test_cancel_close_and_validation():
    queue = fixture()
    for line, code in (("qc.unknown $out input", "Q_ALIAS"),
                       ("qc. $out input", "Q_COMMAND"),
                       ("q.local.more $out input", "Q_COMMAND"),
                       ("get $out", "Q_COMMAND"),
                       ("qt $out input", "Q_COMMAND"),
                       ("qt.default $out input", "Q_COMMAND"),
                       ("qt.local $out input", "Q_COMMAND"),
                       ("qt.unknown $out input", "Q_COMMAND"),
                       ("qc $out x\nget $out", "Q_COMMAND")):
        fails(lambda: queue.enqueue(line), code)
    first = queue.enqueue("qc $out one")
    second = queue.enqueue("qc $out two")
    active = queue.take("default")
    assert active.number == first
    assert queue.cancel_waiting(first) is False
    assert queue.cancel_waiting(second) is True
    assert queue.cancel_waiting(second) is False
    fails(queue.close, "Q_ACTIVE")
    queue.finish(active, "cancelled")
    queue.enqueue("qc.remote $out three")
    queue.close()
    assert queue.history()[-1][3] == "cancelled"
    fails(lambda: queue.enqueue("qc $out input"), "Q_CLOSED")
    fails(lambda: queue.take("default"), "Q_CLOSED")
    queue.close()


Q_QUEUE_CASES = (("Q_QUEUE.priority", test_priority),
                 ("Q_QUEUE.independent_aliases", test_independent_aliases),
                 ("Q_QUEUE.raw_and_correlation", test_raw_and_correlation),
                 ("Q_QUEUE.terminal_cleanup", test_terminal_cleanup),
                 ("Q_QUEUE.cancel_close_validation", test_cancel_close_and_validation))
