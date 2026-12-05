# deps: ["Q"]
# libs: []
# target: CP
"""Bounded provider-only execution on the existing scheduler.

One suspended flow per active alias. Only trusted provider operations
run in the pool; the owning thread drives the flow, authorization,
tools, queue and publication. Group slots span the entire job, so
multiple aliases cannot evade configured shared backend limits.
"""
from concurrent.futures import ThreadPoolExecutor
from threading import get_ident


class Concurrent:
    def __init__(self, worker, queue, group, limits, parallelism):
        self._worker, self._queue = worker, queue
        self._group, self._limits = group, dict(limits)
        self._parallelism = parallelism
        self._owner = get_ident()
        self._active = {}
        self._closed = False
        self._pool = ThreadPoolExecutor(max_workers=parallelism,
                                        thread_name_prefix="aigmos-q")

    def _check_owner(self):
        if get_ident() != self._owner:
            raise RuntimeError("Q scheduler owner required")

    def _advance(self, alias, slot, value=None, error=None):
        flow = slot["flow"]
        while True:
            try:
                slot["advancing"] = True
                fn, args = flow.send(value) if error is None else flow.throw(error)
            except StopIteration as end:
                self._active.pop(alias, None)
                return end.value
            finally:
                slot["advancing"] = False
            try:
                # The flow yields a trusted provider callable and a
                # detached data argument tuple; never an actor or a flow.
                if not callable(fn) or type(args) is not tuple:
                    raise ValueError("Invalid provider operation")
                slot["future"] = self._pool.submit(fn, *args)
                return None
            except Exception as exc:
                value, error = None, exc

    def step(self, alias):
        self._check_owner()
        if self._closed:
            return None
        slot = self._active.get(alias)
        if slot is not None:
            future = slot["future"]
            if not future.done():
                return None
            if slot["cancelling"]:
                # Never resume the flow with the cancelled reply, even
                # if inference completed successfully before cancellation.
                slot["flow"].close()
                del self._active[alias]
                return self._worker.cancelled(slot["number"])
            try:
                value = future.result()
            except Exception as exc:
                return self._advance(alias, slot, error=exc)
            except BaseException:
                # Do not transfer a provider thread's process-control
                # exception into the runtime owner.
                return self._advance(alias, slot, error=RuntimeError("Provider aborted"))
            return self._advance(alias, slot, value=value)
        if len(self._active) >= self._parallelism:
            return None
        _, waiting, active = next(row for row in self._queue.inventory()
                                  if row[0] == alias)
        if not waiting or active is not None:
            return None
        group = self._group(alias)
        if sum(slot["group"] == group for slot in self._active.values()) >= self._limits[group]:
            return None
        flow = self._worker.start(alias, concurrent=True)
        if flow is None:
            return None
        number = next(row[2] for row in self._queue.inventory() if row[0] == alias)
        slot = {"flow": flow, "number": number, "group": group, "future": None,
                "cancelling": False, "advancing": False}
        self._active[alias] = slot
        return self._advance(alias, slot)

    def cancel(self, number):
        """Fence publication immediately; retain capacity until local drain.

        Future.cancel only stops operations that have not started.
        Running transport may finish normally; its result is discarded.
        No provider-side cancellation or rollback is claimed.
        """
        self._check_owner()
        if self._closed:
            return False
        for slot in self._active.values():
            if slot["number"] != number:
                continue
            if slot["advancing"] or slot["future"] is None:
                return False
            slot["cancelling"] = True
            slot["future"].cancel()
            return True
        return False

    def close(self):
        """Stop submission, wait for current provider operations, discard replies.

        No generator is resumed for publication during shutdown. A
        stuck trusted provider can delay close; no thread killing or
        claim of confirmed remote cancellation.
        """
        self._check_owner()
        if self._closed:
            return ()
        self._closed = True
        self._pool.shutdown(wait=True, cancel_futures=True)
        cancelled = []
        for alias, slot in tuple(self._active.items()):
            slot["flow"].close()
            cancelled.append(slot["number"])
            del self._active[alias]
        return tuple(cancelled)
