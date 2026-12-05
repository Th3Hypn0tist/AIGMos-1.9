"""Explicit owner-target acceptance probes for the CP foundation.

Run from repository root with PYTHONPATH=. python3 tests/foundation_live.py.
No secrets or returned resource contents are printed. No auto-discovery,
migration, fallback, or retry. CW writes require an isolated disposable
database/model and an explicitly supplied canonical operation batch.
These trusted installation probes do not replace CS/AC integration tests.
"""
import argparse
import getpass
import json
import os
import ssl
import sys
from urllib.request import Request, build_opener, HTTPSHandler
from urllib.error import HTTPError
from urllib.parse import urlsplit
from system.library.adapters.iam_http import IAMHTTPClient, _NoRedirect, _token
from system.library.adapters.psql_cw import create_adapter, batch
from system.library.expose.rest import route_suffix


def credential():
    value = getpass.getpass("IAM session token: ")
    if not _token(value):
        raise ValueError("Invalid credential")
    return value


def cw_adapter(args, writable=False):
    return create_adapter(args.dsn_env, args.database, args.model_id,
                          args.identity, args.version, writable=writable)


def read_cw(args):
    with_adapter = cw_adapter(args)
    try:
        revision = with_adapter.revision()
        entity = with_adapter.entity(revision, args.address)
        if type(entity) is not dict or entity.get("id") != args.address:
            raise ValueError("Expected canonical entity missing")
        if args.property is not None:
            prop = with_adapter.property(revision, args.address, args.property)
            if type(prop) is not dict or prop.get("id") != args.property:
                raise ValueError("Expected canonical property missing")
        print("CW READ | OK | revision=" + str(revision))
    finally:
        with_adapter.close()


def write_cw(args):
    # This is deliberately not a production KE mutation tool.
    if not args.database.startswith("aigmos_smoke_") or not args.disposable:
        raise ValueError("Explicit disposable database required")
    with open(args.operations, "rb") as stream:
        raw = stream.read(4194305)
    if len(raw) > 4194304:
        raise ValueError("Batch file too large")
    operations = json.loads(raw)
    batch(operations)
    adapter = cw_adapter(args, writable=True)
    try:
        if adapter.revision() != args.expected:
            raise ValueError("Expected starting revision mismatch")
        first = adapter.apply(args.expected, args.request_id, operations)
        if first != {"revision": args.expected + 1, "reused": False}:
            raise ValueError("Unexpected apply result")
        # Intentional idempotency probe after confirmed commit, not a
        # retry after failure or an attempt to restore the prior revision.
        replay = adapter.apply(args.expected, args.request_id, operations)
        if replay != {"revision": args.expected + 1, "reused": True}:
            raise ValueError("Unexpected replay result")
        if adapter.revision() != args.expected + 1:
            raise ValueError("Unexpected resulting revision")
        print("CW WRITE | OK | revision=" + str(args.expected + 1))
    finally:
        adapter.close()


def iam(args):
    client = IAMHTTPClient(args.domain, host=args.host)
    identity = client.me(credential())
    if identity.get("parent_id") != args.parent_id:
        raise ValueError("Unexpected parent identity")
    print("IAM SESSION | OK")


def tls(args):
    target = urlsplit(args.url)
    if (target.scheme != "https" or not target.hostname or target.username
            or target.password or target.query or target.fragment):
        raise ValueError("Explicit HTTPS REST URL required")
    route_suffix(target.path)
    context = ssl.create_default_context(cafile=args.ca_file)
    opener = build_opener(_NoRedirect(), HTTPSHandler(context=context))
    token = credential()

    def status(headers):
        request = Request(args.url, headers=headers, method="GET")
        try:
            with opener.open(request, timeout=10) as response:
                # Read a bounded response, never print resource contents.
                if len(response.read(4194305)) > 4194304:
                    raise ValueError("Response too large")
                return response.status
        except HTTPError as error:
            code = error.code
            error.close()
            return code

    if status({}) != 401:
        raise ValueError("Missing credential not rejected")
    if status({"Authorization": "Bearer " + token}) != args.expected_status:
        raise ValueError("Unexpected authorized status")
    print("HTTPS REST | OK | anonymous=401 authenticated=" + str(args.expected_status))


def add_cw(parser):
    parser.add_argument("--dsn-env", required=True)
    parser.add_argument("--database", required=True)
    parser.add_argument("--model-id", required=True, type=int)
    parser.add_argument("--identity", required=True)
    parser.add_argument("--version", required=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="probe", required=True)
    read = sub.add_parser("cw-read")
    add_cw(read)
    read.add_argument("--address", required=True)
    read.add_argument("--property")
    read.set_defaults(run=read_cw)
    write = sub.add_parser("cw-write")
    add_cw(write)
    write.add_argument("--disposable", action="store_true")
    write.add_argument("--expected", required=True, type=int)
    write.add_argument("--request-id", required=True)
    write.add_argument("--operations", required=True)
    write.set_defaults(run=write_cw)
    parent = sub.add_parser("iam")
    parent.add_argument("--host", required=True)
    parent.add_argument("--domain", required=True)
    parent.add_argument("--parent-id", required=True)
    parent.set_defaults(run=iam)
    https = sub.add_parser("tls")
    https.add_argument("--url", required=True)
    https.add_argument("--ca-file")
    https.add_argument("--expected-status", type=int, choices=(200, 403), default=200)
    https.set_defaults(run=tls)
    args = parser.parse_args()
    try:
        args.run(args)
    except Exception:
        print(args.probe.upper() + " | ERROR | no retry; inspect protected local diagnostics")
        if args.probe == "cw-write":
            print("Inspect disposable model revision and supplied request ID before further writes.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
