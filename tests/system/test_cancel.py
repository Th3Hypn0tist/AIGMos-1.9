# deps: ["Q", "HC.CS", "HC.TER", "AC"]
# libs: []
# target: CP
"""Active cancellation fences and local drain, scripted provider."""
from threading import Event
from tests.system.test_qc_service import fixture
from tests.system.test_concurrent import pump
from tests.system.test_shared_tool import setup
from tests.system.test_qt import reply, bind


def blocked(service):
    entered, release = Event(), Event()
    calls = []
    class Provider:
        def check_pin(self, profile):
            return True
        def invoke(self, request, deadline):
            calls.append(request["request_id"])
            if len(calls) == 1:
                entered.set()
                assert release.wait(5)
            return {"request_id": request["request_id"], "model": "fixture",
                    "digest": "a"*64, "json": "false"}
    service.worker._providers["ollama"] = Provider()
    return entered, release, calls


def test_active_drain():
    boot, service, _, _, _ = fixture(parallelism=2, extra_aliases=("other",))
    entered, release, calls = blocked(service)
    try:
        first = boot.execute("qc $out $source", "token-a").require_success()
        second = boot.execute("qc.other $done $source", "token-a").require_success()
        pump(boot, entered.is_set)
        assert boot.execute("qc.cancel 1", "token-b").is_failure()
        assert boot.execute("qc.cancel 1", "token-a").value["status"] == "cancelling"
        assert first.cancel() is True
        assert first.poll() is None
        for _ in range(30):
            boot.step()
        assert calls == [1]
        assert service.queue.inventory() == (("default", 0, 1), ("other", 1, None))
        assert boot.execute("get $out", "token-a").value is True
        release.set()
        pump(boot, lambda: first.poll() is not None and second.poll() is not None)
        assert first.poll().error.record["code"] == "Q_CANCELLED"
        assert second.poll().require_success().value is False
        assert boot.execute("get $out", "token-a").value is True
        assert boot.execute("qc.status 1", "token-a").value["status"] == "cancelled"
        assert first.cancel() is False
        assert boot.execute("qc.cancel 1", "token-a").is_failure()
        assert calls == [1, 2]
    finally:
        release.set()
        boot.close()


def test_completed_future():
    boot, service, _, _, _ = fixture(parallelism=1)
    entered, release, calls = blocked(service)
    try:
        job = boot.execute("qc $out $source", "token-a").require_success()
        pump(boot, entered.is_set)
        release.set()
        # Wait for provider return without resuming the owner flow.
        service._concurrent._active["default"]["future"].result(timeout=3)
        assert job.cancel() is True
        pump(boot, lambda: job.poll() is not None)
        assert job.poll().error.record["code"] == "Q_CANCELLED"
        assert boot.execute("get $out", "token-a").value is True
        assert calls == [1]
    finally:
        release.set()
        boot.close()


def test_runner_stop():
    boot, service, _, _, _ = fixture(parallelism=1, routine=True)
    entered, release, calls = blocked(service)
    try:
        boot.execute("run.start r", "token-a").require_success()
        boot.execute("event.emit e", "token-a").require_success()
        pump(boot, entered.is_set)
        boot.execute("run.stop r", "token-a").require_success()
        release.set()
        pump(boot, lambda: not service._actors)
        assert boot.execute("get $out", "token-a").value is True
        assert boot.execute("get $done", "token-a").value is False
        assert boot.execute("qc.status 1", "token-a").value["status"] == "cancelled"
        assert calls == [1]
    finally:
        release.set()
        boot.close()


def test_tool_fence():
    boot, service, _, audit = setup("qc", parallelism=1)
    entered, release = Event(), Event()
    calls = []
    def transport(route, payload, deadline):
        calls.append(payload)
        entered.set()
        assert release.wait(5)
        return reply()
    bind(service, transport)
    try:
        job = boot.execute("qc $out $source", "token-a").require_success()
        pump(boot, entered.is_set)
        assert job.cancel()
        release.set()
        pump(boot, lambda: job.poll() is not None)
        assert job.poll().error.record["code"] == "Q_CANCELLED"
        assert not audit and len(calls) == 1
        assert boot.execute("get $out", "token-a").value is True
    finally:
        release.set()
        boot.close()


CANCEL_CASES = (("CANCEL.active_drain", test_active_drain),
                ("CANCEL.completed_future", test_completed_future),
                ("CANCEL.runner_stop", test_runner_stop),
                ("CANCEL.tool_fence", test_tool_fence))
