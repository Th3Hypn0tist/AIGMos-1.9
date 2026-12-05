# AIGMos.py — first local CP runtime

Status: UNLOCKED, owner acceptance pending. This is the actual BOOT and
HardCore runtime, not development_host.py and not a production-ready full
build. Initial console is POSIX CP (e.g. Debian).

From repository root, create a local config only if one does not exist:

    cp -n development/config.local.json.example config.json
    python3 AIGMos.py

If an existing config belongs to another selected composition, do not
overwrite it. Use a separate installation root instead:

    mkdir -p local-instance
    cp -n development/config.local.json.example local-instance/config.json
    python3 AIGMos.py --root local-instance

Example commands:

    CS> $system:boot = ready
    CS> get $system:boot
    CS> set $system:count 42
    CS> ls $system
    CS> $MEM:temporary = volatile
    CS> ls >

Ctrl-D closes the instance. Restart using the same root: ordinary $system
entries persist in state.sqlite; the explicitly mounted $MEM is volatile.
Optional boot.cs in the installation root is read by existing BOOT.
Relative SQLite paths resolve against the installation root.

Local-only trusted operator selection: no AC provider, DWH, network,
Q, external adapters, test command, user extensions or implicit modules.
Active AC config fails closed; no automatic reset or silent downgrade.
Optional unselected root settings fail the local dependency gate.
TER and all other HC mechanisms are instantiated and the scheduler advances
even while the console waits; no selected persisted TER definitions yet.
A failed CS invocation remains an error; subsequent independent local
commands may execute. EOF returns nonzero if any command/scheduler failed.

The launcher validates the selected ordinary system source closure using
the existing Snapshot and dependency validator before BOOT opens storage.
The shared local_profile mapping is provisional ownership, not a second
dependency declaration or official CW validation. Checkout host files,
physical installation emission, full source/resource closure and signed
provenance are not yet covered. No external dependencies added.
The POSIX line host uses UTF-8, max 65,536 bytes per line and 10 ms idle
poll; Windows/MP entrypoints and complete View host remain open.

Native test suite remains in development_host.py, not in this runtime.
Expected total 233 (228 owner-confirmed, 2 F04.2 pending + 3 new cases).
Actual owner acceptance pending; no assistant-side tests executed.
