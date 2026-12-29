# deps: ["BOOT", "HC.CS", "HC.EXPOSE", "MEM"]
# libs: ["ERROR", "EXP", "REST"]
# target: CP
"""Native local REST mapping, transport and lifecycle cases."""
import json
import socket
from system.boot import Boot
from system.lib.contracts.errors import Error, ErrorSystem
from system.lib.expressions import Expressions
from system.library.adapters.mem import create_adapter as mem
from system.library.commands.basic import register
from system.library.expose.rest import from_cs, AuthenticatedRest
from system.library.expose.rest_http_cp import LocalRESTBinding


def fixture(mode="#", network=False, port=None, ac=False, events=False, reserved=False):
    definitions = {"REST:value": "get $value",
                   "REST:cart:items": "get #REST:cart:items",
                   "REST:broken": "unknown",
                   "REST:mutate": "set $value 9"}
    config = {"state": {"bindings": {"$MEM": {"adapter": "mem", "config": {}}},
                        "backend": "mem", "structured": mode == "#"},
              "event": {"capacity": 4}, "runner": {"capacity": 4},
              "exp": {"source": "fixture", "path": "definitions"}}
    standard = ("$MEM", "#REST") if mode == "#" else ("$MEM",)
    if mode == "#":
        config["state"]["bindings"]["#REST"] = {"adapter": "mem", "config": {}}
    if ac:
        config["ac"] = {"enabled": True}
    result = {}

    def contextual(registry, state, ter, expose, root, components, errors, execute, authorize):
        exp = Expressions(root["exp"],
                          {"fixture": lambda path: definitions.get},
                          execute, authorize, lambda address: address, errors)
        if reserved:
            result["state"], result["ter"] = state, ter
        return register(registry, errors, state, ter, expose, exp)

    def expose_setup(root, components, errors, execute, execute_restricted):
        if mode == "$":
            mapping = from_cs(mode, execute_restricted, errors, max_body_bytes=64)
        elif reserved:
            # Trusted selected composition; the request never supplies
            # resource addresses or a command. Both listeners share TER.
            targets = {"#REST:cart:items": ("direct", "$value"),
                       "#REST:other": ("other", "$value")}
            def admit(address, event, value):
                selected_event, target = targets[address]
                if event != selected_event:
                    errors.fail("REST_CONFIG", "Wrong event", "REST")
                resources = tuple(result["state"].resource_identity(ref, "storage")
                                  for ref in (target, address))
                return result["ter"].emit_reserved(event, resources,
                    lambda: execute("set " + address + " " + json.dumps(value)))
            def mapping_for_routes():
                return from_cs("#", execute_restricted, errors, execute,
                               lambda address: address[1:] in definitions,
                               post_events={"/rest/cart/items": "direct", "/rest/other": "other"},
                               admitted_reads={"/rest/value", "/rest/cart/items"},
                               admit_post=admit)
            mapping = mapping_for_routes()
            result["other"] = mapping_for_routes()
        else:
            mapping = from_cs(mode, execute_restricted, errors, execute,
                              lambda address: address[1:] in definitions,
                              max_body_bytes=64, post_events={
                                  "/rest/cart/items":"direct", "/rest/broken":"absent"
                              } if events else None)
        result["rest"] = mapping
        return {">rest:local": LocalRESTBinding(mapping, port)} if network else {}

    def restore(*args):
        if reserved:
            return {}, {"direct": "direct", "other": "other"}, {
                "direct": ["cp #REST:cart:items $value"],
                "other": ["cp #REST:other $value"]}
        return ({}, {"direct":"direct"}, {"direct":["cp #REST:cart:items $value"]}) if events else ({}, {}, {})

    boot = Boot("CP", ".", standard, (), "$MEM",
                {"mem": (mem, ("storage", "navigation"))}, None,
                restore, lambda *args: True,
                reader=lambda path: json.dumps(config), script_reader=lambda root: None,
                contextual_command_setup=contextual, expose_setup=expose_setup,
                access_setup=(lambda *args: None) if ac else None)
    boot.start()
    return (boot, result["rest"], result["other"]) if reserved else (boot, result["rest"])


def test_dollar():
    boot, rest = fixture("$")
    try:
        boot.execute("set $value false").require_success()
        assert rest.handle("GET", "/rest/value") == (200, b"false")
        boot.execute("set $value null").require_success()
        assert rest.handle("GET", "/rest/value") == (200, b"null")
        assert rest.handle("POST", "/rest/value", b"1", "application/json")[0] == 405
        assert rest.handle("GET", "/rest/mutate")[0] == 500
        assert boot.execute("get $value").value is None
        assert boot.execute("get #REST:value").is_failure()
    finally:
        boot.close()


def test_post():
    boot, rest = fixture()
    try:
        payload = b'{"command":"set $value 9","target":"$value","x":false}'
        boot.execute("set $value 1").require_success()
        status, body = rest.handle("POST", "/rest/cart/items", payload, "application/json")
        assert status == 200 and json.loads(body) == json.loads(payload)
        assert boot.execute("get #REST:cart:items").value == json.loads(payload)
        assert boot.execute("get $value").value == 1
        assert rest.handle("GET", "/rest/cart/items") == (200, body)
        assert rest.handle("POST", "/rest/no-response", b"null", "application/json") == (204, b"")
        result = boot.execute("get #REST:no-response")
        assert result.payload_present and result.value is None
        assert rest.handle("GET", "/rest/no-response")[0] == 404
        assert rest.handle("POST", "/rest/broken", b"0", "application/json")[0] == 500
        assert boot.execute("get #REST:broken").value == 0
    finally:
        boot.close()


def test_post_event():
    boot, rest = fixture(events=True)
    try:
        boot.execute("run.start direct").require_success()
        payload = b'{"event":"not-the-bound-event"}'
        for _ in range(2):
            boot.execute('set $value "unchanged"').require_success()
            assert rest.handle("GET", "/rest/cart/items")[0] in (200, 500)
            for _ in range(5): boot.step()
            assert boot.execute("get $value").value == "unchanged"
            assert rest.handle("POST", "/rest/cart/items", payload, "application/json")[0] == 200
            assert boot.execute("get $value").value == "unchanged"
            for _ in range(5): boot.step()
            assert boot.execute("get $value").value == json.loads(payload)
        # A failed write never emits; an unavailable bound event is a hard
        # failure after the completed write, not a rollback.
        boot.execute('set $value "unchanged"').require_success()
        assert rest.handle("POST", "/rest/cart/items", b"NaN", "application/json")[0] == 400
        assert rest.handle("POST", "/rest/broken", b"7", "application/json")[0] == 500
        assert boot.execute("get #REST:broken").value == 7
        for _ in range(5): boot.step()
        assert boot.execute("get $value").value == "unchanged"
    finally:
        boot.close()


def test_reserved_post():
    boot, first, second = fixture(reserved=True)
    try:
        boot.execute("run.start direct").require_success()
        boot.execute("run.start other").require_success()
        boot.execute("set $value 0").require_success()
        assert first.handle("POST", "/rest/cart/items", b"1", "application/json") == (200, b"1")
        status, body = second.handle("POST", "/rest/other", b"2", "application/json")
        assert status == 409 and json.loads(body)["error"]["code"] == "REST_RESOURCE_BUSY"
        assert boot.execute("get #REST:other").is_failure()
        assert first.handle("POST", "/rest/cart/items", b"3", "application/json")[0] == 409
        assert boot.execute("get #REST:cart:items").value == 1
        assert boot.execute("get $value").value == 0
        for _ in range(12):
            boot.step()
        assert boot.execute("get $value").value == 1
        assert second.handle("POST", "/rest/other", b"2", "application/json") == (204, b"")
        for _ in range(12):
            boot.step()
        assert boot.execute("get $value").value == 2
    finally:
        boot.close()


def test_authenticated_reservation_boundary():
    errors = ErrorSystem()
    calls = []

    def unused(*args):
        raise AssertionError("Reserved request used ordinary write or emit")

    def admit(address, event, value, credential):
        calls.append((address, event, value, credential))
        if credential != "owner":
            errors.fail("AC_DENIED", "Denied", "AC")
        return False

    mapping = AuthenticatedRest("#", unused, errors,
                                lambda credential: credential in ("owner", "other"),
                                unused, lambda address: False,
                                post_events={"/rest/action": "action"},
                                admitted_reads=set(), admit_post=admit)
    assert mapping.handle("POST", "/rest/action", b"1", "application/json", "unknown")[0] == 401
    assert not calls
    assert mapping.handle("POST", "/rest/action", b"1", "application/json", "other")[0] == 403
    assert mapping.handle("POST", "/rest/action", b"2", "application/json", "owner")[0] == 409
    assert calls == [("#REST:action", "action", 1, "other"),
                     ("#REST:action", "action", 2, "owner")]


def test_invalid():
    boot, rest = fixture()
    try:
        for path in ("/rest", "/rest/", "/rest//x", "/rest/../x",
                     "/rest/%2e%2e/x", "/rest/#SYSTEM", "/rest/$value",
                     "/rest/x:y", "/rest/x?command=set", "/rest/x\nset",
                     "/rest/x/", "//rest/x"):
            assert rest.handle("POST", path, b"1", "application/json")[0] == 400
        for body in (b"", b"NaN", b"Infinity", b"1e999",
                     b'{"x":1,"x":2}', b'1\n2', b"\xff"):
            assert rest.handle("POST", "/rest/value", body, "application/json")[0] == 400
        assert rest.handle("POST", "/rest/value", b"1", "text/plain")[0] == 415
        assert rest.handle("POST", "/rest/value", b" " * 65, "application/json")[0] == 413
        assert rest.handle("GET", "/rest/value", b"1")[0] == 400
        assert rest.handle("DELETE", "/rest/value")[0] == 405
        assert boot.execute("get #REST:value").is_failure()
        assert boot.execute("ls #REST").value == []
    finally:
        boot.close()


def test_listener():
    # Owner target only; allocate an available loopback port, then bind.
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    boot, _ = fixture("$", network=True, port=port)

    def request(method, path, host=None, headers=b"", body=b""):
        host = host or ("127.0.0.1:" + str(port))
        with socket.create_connection(("127.0.0.1", port), timeout=2) as client:
            client.sendall((method + " " + path + " HTTP/1.1\r\nHost: " +
                            host + "\r\n").encode("ascii") + headers + b"\r\n" + body)
            for _ in range(5):
                boot.step()
            chunks = []
            while True:
                data = client.recv(4096)
                if not data:
                    break
                chunks.append(data)
        head, payload = b"".join(chunks).split(b"\r\n\r\n", 1)
        return int(head.split()[1]), payload

    try:
        boot.execute("set $value 0").require_success()
        assert request("GET", "/rest/value") == (200, b"0")
        assert request("GET", "/rest/value", "evil.example")[0] == 403
        assert request("GET", "//rest/value")[0] == 400
        assert request("GET", "/rest/value",
                       headers=b"Origin: http://evil.example\r\n")[0] == 403
        assert request("POST", "/rest/value",
                       headers=b"Content-Length: 1\r\nContent-Type: application/json\r\n",
                       body=b"1")[0] == 405
        assert boot.execute("get $value").value == 0
    finally:
        boot.close()
    with socket.socket() as probe:
        probe.settimeout(1)
        assert probe.connect_ex(("127.0.0.1", port)) != 0


def test_ac_expose_closed():
    try:
        fixture("$", ac=True)
    except Error as error:
        assert error.record["code"] == "BOOT_AC_EXPOSE"
    else:
        raise AssertionError("Unauthenticated Expose selected with AC")


REST_CASES = (("REST.dollar", test_dollar), ("REST.post", test_post),
              ("REST.post_event", test_post_event),
              ("REST.reserved_post", test_reserved_post),
              ("REST.authenticated_reservation_boundary", test_authenticated_reservation_boundary),
              ("REST.invalid", test_invalid), ("REST.listener", test_listener),
              ("REST.ac_expose_closed", test_ac_expose_closed))
