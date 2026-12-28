# deps: []
# libs: ["REST", "WEB_PUBLIC_ASSETS"]
# target: CP
"""Cooperative CP REST bindings: trusted local HTTP or authenticated TLS.

REST bindings have no CORS, threading, redirect, plain HTTP credential fallback, or inferred
identity. Authenticated binding explicitly selects IP and host authority.
"""
from http.server import BaseHTTPRequestHandler, HTTPServer, ThreadingHTTPServer
import threading
import ssl
import os
import ipaddress
import secrets
import hashlib
import time
from urllib.parse import parse_qs
from system.library.expose.rest import AuthenticatedRest, _valid_credential
from system.lib.web_public_assets import validate_public_assets


class _Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def log_message(self, format, *args):
        # No raw URL, header, credential or body logging.
        pass

    def _reply(self, result):
        status, body = result
        self.close_connection = True
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Connection", "close")
        self.end_headers()
        if body and getattr(self, "command", None) != "HEAD":
            self.wfile.write(body)

    def send_error(self, code, message=None, explain=None):
        self._reply(self.server.mapping.reject(
            405 if code == 501 else code, "REST_HTTP"))

    def _handle(self):
        mapping = self.server.mapping
        # Reject DNS rebinding and cross-origin browser requests.
        port = self.server.server_port
        hosts = self.server.allowed_hosts
        scheme = self.server.scheme
        host = self.headers.get_all("Host") or []
        origin = self.headers.get_all("Origin") or []
        if (len(host) != 1 or host[0] not in hosts
                or (origin and origin != [scheme + "://" + host[0]])):
            return self._reply(mapping.reject(403, "REST_ORIGIN"))
        raw = self.requestline.split()
        if len(raw) != 3 or raw[1] != self.path:
            return self._reply(mapping.reject(400, "REST_PATH"))
        assets = getattr(self.server, "public_assets", {})
        if self.command == "GET" and self.path in assets:
            if self.headers.get_all("Transfer-Encoding") or self.headers.get_all("Content-Length"):
                return self._reply(mapping.reject(400, "REST_BODY"))
            mime, body = assets[self.path]
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(body)
            return
        credential = None
        authorization = self.headers.get_all("Authorization") or []
        if self.server.scheme == "https" and not getattr(self.server, "share", None):
            if (len(authorization) != 1
                    or not authorization[0].startswith("Bearer ")
                    or not _valid_credential(authorization[0][7:])):
                return self._reply(mapping.reject(401, "REST_AUTH"))
            credential = authorization[0][7:]
        elif authorization:
            return self._reply(mapping.reject(400, "REST_AUTH_TRANSPORT"))
        if self.headers.get_all("Transfer-Encoding"):
            return self._reply(mapping.reject(400, "REST_BODY"))
        lengths = self.headers.get_all("Content-Length") or []
        if (len(lengths) > 1 or (lengths and
                (not lengths[0] or len(lengths[0]) > 12
                 or any(c not in "0123456789" for c in lengths[0])))):
            return self._reply(mapping.reject(400, "REST_BODY"))
        length = int(lengths[0]) if lengths else 0
        if self.command == "POST" and mapping.mode != "#":
            return self._reply(mapping.reject(405, "REST_METHOD"))
        if length > mapping.max_body_bytes:
            return self._reply(mapping.reject(413, "REST_SIZE"))
        if self.command == "GET" and length:
            return self._reply(mapping.reject(400, "REST_BODY"))
        types = self.headers.get_all("Content-Type") or []
        if self.command == "POST" and (types != ["application/json"] or not lengths):
            return self._reply(mapping.reject(
                415 if types != ["application/json"] else 400, "REST_BODY"))
        body = self.rfile.read(length) if length else b""
        if len(body) != length:
            return self._reply(mapping.reject(400, "REST_BODY"))
        content_type = types[0] if len(types) == 1 else None
        if self.server.scheme == "https" and not getattr(self.server, "share", None):
            self._reply(mapping.handle(self.command, self.path, body,
                                       content_type, credential=credential))
        else:
            self._reply(mapping.handle(self.command, self.path, body, content_type))

    do_GET = _handle
    do_POST = _handle


class _Server(HTTPServer):
    allow_reuse_address = True

    def get_request(self):
        connection, address = super().get_request()
        connection.settimeout(1.0)
        if self.scheme == "https":
            try:
                connection = self.tls.wrap_socket(connection, server_side=True)
            except BaseException:
                connection.close()
                raise
        return connection, address

    def handle_error(self, request, client_address):
        # Transport failures are recorded without a traceback or peer data.
        self.mapping.reject(400, "REST_HTTP")


class LocalRESTBinding:
    def __init__(self, mapping, port, public_assets=None, service=None):
        if isinstance(mapping, AuthenticatedRest):
            raise ValueError("Authenticated REST requires TLS")
        if type(port) is not int or not 1 <= port <= 65535:
            raise ValueError("Invalid REST port")
        self._mapping = mapping
        self._port = port
        if public_assets is not None and not callable(public_assets):
            raise ValueError("Invalid local public asset provider")
        self._asset_provider = public_assets
        self._service = service
        self._server = None

    def start(self):
        if self._server is not None:
            raise ValueError("REST already active")
        assets = validate_public_assets(self._asset_provider() if self._asset_provider else {})
        server = _Server(("127.0.0.1", self._port), _Handler)
        server.public_assets = assets
        server.mapping = self._mapping
        server.scheme = "http"
        server.allowed_hosts = ("127.0.0.1:" + str(self._port), "localhost:" + str(self._port))
        if self._port == 80:
            server.allowed_hosts += ("127.0.0.1", "localhost")
        server.timeout = 0
        self._server = server

    def declared_endpoint(self):
        if getattr(self, "_service", None) == "webengine":
            return {"bind_ip": "127.0.0.1", "port": self._port, "transport": "tcp",
                    "scheme": "http", "service": "webengine", "authenticated": False}

    def endpoint(self):
        if self._server is not None:
            return self.declared_endpoint() or {"bind_ip": "127.0.0.1", "port": self._port,
                    "transport": "tcp", "mode": self._mapping.mode}

    def step(self):
        if self._server is not None:
            self._server.handle_request()

    def close(self):
        server = self._server
        self._server = None
        if server is not None:
            server.server_close()


class ShareSession:
    """One bounded, ephemeral invitation; no STATE, IAM or CS credential."""
    def __init__(self, clock=time.monotonic, secure=True):
        self.clock = clock
        self._issued = secrets.token_hex(16)
        self.password_digest = hashlib.sha256(self._issued.encode("ascii")).digest()
        self.invite_deadline = clock() + 600
        self.session = None
        self.session_deadline = 0
        self.attempts = 0
        self.cookie = ("__Host-AIGMos-" if secure else "AIGMos-LAN-") + secrets.token_hex(8)

    def take_password(self):
        value, self._issued = self._issued, None
        return value

    def redeem(self, value):
        if (self.password_digest is None or self.clock() >= self.invite_deadline
                or self.attempts >= 8):
            return None
        self.attempts += 1
        if type(value) is not str or not value.isascii() or not secrets.compare_digest(self.password_digest, hashlib.sha256(value.encode("ascii")).digest()):
            return None
        self.password_digest = self._issued = None
        token = secrets.token_urlsafe(32)
        self.session = hashlib.sha256(token.encode("ascii")).digest()
        self.session_deadline = self.clock() + 28800
        return token

    def valid(self, cookies):
        if self.session is None or self.clock() >= self.session_deadline:
            return False
        matches = [piece.strip()[len(self.cookie)+1:]
                   for header in cookies for piece in header.split(";")
                   if piece.strip().startswith(self.cookie + "=")]
        return (len(matches) == 1 and matches[0].isascii()
                and secrets.compare_digest(self.session, hashlib.sha256(matches[0].encode("ascii")).digest()))

    def close(self):
        self.password_digest = self._issued = self.session = None


_LAN = tuple(ipaddress.ip_network(net) for net in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))


def is_lan(ip):
    address = ipaddress.ip_address(ip)
    return address.is_loopback or any(address in net for net in _LAN)


class _ShareHandler(_Handler):
    """Authenticate before any asset, history, status or action projection."""
    _login_page = (b'<!doctype html><html lang="en"><meta charset="utf-8">'
                   b'<meta name="viewport" content="width=device-width,initial-scale=1">'
                   b'<title>AIGMos Expose</title><h1>AIGMos Expose</h1>'
                   b'<form method="post" action="/_expose/login">'
                   b'<label>One-time password <input name="password" type="password" '
                   b'autocomplete="one-time-code" required maxlength="128" autofocus></label> '
                   b'<button>Connect</button></form></html>')

    def _login_response(self, status, body=b"", cookie=None):
        self.close_connection = True
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        # no-referrer serializes a native form POST Origin as null.
        # Keep the real same-origin value while suppressing cross-origin referrers.
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header("Content-Security-Policy", "default-src 'none'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.send_header("Connection", "close")
        if cookie is not None:
            self.send_header("Location", "/")
            self.send_header("Set-Cookie", self.server.share.cookie + "=" + cookie +
                             (";" + (" Secure;" if self.server.scheme == "https" else "") + " HttpOnly; SameSite=Strict; Path=/"))
        self.end_headers()
        if body:
            self.wfile.write(body)

    def _handle(self):
        share = self.server.share
        host = self.headers.get_all("Host") or []
        origin = self.headers.get_all("Origin") or []
        if self.server.visibility == "lan" and not is_lan(self.client_address[0]):
            return self._login_response(403, b"EXPOSE_PEER: Connect directly from a trusted local network.")
        if len(host) != 1 or host[0] not in self.server.allowed_hosts:
            return self._login_response(403, b"EXPOSE_HOST: Open the exact address shown in the Expose panel.")
        if origin and origin != [self.server.scheme + "://" + host[0]]:
            return self._login_response(403, b"EXPOSE_ORIGIN: Open this address directly in a local browser tab.")
        if self.command == "POST" and not origin:
            return self._login_response(403, b"EXPOSE_ORIGIN: The browser did not send its Origin header.")
        if self.path == "/_expose/login" and self.command == "POST":
            lengths = self.headers.get_all("Content-Length") or []
            if (self.headers.get_all("Transfer-Encoding") or len(lengths) != 1
                    or not lengths[0].isascii() or not lengths[0].isdigit()
                    or len(lengths[0]) > 3 or not 1 <= int(lengths[0]) <= 512
                    or self.headers.get_all("Content-Type") != ["application/x-www-form-urlencoded"]):
                return self._login_response(400)
            try:
                raw = self.rfile.read(int(lengths[0])).decode("ascii")
                fields = parse_qs(raw, strict_parsing=True, max_num_fields=1)
                if set(fields) != {"password"} or len(fields["password"]) != 1:
                    return self._login_response(400)
                token = share.redeem(fields["password"][0])
            except (ValueError, UnicodeError):
                return self._login_response(400)
            return self._login_response(303, cookie=token) if token else self._login_response(401, self._login_page)
        if not share.valid(self.headers.get_all("Cookie") or []):
            if self.command == "GET" and self.path == "/":
                return self._login_response(200, self._login_page)
            return self._login_response(401)
        return super()._handle()

    do_GET = _handle
    do_POST = _handle


class ShareableRESTBinding(LocalRESTBinding):
    """Explicit local SITE sharing; no arbitrary REST/CS or AC identity grants."""
    def __init__(self, mapping, port, public_assets, sharing):
        super().__init__(mapping, port, public_assets, service="webengine")
        self._sharing = {mode: dict(row) for mode, row in sharing.items()}
        if "public" in self._sharing:
            self._sharing["public"]["bind_ip"] = "0.0.0.0"
        self._visibility = "local"
        self._share = None
        self._invitation = None
        self._startup_stage = "selection"
        self._startup_endpoint = ""

    def prepare_share(self, visibility):
        if self._server is not None or visibility not in self._sharing:
            raise ValueError("Selected TLS sharing mode is not provisioned")
        self._visibility = visibility
        self._startup_stage = "selection"
        row = self._sharing[visibility]
        self._startup_endpoint = row.get("scheme", "https").upper() + " " + row["bind_ip"] + ":" + str(self._port)

    def startup_diagnostic(self, error):
        """Sanitized operator diagnostic; no credential, key path or raw request."""
        prefix = "Shared listener " + self._startup_endpoint + ": "
        if self._startup_stage == "bind" and isinstance(error, OSError):
            if type(error.errno) is int:
                return prefix + "socket bind failed (errno " + str(error.errno) + ": " + os.strerror(error.errno) + ")"
            return prefix + "socket bind failed"
        if self._startup_stage == "tls":
            return prefix + "TLS certificate or private key could not be loaded"
        if self._startup_stage == "site":
            record = getattr(error, "record", {})
            code = record.get("code") if type(record) is dict else None
            return prefix + "SITE projection rejected" + (" (" + code + ")" if type(code) is str and code.isascii() and code.replace("_", "").isalnum() and len(code) <= 64 else "")
        return prefix + self._startup_stage + " failed (" + type(error).__name__ + ")"

    def start(self):
        if self._visibility == "local":
            return super().start()
        row = self._sharing[self._visibility]
        scheme = row.get("scheme", "https")
        if scheme != "https" and (scheme != "http" or self._visibility != "lan"):
            raise ValueError("Unencrypted sharing is limited to LAN")
        tls = None
        if scheme == "https":
            self._startup_stage = "tls"
            tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            tls.minimum_version = ssl.TLSVersion.TLSv1_2
            tls.load_cert_chain(row["certfile"], row["keyfile"], password=lambda: "")
        hosts = row.get("hosts", [row.get("host")])
        suffix = "" if self._port == (443 if scheme == "https" else 80) else ":" + str(self._port)
        self._startup_stage = "site"
        assets = validate_public_assets(self._asset_provider())
        self._startup_stage = "invitation"
        share = ShareSession(secure=scheme == "https")
        allowed_hosts = tuple(host + suffix for host in hosts)
        self._startup_stage = "bind"
        server = _Server((row["bind_ip"], self._port), _ShareHandler)
        self._server = server
        self._startup_stage = "initialization"
        server.mapping = self._mapping
        server.scheme = scheme
        server.allowed_hosts = allowed_hosts
        server.tls = tls
        server.public_assets = assets
        server.share = share
        server.visibility = self._visibility
        server.timeout = 0
        self._server = server
        self._share = share
        self._invitation = share.take_password()
        self._startup_stage = "ready"

    def take_invitation(self):
        value, self._invitation = self._invitation, None
        return value

    def declared_endpoint(self):
        endpoint = super().declared_endpoint()
        choices = {}
        for mode, row in self._sharing.items():
            choice = {"bind_ip": row["bind_ip"], "port": self._port,
                      "scheme": row.get("scheme", "https"), "authenticated": True, "service": "webengine"}
            if "hosts" in row:
                choice["hosts"] = list(row["hosts"])
            else:
                choice["host"] = row["host"]
            if mode == "public" and "public_ip" in row:
                choice["public_ip"] = row["public_ip"]
            choices[mode] = choice
        endpoint.update(visibility=self._visibility, sharing_modes=sorted(self._sharing),
                        sharing_endpoints=choices)
        if self._visibility != "local":
            endpoint.update(choices[self._visibility])
        return endpoint

    def close(self):
        try:
            super().close()
        finally:
            if self._share is not None:
                self._share.close()
            self._share = self._invitation = None
            self._visibility = "local"


class AuthenticatedRESTBinding(LocalRESTBinding):
    """Explicit TLS server identity, bearer sessions verified by live IAM.

    TLS private key and certificate are trusted installation inputs.
    No plaintext listener is created. IPv4 only in this candidate.
    The host allowlist is explicit and independent of bind address.
    """
    def __init__(self, mapping, port, certfile, keyfile, allowed_hosts,
                 bind_ip="127.0.0.1", public_assets=None):
        if (not isinstance(mapping, AuthenticatedRest)
                or type(port) is not int or not 1 <= port <= 65535
                or type(bind_ip) is not str
                or type(allowed_hosts) not in (tuple, list) or not allowed_hosts
                or any(type(host) is not str or not host
                       or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-:"
                              for c in host) for host in allowed_hosts)
                or type(certfile) is not str or not certfile
                or type(keyfile) is not str or not keyfile):
            raise ValueError("Invalid authenticated REST binding")
        if ipaddress.ip_address(bind_ip).version != 4:
            raise ValueError("IPv4 binding required")
        self._mapping = mapping
        self._port = port
        self._bind = bind_ip
        self._hosts = tuple(allowed_hosts)
        self._certfile = certfile
        self._keyfile = keyfile
        self._assets = validate_public_assets({} if public_assets is None else public_assets)
        self._server = None

    def start(self):
        if self._server is not None:
            raise ValueError("REST already active")
        tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls.minimum_version = ssl.TLSVersion.TLSv1_2
        tls.load_cert_chain(self._certfile, self._keyfile)
        server = _Server((self._bind, self._port), _Handler)
        server.mapping = self._mapping
        server.scheme = "https"
        server.allowed_hosts = self._hosts
        server.tls = tls
        server.public_assets = self._assets
        server.timeout = 0
        self._server = server

    def declared_endpoint(self):
        return {"bind_ip": self._bind, "port": self._port,
                "transport": "tcp", "scheme": "https",
                "mode": self._mapping.mode, "authenticated": True}

    def endpoint(self):
        if self._server is not None:
            return self.declared_endpoint()


class PublicHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def get_request(self):
        connection, address = super().get_request()
        connection.settimeout(2.0)
        return connection, address

    def handle_error(self, request, client_address):
        pass


class PublicHTTPBinding:
    """Detached public HTTP lifecycle; never admits REST, STATE or CS."""
    def _start_public(self, server, service):
        self._server = server
        thread = threading.Thread(target=server.serve_forever,
                                  kwargs={"poll_interval": 0.05}, daemon=True,
                                  name=service + ":" + str(self._port))
        try:
            thread.start()
            self._thread = thread
        except BaseException:
            self.close()
            raise

    def endpoint(self):
        if self._thread is not None and self._thread.is_alive():
            return self.declared_endpoint()

    def close(self):
        server, thread = self._server, self._thread
        if server is None:
            return
        if thread is not None and thread.is_alive():
            server.shutdown()
            thread.join()
        server.server_close()
        self._server = self._thread = None

