# deps: []
# libs: ["REST"]
# target: CP
"""Explicit local CP REST listener, cooperative and non-threaded.

No TLS, remote bind, CORS or authentication in this development package.
The named Expose binding is independent of its TCP port. Authenticated
Expose is a separate work package; never bind this listener remotely.
"""
from http.server import BaseHTTPRequestHandler, HTTPServer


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
        hosts = ("127.0.0.1:" + str(port), "localhost:" + str(port))
        host = self.headers.get_all("Host") or []
        origin = self.headers.get_all("Origin") or []
        if (len(host) != 1 or host[0] not in hosts
                or (origin and origin != ["http://" + host[0]])):
            return self._reply(mapping.reject(403, "REST_ORIGIN"))
        raw = self.requestline.split()
        if len(raw) != 3 or raw[1] != self.path:
            return self._reply(mapping.reject(400, "REST_PATH"))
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
        self._reply(mapping.handle(self.command, self.path, body,
                                   types[0] if len(types) == 1 else None))

    do_GET = _handle
    do_POST = _handle


class _Server(HTTPServer):
    allow_reuse_address = True

    def get_request(self):
        connection, address = super().get_request()
        connection.settimeout(1.0)
        return connection, address

    def handle_error(self, request, client_address):
        # Transport failures are recorded without a traceback or peer data.
        self.mapping.reject(400, "REST_HTTP")


class LocalRESTBinding:
    def __init__(self, mapping, port):
        if type(port) is not int or not 1 <= port <= 65535:
            raise ValueError("Invalid REST port")
        self._mapping = mapping
        self._port = port
        self._server = None

    def start(self):
        if self._server is not None:
            raise ValueError("REST already active")
        server = _Server(("127.0.0.1", self._port), _Handler)
        server.mapping = self._mapping
        server.timeout = 0
        self._server = server

    def endpoint(self):
        if self._server is not None:
            return {"bind_ip": "127.0.0.1", "port": self._port,
                    "transport": "tcp", "mode": self._mapping.mode}

    def step(self):
        if self._server is not None:
            self._server.handle_request()

    def close(self):
        server = self._server
        self._server = None
        if server is not None:
            server.server_close()
