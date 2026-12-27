# deps: ["HC.CS", "TEST", "TEST.CS", "TEST.ADAPTERS", "TEST.FILE", "TEST.SQLITE", "TEST.HARDCORE", "TEST.BOOT", "TEST.AC", "TEST.EXP", "TEST.REST", "TEST.DWH", "TEST.PSQL", "TEST.AUTH_EXPOSE", "TEST.SECURITY", "TEST.CW", "TEST.CW_SQL", "TEST.Q_QUEUE", "TEST.Q_PROFILE", "TEST.QC", "TEST.QC_SERVICE", "TEST.OLLAMA", "TEST.COMPATIBLE", "TEST.SYSTEM1", "TEST.TOOL", "TEST.MODEL_CATALOG", "TEST.CLASSIFIER", "TEST.REVIEW", "TEST.CHAT", "TEST.QT", "TEST.SHARED_TOOL", "TEST.CONCURRENT", "TEST.CANCEL", "TEST.STREAM", "TEST.Q_COMPOSITION", "TEST.LIVE_HARNESS", "TEST.BUILD", "TEST.PANEL"]
# libs: ["ERROR", "LOGGING"]
# target: CP
"""Explicit lazy native test catalog; no launcher or independent runtime."""
from system.library.commands.test import register


def _cs():
    from tests.system.test_cs import CASES
    return CASES


def _adapters():
    from tests.system.test_adapters import ADAPTER_CASES
    return ADAPTER_CASES


def _mem():
    from tests.system.test_adapters import MEM_CASES
    return MEM_CASES


def _file():
    from tests.system.test_file import FILE_CASES
    return FILE_CASES


def _sqlite():
    from tests.system.test_sqlite import SQLITE_CASES
    return SQLITE_CASES


def _hc():
    from tests.system.test_hardcore import HC_CASES
    return HC_CASES


def _boot():
    from tests.system.test_boot import BOOT_CASES
    return BOOT_CASES


def _ac():
    from tests.system.test_accesscore import AC_CASES
    return AC_CASES


def _exp():
    from tests.system.test_expressions import EXP_CASES
    return EXP_CASES


def _rest():
    from tests.system.test_rest import REST_CASES
    return REST_CASES


def _dwh():
    from tests.system.test_dwh import DWH_CASES
    return DWH_CASES


def _psql():
    from tests.system.test_psql import PSQL_CASES
    return PSQL_CASES


def _auth_expose():
    from tests.system.test_auth_expose import AUTH_EXPOSE_CASES
    return AUTH_EXPOSE_CASES


def _security():
    from tests.system.test_security_composition import SECURITY_CASES
    return SECURITY_CASES


def _cw():
    from tests.system.test_cw import CW_CASES
    return CW_CASES


def _cw_sql():
    from tests.system.test_cw_sql import CW_SQL_CASES
    return CW_SQL_CASES


def _q_queue():
    from tests.system.test_q_queue import Q_QUEUE_CASES
    return Q_QUEUE_CASES


def _q_profile():
    from tests.system.test_q_profiles import Q_PROFILE_CASES
    return Q_PROFILE_CASES


def _qc():
    from tests.system.test_qc import QC_CASES
    return QC_CASES


def _qc_service():
    from tests.system.test_qc_service import QC_SERVICE_CASES
    return QC_SERVICE_CASES


def _ollama():
    from tests.system.test_ollama import OLLAMA_CASES
    return OLLAMA_CASES


def _compatible():
    from tests.system.test_openai_compatible import COMPATIBLE_CASES
    return COMPATIBLE_CASES


def _system1():
    from tests.system.test_system1 import SYSTEM1_CASES
    return SYSTEM1_CASES


def _tools():
    from tests.system.test_tools import TOOL_CASES
    return TOOL_CASES


def _model_catalog():
    from tests.system.test_model_catalog import CATALOG_CASES
    return CATALOG_CASES


def _classifier():
    from tests.system.test_classifier import CLASSIFIER_CASES
    return CLASSIFIER_CASES


def _review():
    from tests.system.test_review import REVIEW_CASES
    return REVIEW_CASES


def _chat():
    from tests.system.test_chat import CHAT_CASES
    return CHAT_CASES


def _qt():
    from tests.system.test_qt import QT_CASES
    return QT_CASES


def _shared_tool():
    from tests.system.test_shared_tool import SHARED_TOOL_CASES
    return SHARED_TOOL_CASES


def _concurrent():
    from tests.system.test_concurrent import CONCURRENT_CASES
    return CONCURRENT_CASES


def _cancel():
    from tests.system.test_cancel import CANCEL_CASES
    return CANCEL_CASES


def _stream():
    from tests.system.test_stream import STREAM_CASES
    return STREAM_CASES


def _q_composition():
    from tests.system.test_q_composition import COMPOSITION_CASES
    return COMPOSITION_CASES


def _live_harness():
    from tests.system.test_live_harness import LIVE_HARNESS_CASES
    return LIVE_HARNESS_CASES


def _build():
    from tests.system.test_build import BUILD_CASES
    return BUILD_CASES


def _panel():
    from tests.system.test_panel import PANEL_CASES
    return PANEL_CASES


def _state():
    from tests.system.test_hardcore import STATE_CASES
    return STATE_CASES


def _input():
    from tests.system.test_hardcore import INPUT_CASES
    return INPUT_CASES


def _ter():
    from tests.system.test_hardcore import TER_CASES
    return TER_CASES


def _expose():
    from tests.system.test_hardcore import EXPOSE_CASES
    return EXPOSE_CASES


def _build_owner(*owners):
    return tuple(case for case in _build() if case[0].split(".", 1)[0] in owners)


def register_native(registry, errors, *, progress=None):
    # Trusted, statically declared imports, loaded only for a test request.
    register(registry, errors, {
        "cs": _cs,
        "adapters": _adapters,
        "mem": _mem,
        "file": _file,
        "sqlite": _sqlite,
        "hc": _hc,
        "boot": _boot,
        "ac": _ac,
        "exp": _exp,
        "rest": _rest,
        "dwh": _dwh,
        "psql": _psql,
        "auth_expose": _auth_expose,
        "security": _security,
        "cw": _cw,
        "cw_sql": _cw_sql,
        "q_queue": _q_queue,
        "q_profile": _q_profile,
        "qc": _qc,
        "qc_service": _qc_service,
        "ollama": _ollama,
        "compatible": _compatible,
        "system1": _system1,
        "tools": _tools,
        "model_catalog": _model_catalog,
        "classifier": _classifier,
        "review": _review,
        "chat": _chat,
        "qt": _qt,
        "shared_tool": _shared_tool,
        "concurrent": _concurrent,
        "cancel": _cancel,
        "stream": _stream,
        "q_composition": _q_composition,
        "live_harness": _live_harness,
        "build": _build,
        "panel": _panel,
    }, aliases={
        "state": ("hc", _state),
        "input": ("hc", _input),
        "ter": ("hc", _ter),
        "expose": ("hc", _expose),
        "local_expose": ("build", lambda: _build_owner("EXPOSE")),
        "metamodule": ("build", lambda: _build_owner("METAMODULE")),
        "site": ("build", lambda: _build_owner("SITE")),
        "editors": ("build", lambda: _build_owner("EDITOR", "LAYOUT")),
    }, progress=progress)
