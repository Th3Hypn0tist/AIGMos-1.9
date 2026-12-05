# deps: ["BOOT", "BASIC", "MEM", "SQLITE", "IMPORT.CODE"]
# libs: ["ERROR", "SOURCE_SNAPSHOT", "LOCAL_PROFILE"]
# target: CP
"""AIGMos 1.9 selected local CP checkout entrypoint (POSIX console).

BOOT owns the runtime; this host only selects capabilities, forwards local
CS input and advances the cooperative scheduler. No test fixtures, remote
listeners, AC emulation, automatic configuration or extra runtime engine.
"""
import argparse
from importlib import import_module
import os
from pathlib import Path
import select
import sys

from system.boot import Boot
from system.lib.contracts.errors import Error
from system.lib.build.snapshot import Snapshot
from system.lib.build.local_profile import selection, LOCAL_CP_ROOTS
from system.library.commands.basic import register
from system.library.adapters.mem import create_adapter as mem
from system.library.adapters.sqlite import create_adapter as sqlite


SOURCE_ROOT = Path(__file__).resolve().parent
MAX_LINE_BYTES = 65536
POLL_SECONDS = 0.01


def _local_config(config, components):
    """Reject optional configuration not owned by this explicit selection."""
    if components or set(config) - {"state", "event", "runner", "input", "ac"}:
        return False
    state = config["state"]
    bindings = state["bindings"]
    if (set(state) - {"backend", "structured", "bindings", "custom"}
            or state.get("backend", "sqlite") != "sqlite"
            or state.get("structured", False) != ("#SETUPS" in bindings)
            or state.get("custom", [])
            or set(bindings) - {"$SQLITE", "$MEM", "#SETUPS"}
            or "$SQLITE" not in bindings
            or set(config["event"]) != {"capacity"}
            or set(config["runner"]) - {"capacity", "modes"}
            or config.get("input", {}) not in ({}, {"root": "$I"})
            or config.get("ac", {}) not in ({}, {"enabled": False})):
        return False
    for name, binding in bindings.items():
        if type(binding) is not dict or set(binding) != {"adapter", "config"}:
            return False
        options = binding["config"]
        if type(options) is not dict:
            return False
        if name == "$MEM":
            if binding["adapter"] != "mem" or options:
                return False
        else:
            if binding["adapter"] != "sqlite" or set(options) != {"path"}:
                return False
            path = options["path"]
            if (type(path) is not str or not path or "\x00" in path
                    or path == ":memory:" or path.startswith("file:")):
                return False
    return True


def build(root):
    """Bind the existing runtime to an explicitly validated local selection."""
    root = Path(root).resolve()
    # Ordinary source closure gate before opening any selected adapter.
    # This is not a signature check or full installation/artifact validator.
    report = selection(Snapshot(SOURCE_ROOT), "CP", LOCAL_CP_ROOTS)
    if not report["selected"] or report["validation"]["target"] != "CP":
        raise ValueError("Invalid local source selection")

    # "import" is a Python keyword. The exact build-selected module path
    # is a trusted literal, never derived from CS input or configuration.
    # This checkout launcher is outside the current static source scope.
    import_code = import_module("system.library.commands.import.code")

    def open_sqlite(path):
        return sqlite(str(root / path))

    def dependencies(config, components):
        if not _local_config(config, components):
            return False
        bindings = config["state"]["bindings"]
        if "#SETUPS" in bindings:
            basic = (root / bindings["$SQLITE"]["config"]["path"]).resolve()
            setups = (root / bindings["#SETUPS"]["config"]["path"]).resolve()
            if basic == setups or (basic.exists() and setups.exists()
                                   and os.path.samefile(basic, setups)):
                return False
        return True

    def commands(registry, state, ter, expose, config, components,
                 errors, execute, authorize):
        names = register(registry, errors, state, ter, expose)
        if "#SETUPS" in config["state"]["bindings"]:
            registry.register_source("/system/library/commands/import/code.py",
                                     import_code.bind(errors, state, root), effect="write")
        return names

    # No selected durable TER definition source yet. An empty definition
    # set is explicit for this profile, not a recovery implementation.
    return Boot("CP", str(root), ("$SQLITE", "$MEM", "#SETUPS"), (), "$SQLITE",
                {"mem": (mem, ("storage", "navigation", "atomic_tree")),
                 "sqlite": (open_sqlite, ("storage", "navigation", "atomic_tree"))},
                None, lambda state, components: ({}, {}, {}),
                dependencies, contextual_command_setup=commands,
                adapter_interfaces={"atomic_tree": ("replace_tree",)})


def _diagnostic(error):
    print("ERROR " + error.record["code"] + ": " + error.record["message"],
          file=sys.stderr, flush=True)


def console(boot, fd, interactive=False):
    """One runtime thread; nonblocking POSIX line ingress and bounded buffer."""
    buffer = b""
    eof = False
    failed = False
    print("AIGMos 1.9 | CP local | Ctrl-D to exit", flush=True)
    if interactive:
        print("CS> ", end="", flush=True)
    while True:
        result = boot.step()
        if isinstance(result, Error):
            _diagnostic(result)
            failed = True

        if b"\n" in buffer:
            raw, buffer = buffer.split(b"\n", 1)
        elif eof:
            if not buffer:
                break
            raw, buffer = buffer, b""
        else:
            if len(buffer) > MAX_LINE_BYTES:
                print("ERROR: CS input exceeds local line limit", file=sys.stderr)
                return 1
            ready, _, _ = select.select([fd], [], [], POLL_SECONDS)
            if ready:
                chunk = os.read(fd, 4096)
                if chunk:
                    buffer += chunk
                else:
                    eof = True
            continue

        if len(raw) > MAX_LINE_BYTES:
            print("ERROR: CS input exceeds local line limit", file=sys.stderr)
            return 1
        try:
            line = raw.decode("utf-8").rstrip("\r")
        except UnicodeError:
            print("ERROR: Invalid UTF-8 CS input", file=sys.stderr)
            failed = True
        else:
            if line.strip():
                outcome = boot.execute(line)
                print(outcome.cso(), flush=True)
                if outcome.is_failure():
                    _diagnostic(outcome.error)
                    failed = True
        if interactive:
            print("CS> ", end="", flush=True)
    return int(failed)


def main(argv=None):
    parser = argparse.ArgumentParser(description="AIGMos 1.9 local CP runtime")
    parser.add_argument("--root", default=str(SOURCE_ROOT),
                        help="Installation root containing config.json and optional boot.cs")
    args = parser.parse_args(argv)
    if os.name != "posix":
        print("ERROR: This local CP console currently requires POSIX stdin",
              file=sys.stderr)
        return 1
    boot = None
    status = 1
    try:
        boot = build(args.root)
        boot.start()
        status = console(boot, sys.stdin.fileno(), sys.stdin.isatty())
    except KeyboardInterrupt:
        status = 130
    except Error as error:
        _diagnostic(error)
    except (OSError, ValueError):
        print("ERROR: Local runtime composition or console failed", file=sys.stderr)
    finally:
        if boot is not None:
            try:
                boot.close()
            except Error as error:
                _diagnostic(error)
                status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
