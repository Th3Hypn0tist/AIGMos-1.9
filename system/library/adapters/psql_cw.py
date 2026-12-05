# deps: []
# libs: []
# target: CP
"""Scoped PostgreSQL CW interface, DB-02. Existing KE SQL functions only.

Source: KnownledgeEngine a1b0b9b588235dc1eb3963c0cb2c66f57cf749bc,
persistence/store.py and persistence/postgresql/{schema,operations}.sql.
No DDL, generic SQL, import, model export, or raw canonical storage set.
One model per mount, with explicit database, model identity/version and
CW_CORE:1.6.0 closure. UNLOCKED implementation; no semantic validation claim.
"""
import json
import hashlib
import os
from system.library.adapters.psql import _Transaction, _encode

PIN = "CW_CORE:1.6.0"
MANIFEST = "3b712798e8a21a15c4981119188f340a335334b7"
ARTIFACTS = ("e6bc90a1d06542862296ff46ec3c8dc4dacb6fa0",
             "773db9e7bb1cfb2a9cadfe02741d077b18817e38",
             "70524fa9c7e3c23fd0650dd0a5a317208b7e06a6")


def integer(value, minimum=0, maximum=9223372036854775807):
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError("Invalid CW integer")
    return value


def string(value, maximum=4096):
    if type(value) is not str or not value or len(value) > maximum or "\x00" in value:
        raise ValueError("Invalid CW text")
    return value


def blob_sha(content):
    raw = content.encode("utf-8")
    return hashlib.sha1(("blob %d\0" % len(raw)).encode("ascii") + raw).hexdigest()


def batch(operations):
    if type(operations) is not list or not 1 <= len(operations) <= 1000:
        raise ValueError("Invalid CW batch")
    encoded = _encode(operations)
    if len(encoded.encode("ascii")) > 4194304:
        raise ValueError("CW batch exceeds limit")
    for op in operations:
        if type(op) is not dict:
            raise ValueError("Invalid CW operation")
        action = op.get("op")
        address = string(op.get("address"))
        if action in ("entity.create", "entity.update", "property.set"):
            if set(op) != {"op", "address", "data"} or type(op["data"]) is not dict:
                raise ValueError("Invalid CW operation shape")
            data = op["data"]
            if action.startswith("entity.") and data.get("id") != address:
                raise ValueError("Entity identity mismatch")
            if action == "property.set":
                string(data.get("id"))
        elif action == "entity.delete":
            if set(op) != {"op", "address"}:
                raise ValueError("Invalid CW delete")
        elif action == "property.delete":
            if set(op) != {"op", "address", "property_id"}:
                raise ValueError("Invalid CW property delete")
            string(op["property_id"])
        else:
            raise ValueError("Unknown CW operation")
    return encoded


class CWPostgreSQLAdapter(_Transaction):
    def __init__(self, connect, database, model_id, identity, version,
                 writable=False):
        self.database = string(database, 63)
        self.model_id = integer(model_id, 1)
        self._identity = string(identity)
        self._version = string(version)
        if not callable(connect) or type(writable) is not bool:
            raise ValueError("Invalid CW composition")
        self._writable = writable
        self._conn = None
        self._busy = False
        try:
            self._conn = connect()
            if self._conn.autocommit is not False:
                raise ValueError("Transactional connection required")

            def verify(cur):
                cur.execute("SELECT current_database()")
                if cur.fetchone() != (self.database,):
                    raise ValueError("CW database mismatch")
                self._model(cur)
                # Compare registered manifest and artifact contents with
                # the exact selected Git blob pins, not names or latest.
                cur.execute("SELECT manifest::text, ccf_blob_sha, types_blob_sha, "
                            "rulesets_blob_sha FROM cw.specification_sets WHERE reference=%s",
                            (PIN,))
                row = cur.fetchone()
                if row is None or tuple(row[1:]) != ARTIFACTS:
                    raise ValueError("CW specification closure mismatch")
                manifest = json.loads(row[0])
                for pin in (MANIFEST,) + ARTIFACTS:
                    cur.execute("SELECT content FROM cw.specification_artifacts "
                                "WHERE git_blob_sha=%s", (pin,))
                    artifact = cur.fetchone()
                    if artifact is None or blob_sha(artifact[0]) != pin:
                        raise ValueError("CW artifact mismatch")
                    if pin == MANIFEST and json.loads(artifact[0]) != manifest:
                        raise ValueError("CW manifest mismatch")
            self._transaction(False, verify)
        except BaseException:
            self.close()
            raise

    def _model(self, cur):
        cur.execute("SELECT m.canonical_identity, m.header->'identity'->>'version', "
                    "m.header->>'specification_ref', s.reference FROM cw.models m "
                    "JOIN cw.specification_sets s ON s.id=m.specification_set_id "
                    "WHERE m.id=%s::bigint", (self.model_id,))
        if cur.fetchone() != (self._identity, self._version, PIN, PIN):
            raise ValueError("CW model binding mismatch")

    def _revision(self, cur):
        cur.execute("SELECT cw.read_revision(%s::bigint)", (self.model_id,))
        row = cur.fetchone()
        if row is None or row[0] is None:
            raise ValueError("Live CW revision required")
        return integer(row[0])

    def _read(self, expected, sql, params):
        integer(expected)
        def operation(cur):
            cur.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
            self._model(cur)
            if self._revision(cur) != expected:
                raise ValueError("CW revision conflict")
            cur.execute(sql, (self.model_id,) + params)
            row = cur.fetchone()
            return json.loads(row[0]) if row is not None and row[0] is not None else None
        return self._transaction(False, operation)

    def revision(self):
        def operation(cur):
            self._model(cur)
            return self._revision(cur)
        return self._transaction(False, operation)

    def entity(self, expected, address):
        return self._read(expected, "SELECT cw.read_entity(%s::bigint,%s::text)::text",
                          (string(address),))

    def property(self, expected, address, key):
        return self._read(expected, "SELECT cw.read_property(%s::bigint,%s::text,%s::text)::text",
                          (string(address), string(key)))

    def list(self, expected, after=None, limit=100):
        if after is not None:
            string(after)
        return self._read(expected, "SELECT cw.list_entities(%s::bigint,%s::text,%s::integer)::text",
                          (after, integer(limit, 1, 1000)))

    def apply(self, expected, request_id, operations):
        integer(expected)
        string(request_id, 128)
        encoded = batch(operations)
        def operation(cur):
            self._model(cur)
            # cw.apply owns row locking, revision check, idempotency and
            # canonical property/link updates in one server transaction.
            cur.execute("SELECT cw.apply(%s::bigint,%s::bigint,%s::text,%s::jsonb)::text",
                        (self.model_id, expected, request_id, encoded))
            row = cur.fetchone()
            result = json.loads(row[0]) if row and row[0] is not None else None
            if (type(result) is not dict or set(result) != {"revision", "reused"}
                    or type(result["reused"]) is not bool
                    or type(result["revision"]) is not int
                    or result["revision"] != expected + 1):
                raise ValueError("Invalid CW apply result")
            return result
        return self._transaction(True, operation)


def create_adapter(dsn_env, database, model_id, identity, version, writable=False):
    if (type(dsn_env) is not str or not dsn_env
            or any(c not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_" for c in dsn_env)):
        raise ValueError("Invalid CW secret binding")
    dsn = os.environ.get(dsn_env)
    if not dsn:
        raise ValueError("CW secret unavailable")
    import psycopg
    return CWPostgreSQLAdapter(lambda: psycopg.connect(dsn, autocommit=False),
                               database, model_id, identity, version, writable)
