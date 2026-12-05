"""Opt-in owner-target PostgreSQL smoke; never executed by test all.

Operator provisions a disposable test relation first. This tool performs
writes only with an explicit --write flag, and never creates/drops data
or schemas. The unique test key is checked before use and removed after
successful verification. Do not select production CW/source tables.
"""
import argparse
import sys
import uuid
from system.library.adapters.psql import create_adapter


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dsn-env", required=True)
    parser.add_argument("--database", required=True)
    parser.add_argument("--schema", required=True)
    parser.add_argument("--table", required=True)
    parser.add_argument("--key-column", required=True)
    parser.add_argument("--value-column", required=True)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    adapter = None
    key = "aigmos_smoke_" + uuid.uuid4().hex
    created = False
    try:
        adapter = create_adapter(args.dsn_env, args.database, args.schema,
                                 args.table, args.key_column, args.value_column,
                                 writable=args.write)
        if adapter.get_entry(key) != (False, None):
            raise RuntimeError("Unexpected existing smoke key")
        if args.write:
            adapter.set(key, {"typed": [None, False, 0, "OK", "ERROR"]})
            created = True
            if adapter.get_entry(key) != (True, {"typed": [None, False, 0, "OK", "ERROR"]}):
                raise RuntimeError("Smoke value mismatch")
            adapter.delete(key)
            created = False
            if adapter.get_entry(key) != (False, None):
                raise RuntimeError("Smoke cleanup failed")
        print("PSQL LIVE | OK | " + ("read/write/delete" if args.write else "read-only"))
        return 0
    except Exception:
        print("PSQL LIVE | ERROR | no retry; inspect protected local diagnostics")
        if args.write:
            print("Check disposable relation for possible smoke key: " + key)
        return 1
    finally:
        if adapter is not None:
            try:
                adapter.close()
            except Exception:
                print("PSQL LIVE | close failed")
                raise SystemExit(1)


if __name__ == "__main__":
    sys.exit(main())
