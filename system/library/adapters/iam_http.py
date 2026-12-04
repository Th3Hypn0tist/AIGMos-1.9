# deps: []
# libs: []
# target: CP
"""Explicit external IAM login adapter; level 3 only for this composition.

Protocol authority: IAM php-light 1.1 at 259f2c604d556601985ba42c0818d1297fcce749.
Client reference: LMTS lmts/services/auth.py at
659921bcbdedd56fc45cdc607dd1cf80c6def0ea (iam.light 1.0).
No registration, management, group inference, or application rights.
Only local IAM may bind the verified external identity to a local subject.
"""
import json
import ipaddress
from urllib.parse import urlencode
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError

API_PATH = "/iam/api"
CONTRACT = "iam.light"
VERSION = "1.1"
MAX_RESPONSE = 65536


class AuthenticationError(RuntimeError):
    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _identifier(value):
    return (type(value) is str and bool(value)
            and not any(c.isspace() or c in "\x00*" for c in value))


def _token(value):
    return (type(value) is str and 0 < len(value) <= 1024
            and all(c in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_" for c in value))


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate response key")
        result[key] = value
    return result


def parent_api(host):
    """Only a provisioned IP or DNS hostname; the API path is invariant."""
    if type(host) is not str or not host or host != host.strip():
        raise ValueError("Invalid IAM parent host")
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        labels = host.split(".")
        if (len(host) > 253 or not all(0 < len(label) <= 63
                and label[0] != "-" and label[-1] != "-"
                and all(c in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-"
                        for c in label) for label in labels)
                or all(c in "0123456789." for c in host)):
            raise ValueError("Expected IP address or DNS hostname")
        authority = host.lower()
    else:
        if "%" in host:
            raise ValueError("Scoped IP addresses are unsupported")
        authority = "[" + str(address) + "]" if address.version == 6 else str(address)
    return "https://" + authority + API_PATH


class IAMHTTPClient:
    def __init__(self, domain, timeout=15, transport=None, *, host):
        if not _identifier(domain) or type(timeout) is not int or timeout <= 0:
            raise ValueError("Explicit IAM domain and positive timeout required")
        if transport is not None and not callable(transport):
            raise ValueError("Invalid IAM transport")
        self._base_url = parent_api(host)
        self._domain = domain
        self._timeout = timeout
        self._transport = transport

    def _request(self, method, path, payload=None, token=None):
        if token is not None and not _token(token):
            raise AuthenticationError("Invalid IAM session token")
        url = self._base_url + path
        try:
            if self._transport is not None:
                result = self._transport(method, url, payload, token)
            else:
                headers = {"Accept": "application/json", "User-Agent": "AIGMos/iam.light"}
                data = None
                if payload is not None:
                    headers["Content-Type"] = "application/json"
                    data = json.dumps(payload).encode("utf-8")
                if token is not None:
                    headers["Authorization"] = "Bearer " + token
                request = Request(url, data=data, headers=headers, method=method)
                with build_opener(_NoRedirect()).open(request, timeout=self._timeout) as response:
                    raw = response.read(MAX_RESPONSE + 1)
                    if len(raw) > MAX_RESPONSE:
                        raise AuthenticationError("IAM response too large")
                result = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_pairs)
        except HTTPError as error:
            status = error.code
            error.close()
            raise AuthenticationError("IAM HTTP request rejected", status) from None
        except AuthenticationError:
            raise
        except Exception:
            raise AuthenticationError("IAM transport or response failure") from None
        if (type(result) is not dict or result.get("ok") is not True
                or result.get("contract") != CONTRACT or result.get("version") != VERSION):
            raise AuthenticationError("IAM response contract mismatch or rejection")
        return result

    @staticmethod
    def _identity(result):
        user = result.get("user")
        if (result.get("auth_level") != "light" or type(user) is not dict
                or not _identifier(user.get("id"))
                or user.get("status") != "active"
                or type(user.get("username")) is not str
                or not user["username"]
                or type(user.get("verified")) is not bool):
            raise AuthenticationError("IAM identity invalid or inactive")
        # Deliberately do not project tier, roles, groups or permissions.
        return {"parent_id": user["id"], "username": user["username"],
                "verified": user["verified"]}

    def login(self, username, password):
        if (type(username) is not str or not username.strip()
                or len(username.encode("utf-8")) > 32
                or type(password) is not str or not password
                or len(password.encode("utf-8")) > 1024):
            raise AuthenticationError("Invalid IAM login input")
        result = self._request("POST", "/login.php",
                               {"username": username.strip(), "password": password,
                                "domain": self._domain})
        identity = self._identity(result)
        token = result.get("token")
        expiry = result.get("expires_at")
        if not _token(token) or type(expiry) is not str or not expiry:
            raise AuthenticationError("IAM session incomplete")
        return {"identity": identity, "token": token, "expires_at": expiry}

    def me(self, token):
        if not _token(token):
            raise AuthenticationError("Invalid IAM session token")
        return self._identity(self._request(
            "GET", "/me.php?" + urlencode({"domain": self._domain}), token=token))

    def logout(self, token):
        if not _token(token):
            raise AuthenticationError("Invalid IAM session token")
        self._request("POST", "/logout.php", token=token)
