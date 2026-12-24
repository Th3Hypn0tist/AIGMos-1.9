# deps: []
# libs: ["ERROR", "WEB_PUBLIC_ASSETS"]
# target: CP
"""Explicit WebEngine public transport (UNLOCKED).

HC.EXPOSE owns lifecycle. HTTP serves only preselected public assets; no CS,
DWH/STATE, Python execution, credential handling or filesystem routing.
Protected composition must use a separate selected authenticated ingress.
"""
import ipaddress
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from system.lib.web_public_assets import validate_public_assets, MAX_ASSET_BYTES

DEFAULT_PORT = 80
_HTML = "text/html; charset=utf-8"
_JS = "text/javascript; charset=utf-8"
_CSS = "text/css; charset=utf-8"

# Explicit public library surface, independent of source checkout contents.
# No tests, contracts, configuration, backups, user files or symlink traversal
# by an HTTP request. This snapshot follows WebLayoutMONO's public URLs.
_ENGINE = (
    "webengine.js", "core/access.js", "core/actions.js",
    "core/composition.js", "core/content.js", "core/dwh.js",
    "core/identity.js", "core/instance-root.js",
    "core/metamodule-catalog.js", "core/panel-layout.js",
    "core/projector-id.js", "core/projector-resolver.js",
    "core/renderer.js", "core/site-tree-projections.js", "core/site-tree.js",
)
_GUI = ("webgui.js", "core/dom-structure.js", "core/theme.js")
_STYLE = ("style.css", "webengine.css", "webgui.css", "themes/dark.css",
          "themes/light.css", "tokens/base.css")
_INDEX = b"""<!doctype html>
<html lang="en" data-theme="dark"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>AIGMos WebEngine</title><link rel="stylesheet" href="/style/style.css">
<script type="module" src="/lib/webengine/front.js"></script>
</head><body class="we-shell"><main class="we-main"><div class="we-page">
<h1>AIGMos WebEngine</h1><p id="engine-status" role="status">Loading WebEngine...</p>
<p>No public MetaModule page selected for this instance.</p>
</div></main></body></html>"""
_FRONT = b"""import { WEBENGINE_VERSION } from './webengine.js';
document.getElementById('engine-status').textContent =
  'WebEngine ' + WEBENGINE_VERSION + ' | public transport active';
"""



def public_assets(source_root, selected_pages=None):
    """Compose the public library and explicitly selected MetaModule assets.

    selected_pages is trusted build/host input, not a dynamic directory,
    client parameter or permission grant. Protected projections are not assets.
    Multiple page URLs may coexist; the host selects any root page explicitly.
    """
    base = Path(source_root) / "system/library/WebLayoutMONO"
    assets = {"/": (_HTML, _INDEX), "/lib/webengine/front.js": (_JS, _FRONT)}
    for directory, prefix, names, mime in (
        ("WebEngine", "/lib/webengine/", _ENGINE, _JS),
        ("WebGUI", "/lib/webgui/", _GUI, _JS),
        ("WebGUI", "/lib/webgui/", ("themes/default.css",), _CSS),
        ("Style", "/style/", _STYLE, _CSS),
    ):
        for name in names:
            with (base / directory / name).open("rb") as stream:
                assets[prefix + name] = (mime, stream.read(MAX_ASSET_BYTES + 1))
    if selected_pages is not None:
        for path, row in validate_public_assets(selected_pages).items():
            if path != "/" and (path in assets or path.startswith(("/lib/", "/style/"))):
                raise ValueError("Reserved WebEngine public route")
            assets[path] = row
    return validate_public_assets(assets)


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _reply(self, status, mime, body):
        self.close_connection = True
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; script-src 'self'; style-src 'self'; "
                         "connect-src 'self'; object-src 'none'; frame-ancestors 'none'; "
                         "base-uri 'none'; form-action 'none'")
        self.send_header("Connection", "close")
        self.end_headers()
        if getattr(self, "command", None) != "HEAD":
            self.wfile.write(body)

    def send_error(self, code, message=None, explain=None):
        self._reply(code, "text/plain; charset=utf-8", b"Request rejected")

    def _read(self):
        # This is public HTTP, never an authenticated or CS transport.
        if (self.headers.get_all("Authorization") or
                self.headers.get_all("Transfer-Encoding") or
                self.headers.get_all("Content-Length")):
            return self.send_error(400)
        request = self.requestline.split()
        if len(request) != 3 or request[1] != self.path:
            return self.send_error(400)
        asset = self.server.assets.get(self.path)
        if asset is None:
            return self.send_error(404)
        self._reply(200, *asset)

    do_GET = _read
    do_HEAD = _read

    def do_POST(self):
        self.send_error(405)


class _Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def get_request(self):
        connection, address = super().get_request()
        connection.settimeout(2.0)
        return connection, address

    def handle_error(self, request, client_address):
        pass


class WebEngineBinding:
    """One public WebEngine endpoint. Does not start until Expose starts it."""
    def __init__(self, source_root, bind_ip, port, errors, selected_pages=None):
        if (type(bind_ip) is not str or ipaddress.ip_address(bind_ip).version != 4
                or type(port) is not int or not 1 <= port <= 65535):
            raise ValueError("Invalid WebEngine endpoint")
        self._source, self._bind, self._port = source_root, bind_ip, port
        self._errors = errors
        self._pages = None if selected_pages is None else validate_public_assets(selected_pages)
        self._server = self._thread = None

    def declared_endpoint(self):
        return {"bind_ip": self._bind, "port": self._port, "transport": "tcp",
                "scheme": "http", "service": "webengine", "authenticated": False}

    def start(self):
        if self._server is not None:
            self._errors.fail("WEBENGINE_LIFECYCLE", "WebEngine already active", "EXPOSE")
        try:
            assets = public_assets(self._source, self._pages)
        except (OSError, ValueError):
            self._errors.fail("WEBENGINE_ASSETS", "Selected public WebEngine assets unavailable", "EXPOSE")
        try:
            server = _Server((self._bind, self._port), _Handler)
        except OSError:
            self._errors.fail("WEBENGINE_BIND", "WebEngine HTTP bind failed; check the selected endpoint", "EXPOSE")
        server.assets = assets
        self._server = server
        thread = threading.Thread(target=server.serve_forever,
                                  kwargs={"poll_interval": 0.05}, daemon=True,
                                  name="webengine:" + str(self._port))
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
