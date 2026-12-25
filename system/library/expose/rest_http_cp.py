# deps: []
# libs: ["REST", "WEB_PUBLIC_ASSETS"]
# target: CP
"""Cooperative CP REST bindings: trusted local HTTP or authenticated TLS.

No CORS, threading, redirect, plain HTTP credential fallback, or inferred
identity. Authenticated binding explicitly selects IP and host authority.
"""
from http.server import BaseHTTPRequestHandler, HTTPServer
import ssl
import ipaddress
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
        if self.server.scheme == "https":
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
        if self.server.scheme == "https":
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
