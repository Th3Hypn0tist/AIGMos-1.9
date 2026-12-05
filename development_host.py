# deps: ["HC.CS", "TEST", "TEST.CS", "TEST.ADAPTERS", "TEST.FILE", "TEST.SQLITE", "TEST.HARDCORE", "TEST.BOOT", "TEST.AC", "TEST.EXP", "TEST.REST", "TEST.DWH", "TEST.PSQL", "TEST.AUTH_EXPOSE", "TEST.SECURITY", "TEST.CW", "TEST.CW_SQL", "TEST.Q_QUEUE", "TEST.Q_PROFILE", "TEST.QC", "TEST.QC_SERVICE", "TEST.OLLAMA", "TEST.COMPATIBLE", "TEST.SYSTEM1", "TEST.TOOL", "TEST.MODEL_CATALOG", "TEST.CLASSIFIER", "TEST.REVIEW", "TEST.CHAT", "TEST.QT", "TEST.SHARED_TOOL", "TEST.CONCURRENT", "TEST.CANCEL", "TEST.STREAM", "TEST.Q_COMPOSITION", "TEST.LIVE_HARNESS", "TEST.BUILD", "TEST.PANEL"]
# libs: ["ERROR", "LOGGING"]
# target: CP
"""Local CS-only development entrypoint, not full AIGMos BOOT.

No storage, network, AC, Q or optional feature initialization. Uses
actual HC.CS components and native test command, not a second dispatcher.
"""

import sys
from system.hc.cs.command_registry import CommandRegistry
from system.hc.cs.dispatcher import Dispatcher
from system.library.commands.test import register
from system.lib.contracts.errors import ErrorSystem
from system.lib.contracts.logging import LogSystem
from tests.system.test_cs import CASES
from tests.system.test_adapters import ADAPTER_CASES, MEM_CASES
from tests.system.test_file import FILE_CASES
from tests.system.test_sqlite import SQLITE_CASES
from tests.system.test_hardcore import HC_CASES, STATE_CASES, INPUT_CASES, TER_CASES, EXPOSE_CASES
from tests.system.test_boot import BOOT_CASES
from tests.system.test_accesscore import AC_CASES
from tests.system.test_expressions import EXP_CASES
from tests.system.test_rest import REST_CASES
from tests.system.test_dwh import DWH_CASES
from tests.system.test_psql import PSQL_CASES
from tests.system.test_auth_expose import AUTH_EXPOSE_CASES
from tests.system.test_security_composition import SECURITY_CASES
from tests.system.test_cw import CW_CASES
from tests.system.test_cw_sql import CW_SQL_CASES
from tests.system.test_q_queue import Q_QUEUE_CASES
from tests.system.test_q_profiles import Q_PROFILE_CASES
from tests.system.test_qc import QC_CASES
from tests.system.test_qc_service import QC_SERVICE_CASES
from tests.system.test_ollama import OLLAMA_CASES
from tests.system.test_openai_compatible import COMPATIBLE_CASES
from tests.system.test_system1 import SYSTEM1_CASES
from tests.system.test_tools import TOOL_CASES
from tests.system.test_model_catalog import CATALOG_CASES
from tests.system.test_classifier import CLASSIFIER_CASES
from tests.system.test_review import REVIEW_CASES
from tests.system.test_chat import CHAT_CASES
from tests.system.test_qt import QT_CASES
from tests.system.test_shared_tool import SHARED_TOOL_CASES
from tests.system.test_concurrent import CONCURRENT_CASES
from tests.system.test_cancel import CANCEL_CASES
from tests.system.test_stream import STREAM_CASES
from tests.system.test_q_composition import COMPOSITION_CASES
from tests.system.test_live_harness import LIVE_HARNESS_CASES
from tests.system.test_build import BUILD_CASES
from tests.system.test_panel import PANEL_CASES


def main():
    logging = LogSystem()
    errors = ErrorSystem(failed_cs_sink=logging.record_failure)
    registry = CommandRegistry()
    register(registry, errors, {"cs": CASES, "adapters": ADAPTER_CASES, "mem": MEM_CASES, "file": FILE_CASES, "sqlite": SQLITE_CASES, "hc": HC_CASES, "boot": BOOT_CASES, "ac": AC_CASES, "exp": EXP_CASES, "rest": REST_CASES, "dwh": DWH_CASES, "psql": PSQL_CASES, "auth_expose": AUTH_EXPOSE_CASES, "security": SECURITY_CASES, "cw": CW_CASES, "cw_sql": CW_SQL_CASES, "q_queue": Q_QUEUE_CASES, "q_profile": Q_PROFILE_CASES, "qc": QC_CASES, "qc_service": QC_SERVICE_CASES, "ollama": OLLAMA_CASES, "compatible": COMPATIBLE_CASES, "system1": SYSTEM1_CASES, "tools": TOOL_CASES, "model_catalog": CATALOG_CASES, "classifier": CLASSIFIER_CASES, "review": REVIEW_CASES, "chat": CHAT_CASES, "qt": QT_CASES, "shared_tool": SHARED_TOOL_CASES, "concurrent": CONCURRENT_CASES, "cancel": CANCEL_CASES, "stream": STREAM_CASES, "q_composition": COMPOSITION_CASES, "live_harness": LIVE_HARNESS_CASES, "build": BUILD_CASES, "panel": PANEL_CASES}, print,
             aliases={"state": STATE_CASES, "input": INPUT_CASES,
                      "ter": TER_CASES, "expose": EXPOSE_CASES})
    registry.seal()
    cs = Dispatcher(registry, errors, logging)

    def execute(line):
        result = cs.execute(line)
        print(result.cso())
        return int(result.is_failure())

    if len(sys.argv) > 1:
        return execute(" ".join(sys.argv[1:]))
    print("AIGMos 1.9 | CS development host | Ctrl-D to exit")
    while True:
        try:
            line = input("CS> ")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if line.strip():
            execute(line)


if __name__ == "__main__":
    sys.exit(main())
