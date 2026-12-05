# deps: ["BOOT", "HC.CS", "HC.EXPOSE", "IAM", "AC", "MEM"]
# libs: ["ERROR", "EXP", "REST"]
# target: CP
"""Native authenticated ingress tests; no remote service required."""
import json
from system.boot import Boot
from system.cm.iam.engine import IAM
from system.cm.accesscore.engine import AccessCore
from system.cm.accesscore.boundary import AccessBoundary
from system.library.adapters.mem import create_adapter as mem
from system.library.commands.basic import register
from system.lib.expressions import Expressions
from system.library.expose.rest import AuthenticatedRest
from system.library.expose.rest_http_cp import LocalRESTBinding, AuthenticatedRESTBinding
from system.lib.contracts.errors import Error


def fixture(enabled=True):
    config = {"state": {"bindings": {"$MEM": {"adapter": "mem", "config": {}},
                                     "#REST": {"adapter": "mem", "config": {}}},
                        "backend": "mem", "structured": True},
              "event": {"capacity": 4}, "runner": {"capacity": 4},
              "ac": {"enabled": enabled},
              "exp": {"source": "fixture", "path": "definitions"}}
    definitions = {"REST:value": "get $value", "REST:cart": "get #REST:cart",
                   "REST:mutate": "set $value 9", "REST:private": "get $private"}
    sessions = {"token-a": "a", "token-b": "b"}
    result = {}

    def access_setup(root, components, state, errors):
        iam = IAM({"users": {"a": {"groups": []}, "b": {"groups": []}},
                   "groups": {}}, sessions.get, lambda snapshot: True)
        ac = AccessCore("local", {
            "commands": {"get": {"execute": {"all": True}},
                         "set": {"execute": {"all": True}}},
            "resources": {"?REST:value": {"read": {"all": True}},
                          "?REST:cart": {"read": {"user": ["a"]}},
                          "?REST:mutate": {"read": {"all": True}},
                          "?REST:private": {"read": {"all": True}},
                          "$value": {"read": {"all": True}, "write": {"all": True}},
                          "#REST:cart": {"read": {"user": ["a"]},
                                         "write": {"user": ["a"]}},
                          "#REST:plain": {"write": {"user": ["a"]}}}},
            iam.resolve, lambda resource: (resource,), lambda *args: "allow")
        boundary = AccessBoundary(ac, errors)
        result["ac"] = ac
        result["boundary"] = boundary
        return boundary, boundary.guarded_state(
            state, lambda mount, key: key if mount == "$MEM" else mount + ":" + key)

    def contextual(registry, state, ter, expose, root, components, errors, execute, authorize):
        exp = Expressions(root["exp"], {"fixture": lambda path: definitions.get},
                          execute, authorize, lambda address: address, errors)
        return register(registry, errors, state, ter, expose, exp)

    def expose_setup(root, components, errors, ingress, restricted, authenticated):
        mapping = AuthenticatedRest("#", restricted, errors, authenticated,
                                    ingress, lambda address: address[1:] in definitions)
        result["mapping"] = mapping
        return {}

    def restore(state, components):
        state.set("$value", False)
        state.set("$private", "secret-marker")
        return {}, {}, {}

    boot = Boot("CP", ".", ("$MEM", "#REST"), (), "$MEM",
                {"mem": (mem, ("storage", "navigation"))}, None,
                restore, lambda *args: True,
                reader=lambda path: json.dumps(config), script_reader=lambda root: None,
                access_setup=access_setup, persist_activation=lambda *args: True,
                contextual_command_setup=contextual,
                authenticated_expose_setup=expose_setup)
    boot.start()
    return boot, result, sessions


def test_admission():
    boot, result, sessions = fixture()
    rest = result["mapping"]
    try:
        for credential in (None, "", "a", "unknown", "token-a\n", "a" * 1025):
            assert rest.handle("GET", "/rest/value", credential=credential)[0] == 401
        assert rest.handle("GET", "/rest/value", credential="token-a") == (200, b"false")
        assert rest.handle("GET", "/rest/value", credential="token-b") == (200, b"false")
        assert rest.handle("GET", "/rest/private", credential="token-a")[0] == 403
        assert rest.handle("GET", "/rest/mutate", credential="token-a")[0] == 500
        assert boot.execute("get $value", "token-a").value is False
        assert rest.handle("GET", "/rest/cart", credential="token-b")[0] == 403
        sessions.pop("token-a")
        assert rest.handle("GET", "/rest/value", credential="token-a")[0] == 401
        assert rest.handle("GET", "/rest/value", credential="token-b") == (200, b"false")
        assert "token-a" not in str(boot.errors())
    finally:
        boot.close()
    assert rest.handle("GET", "/rest/value", credential="token-b")[0] == 401


def test_post():
    boot, result, sessions = fixture()
    rest = result["mapping"]
    try:
        assert rest.handle("POST", "/rest/cart", b"1", "application/json", "token-b")[0] == 403
        assert boot.execute("get #REST:cart", "token-a").is_failure()
        assert rest.handle("POST", "/rest/cart", b"null", "application/json", "token-a") == (200, b"null")
        assert rest.handle("POST", "/rest/plain", b"0", "application/json", "token-a") == (204, b"")
        policy = result["ac"].snapshot()
        policy["resources"]["#REST:cart"].pop("write")
        result["ac"].replace_policy(policy)
        assert rest.handle("POST", "/rest/cart", b"9", "application/json", "token-a")[0] == 403
        assert boot.execute("get #REST:cart", "token-a").value is None
        assert rest.handle("GET", "/rest/cart", credential="token-a") == (200, b"null")
    finally:
        boot.close()


def test_disabled_and_tls_selection():
    try:
        fixture(False)
    except Error as error:
        assert error.record["code"] == "BOOT_AC_EXPOSE"
    else:
        raise AssertionError("Authenticated Expose allowed with disabled AC")
    boot, result, _ = fixture()
    try:
        try:
            LocalRESTBinding(result["mapping"], 8080)
        except ValueError:
            pass
        else:
            raise AssertionError("Authenticated mapping accepted by HTTP listener")
        binding = AuthenticatedRESTBinding(result["mapping"], 8080,
                                           "/nonexistent/aigmos-cert.pem",
                                           "/nonexistent/aigmos-key.pem",
                                           ("localhost:8080",))
        try:
            binding.start()
        except OSError:
            assert binding.endpoint() is None
        else:
            raise AssertionError("Missing TLS identity accepted")
        finally:
            binding.close()
    finally:
        boot.close()


AUTH_EXPOSE_CASES = (("EXPOSE.auth_admission", test_admission),
                     ("EXPOSE.auth_post", test_post),
                     ("EXPOSE.auth_disabled_tls", test_disabled_and_tls_selection))
