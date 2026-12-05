# deps: ["Q", "HC.CS", "AC"]
# libs: []
# target: CP
"""Native concurrency regressions, scripted provider only."""
from threading import Event, Lock, get_ident
from time import monotonic, sleep
from tests.system.test_qc_service import fixture
from tests.system.test_shared_tool import setup
from tests.system.test_qt import reply, bind


def pump(boot, predicate, timeout=3):
    deadline = monotonic() + timeout
    while not predicate():
        if monotonic() >= deadline:
            raise AssertionError("Scheduler progress timed out")
        boot.step()
        sleep(0.001)


def test_parallel():
    boot, service, _, _, _ = fixture(parallelism=2, extra_aliases=("other",),
                                        backend_limits={"ollama": 2})
    owner = get_ident()
    entered, release = Event(), Event()
    lock = Lock()
    calls = []
    original_prepare = service.prepare
    original_validate = service.worker._validate
    def prepare(*args):
        assert get_ident() == owner
        return original_prepare(*args)
    def validate(*args):
        assert get_ident() == owner
        return original_validate(*args)
    service.prepare = prepare
    service.worker._validate = validate
    class Provider:
        def check_pin(self, profile):
            assert get_ident() != owner
            return True
        def invoke(self, request, deadline):
            assert get_ident() != owner
            with lock:
                calls.append(request["request_id"])
                if len(calls) == 2:
                    entered.set()
            assert release.wait(5)
            return {"request_id": request["request_id"], "model": "fixture",
                    "digest": "a"*64, "json": "false"}
    service.worker._providers["ollama"] = Provider()
    try:
        first = boot.execute("qc $out $source", "token-a").require_success()
        second = boot.execute("qc.other $done $source", "token-a").require_success()
        third = boot.execute("qc $out $source", "token-a").require_success()
        pump(boot, entered.is_set)
        assert set(calls) == {1, 2}
        assert service.queue.inventory() == (("default", 1, 1), ("other", 0, 2))
        assert first.poll() is None and second.poll() is None and third.poll() is None
        assert boot.execute("get $out", "token-a").value is True
        release.set()
        pump(boot, lambda: all(job.poll() is not None for job in (first, second, third)))
        assert all(job.poll().require_success().value is False for job in (first, second, third))
        assert calls[-1] == 3 and not service._actors
    finally:
        release.set()
        boot.close()


def test_backend_limit_and_revocation():
    boot, service, sessions, _, _ = fixture(parallelism=2, extra_aliases=("other",))
    entered, release = Event(), Event()
    calls = []
    class Provider:
        def check_pin(self, profile):
            return True
        def invoke(self, request, deadline):
            calls.append(request["request_id"])
            entered.set()
            assert release.wait(5)
            return {"request_id": request["request_id"], "model": "fixture",
                    "digest": "a"*64, "json": "false"}
    service.worker._providers["ollama"] = Provider()
    try:
        first = boot.execute("qc $out $source", "token-a").require_success()
        second = boot.execute("qc.other $done $source", "token-a").require_success()
        pump(boot, entered.is_set)
        for _ in range(30):
            boot.step()
        assert calls == [1]
        assert service.queue.inventory() == (("default", 0, 1), ("other", 1, None))
        sessions.pop("token-a")
        release.set()
        pump(boot, lambda: first.poll() is not None and second.poll() is not None)
        assert first.poll().is_failure() and second.poll().is_failure()
        assert calls == [1]
        assert boot.execute("get $out", "token-b").value is True
    finally:
        release.set()
        boot.close()


def test_close_discards():
    boot, service, _, _, _ = fixture(parallelism=1)
    entered, release = Event(), Event()
    class Provider:
        def check_pin(self, profile):
            return True
        def invoke(self, request, deadline):
            entered.set()
            assert release.wait(5)
            return {"request_id": request["request_id"], "model": "fixture",
                    "digest": "a"*64, "json": "false"}
    service.worker._providers["ollama"] = Provider()
    first = boot.execute("qc $out $source", "token-a").require_success()
    second = boot.execute("qc $out $source", "token-a").require_success()
    try:
        pump(boot, entered.is_set)
        release.set()
    finally:
        release.set()
        boot.close()
    assert first.poll().is_failure() and second.poll().is_failure()
    assert not service._actors
    assert all(row[3] == "cancelled" for row in service.queue.history())


def test_tool_owner():
    owner = get_ident()
    boot, service, _, audit = setup("qc", parallelism=1)
    calls = []
    dispatch = service.worker._tool_dispatch
    original = dispatch.invoke
    def invoke(*args, **kwargs):
        assert get_ident() == owner
        return original(*args, **kwargs)
    dispatch.invoke = invoke
    def transport(route, payload, deadline):
        assert get_ident() != owner
        calls.append(payload)
        return reply() if len(calls) == 1 else reply('{"result":false}')
    bind(service, transport)
    try:
        result = boot.execute("qc $out $source", "token-a").require_success()
        pump(boot, lambda: result.poll() is not None)
        assert result.poll().require_success().value is False
        assert len(calls) == 2 and len(audit) == 2
    finally:
        boot.close()


CONCURRENT_CASES = (("CONCURRENT.parallel", test_parallel),
                    ("CONCURRENT.backend_limit_revocation", test_backend_limit_and_revocation),
                    ("CONCURRENT.close_discards", test_close_discards),
                    ("CONCURRENT.tool_owner", test_tool_owner))
