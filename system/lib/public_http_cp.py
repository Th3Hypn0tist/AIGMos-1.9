# deps: []
# libs: []
# target: CP
"""Shared detached public HTTP lifecycle, independent of REST / STATE / CS."""
from http.server import ThreadingHTTPServer
import threading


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

