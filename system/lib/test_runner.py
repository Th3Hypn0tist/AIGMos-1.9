# deps: []
# libs: []
# target: CP
"""Native test reporting for selected test groups; no external framework.

UNLOCKED. Tests are explicitly supplied callables, using isolated fixtures.
This runner does not discover or execute arbitrary filesystem modules.
"""

import time
import traceback


def run_tests(cases, emit):
    rows = []
    start = time.perf_counter()
    for name, case in cases:
        begun = time.perf_counter()
        reason = ""
        try:
            case()
            status = "OK"
        except Exception as exc:
            status = "ERROR"
            stack = traceback.extract_tb(exc.__traceback__)
            location = stack[-1] if stack else None
            reason = type(exc).__name__ + ": " + str(exc)
            if location is not None:
                reason += " (" + location.filename + ":" + str(location.lineno) + ")"
        elapsed = (time.perf_counter() - begun) * 1000
        rows.append((name, status, elapsed, reason))
        emit("%s | %s | %.3f ms" % (name, status, elapsed))
    failed = [row for row in rows if row[1] == "ERROR"]
    emit("TOTAL %d | OK %d | ERROR %d | %.3f ms" %
         (len(rows), len(rows) - len(failed), len(failed),
          (time.perf_counter() - start) * 1000))
    for name, status, elapsed, reason in failed:
        emit("%s: %s" % (name, reason))
    if rows:
        emit("SLOWEST:")
        for name, status, elapsed, reason in sorted(
                rows, key=lambda row: (-row[2], row[0]))[:3]:
            emit("%s | %.3f ms" % (name, elapsed))
    return len(rows), len(failed)
