# AIGMos.py — first local CP runtime

Status: UNLOCKED, owner acceptance pending. This is the actual BOOT and
HardCore runtime, not development_host.py and not a production-ready full
build. Initial console is POSIX CP (e.g. Debian).

## Installation / first startup

Owner clarification (2026-12-05): the onboarding tool creates config.json.
Manual copying of the example is not the installation workflow. The example
is retained as a development/test fixture only. Do not silently generate
configuration in AIGMos.py or the ConfigLoader. The first-install onboarding
System View is not implemented yet; without its output a new instance
correctly fails with CONFIG_READ. Existing valid installations may start:

    python3 AIGMos.py

Or select an already provisioned installation root:

    python3 AIGMos.py --root local-instance

No existing configuration is overwritten or reset by normal startup.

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

## Selected setup storage (F10.1)

The development fixture now explicitly selects structured STATE and a
separate #SETUPS SQLite binding. In an already provisioned local instance,
`import.code library/setups #SETUPS` imports raw text retaining filenames.
No automatic first-boot import or configuration creation yet. The
onboarding tool remains the installation owner. See FOUNDATION_19.md.
Expected suite 237, owner execution pending.
