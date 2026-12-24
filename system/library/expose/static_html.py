# deps: []
# libs: ["ERROR"]
# target: CP
"""1.8 web_static HTTP serving, migrated into selected HC.EXPOSE lifecycle.

Original: new/system/runtime/web_static.py and lib/contracts/native_io.py.
A dedicated public root replaces the old web/gui fallback. No global
server singleton, dynamic execution, STATE, CS ingress or directory listing.
"""
import ipaddress
import mimetypes
import os
import stat
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit, quote

DEFAULT_PORT = 80
DEFAULT_BIND = "127.0.0.1"
_DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW


def identity(port):
    return ">static:" + str(port)


def options(expose):
    if type(expose) is not dict or set(expose) - {"static", "boot_order"}:
        raise ValueError("Invalid local Expose configuration")
    result = None
    if "static" in expose:
        config = expose["static"]
        if type(config) is not dict or set(config) - {"port", "bind_ip"}:
            raise ValueError("Invalid static configuration")
        port = config.get("port", DEFAULT_PORT)
        bind = config.get("bind_ip", DEFAULT_BIND)
        if (type(port) is not int or not 1 <= port <= 65535
                or type(bind) is not str or ipaddress.ip_address(bind).version != 4):
            raise ValueError("Invalid static endpoint")
        result = (bind, port)
    if "boot_order" in expose:
        order = expose["boot_order"]
        allowed = [] if result is None else [identity(result[1])]
        if type(order) is not list or order not in ([], allowed):
            raise ValueError("Invalid static boot order")
    return result


def instance_options(expose):
    """Selected instance catalog. Legacy single-static documents remain valid."""
    if type(expose) is not dict:
        raise ValueError("Invalid local Expose configuration")
    if "instances" not in expose:
        selected = options(expose)
        return {} if selected is None else {identity(selected[1]): selected}
    if set(expose) - {"instances", "boot_order"}:
        raise ValueError("Cannot mix legacy and instance Expose configuration")
    instances = expose["instances"]
    if type(instances) is not dict or len(instances) > 128:
        raise ValueError("Invalid Expose instances")
    result = {}
    for name, config in instances.items():
        if (type(name) is not str or not name.startswith(">") or not 1 < len(name) <= 128
                or not all(c.isascii() and (c.isalnum() or c in "._:-") for c in name[1:])
                or type(config) is not dict or set(config) - {"type", "port", "bind_ip"}
                or config.get("type") != "static"):
            raise ValueError("Unselected Expose instance")
        result[name] = options({"static": {k: v for k, v in config.items() if k != "type"}})
    order = expose.get("boot_order", sorted(result))
    if (type(order) is not list or any(type(n) is not str or n not in result for n in order)
            or len(set(order)) != len(order)):
        raise ValueError("Invalid Expose boot order")
    return result


def _public_directory(root):
    fd = os.open(root, _DIR_FLAGS)
    try:
        for part in ("library", "statichtml"):
            child = os.open(part, _DIR_FLAGS, dir_fd=fd)
            os.close(fd)
            fd = child
        return fd
    except BaseException:
        os.close(fd)
        raise


def _open_public(root, parts):
    """Keep the original root boundary; open relative to directory handles.

    Dedicated public files need no extension allowlist. Reject dotfiles,
    symlinks, hard-link aliases and nonregular objects instead.
    """
    fd = _public_directory(root)
    try:
        for part in parts[:-1]:
            child = os.open(part, _DIR_FLAGS, dir_fd=fd)
            os.close(fd)
            fd = child
        if parts:
            child = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                            dir_fd=fd)
            os.close(fd)
            fd = child
        info = os.fstat(fd)
        if stat.S_ISDIR(info.st_mode):
            return fd, info, True
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError("Not a public regular file")
        return fd, info, False
    except BaseException:
        os.close(fd)
        raise


class _Handler(SimpleHTTPRequestHandler):
    server_version = "AIGMosStatic/1"

    def log_message(self, format, *args):
        pass

    def list_directory(self, path):
        self.send_error(404)
        return None

    def send_head(self):
        fd = None
        try:
            url = urlsplit(self.path)
            decoded = unquote(url.path, errors="strict")
            if (url.scheme or url.netloc or not decoded.startswith("/")
                    or "\\" in decoded or any(ord(c) < 32 or ord(c) == 127 for c in decoded)):
                raise ValueError("Invalid static path")
            parts = [part for part in decoded.split("/") if part]
            if any(part.startswith(".") for part in parts):
                raise ValueError("Protected static path")
            fd, info, directory = _open_public(self.server.installation_root, parts)
            if directory:
                if not url.path.endswith("/"):
                    location = quote("/" + "/".join(parts), safe="/") + "/"
                    if url.query:
                        location += "?" + url.query
                    if any(ord(c) < 32 or ord(c) == 127 for c in location):
                        raise ValueError("Invalid redirect")
                    self.send_response(301)
                    self.send_header("Location", location)
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return None
                child = os.open("index.html", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                                dir_fd=fd)
                os.close(fd)
                fd = child
                info = os.fstat(fd)
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise ValueError("Invalid index")
                name = "index.html"
            else:
                name = parts[-1]
            handle = os.fdopen(fd, "rb")
            fd = None
        except (OSError, ValueError, UnicodeError):
            self.send_error(404)
            return None
        finally:
            if fd is not None:
                os.close(fd)
        try:
            self.send_response(200)
            self.send_header("Content-Type", mimetypes.guess_type(name)[0] or
                             "application/octet-stream")
            self.send_header("Content-Length", str(info.st_size))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            return handle
        except BaseException:
            handle.close()
            raise

    def do_POST(self):
        self.send_error(405)


class _StaticHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def get_request(self):
        connection, address = super().get_request()
        connection.settimeout(2.0)
        return connection, address

    def handle_error(self, request, client_address):
        pass


class StaticHTMLBinding:
    """Transport instance only; service ownership and start time in Expose."""
    def __init__(self, root, bind_ip, port, errors):
        self._root, self._bind, self._port = root, bind_ip, port
        self._errors = errors
        self._server = self._thread = None

    def declared_endpoint(self):
        return {"bind_ip": self._bind, "port": self._port, "transport": "tcp",
                "scheme": "http", "service": "static"}

    def start(self):
        if self._server is not None:
            self._errors.fail("STATIC_LIFECYCLE", "Static listener already active", "EXPOSE")
        try:
            fd = _public_directory(self._root)
            os.close(fd)
        except OSError:
            self._errors.fail("STATIC_ROOT", "library/statichtml must be a real directory", "EXPOSE")
        try:
            server = _StaticHTTPServer((self._bind, self._port), _Handler)
        except OSError:
            self._errors.fail("STATIC_BIND", "Static HTTP bind failed", "EXPOSE")
        server.installation_root = self._root
        self._server = server
        thread = threading.Thread(target=server.serve_forever,
                                  kwargs={"poll_interval": 0.05}, daemon=True,
                                  name="static:" + str(self._port))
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


def bindings(root, expose, errors):
    return {name: StaticHTMLBinding(root, bind_ip, port, errors)
            for name, (bind_ip, port) in instance_options(expose).items()}
