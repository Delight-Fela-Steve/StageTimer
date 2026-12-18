"""Tiny LAN web view server.

Serves the browser view (``views/web/index.html``), the bundled fonts, and the
timer state as JSON at ``/state``, which the page polls a few times a second.
"""

import json
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

_VIEWS = Path(__file__).resolve().parent.parent / "views"
PAGE_PATH = _VIEWS / "web" / "index.html"
FONTS_DIR = _VIEWS / "theme" / "fonts"
# Font files the page may load (anything else under /fonts/ is a 404).
FONT_FILES = {"SpaceGrotesk-Regular.ttf", "SpaceGrotesk-Medium.ttf"}


def lan_ip() -> str:
    """Best-guess LAN IP address (no packets are actually sent)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


class WebServer:
    """Serves the web view in a background thread. ``engine`` is the :class:`~stagetimer.engine.Timer`."""

    def __init__(self, engine, port: int):
        self.engine = engine
        self.port = port
        self.error = None
        self._httpd = None
        self._thread = None

    @property
    def url(self) -> str:
        return f"http://{lan_ip()}:{self.port}"

    def start(self) -> bool:
        engine = self.engine
        page = PAGE_PATH.read_bytes()

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path.split("?")[0] == "/state":
                    body = json.dumps(engine.snapshot()).encode("utf-8")
                    ctype = "application/json"
                elif self.path in ("/", "/index.html"):
                    body = page
                    ctype = "text/html; charset=utf-8"
                elif self.path.startswith("/fonts/") and self.path[7:] in FONT_FILES:
                    try:
                        body = (FONTS_DIR / self.path[7:]).read_bytes()
                    except OSError:
                        self.send_error(404)
                        return
                    ctype = "font/ttf"
                else:
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        try:
            self._httpd = ThreadingHTTPServer(("0.0.0.0", self.port), Handler)
        except OSError as exc:
            self.error = str(exc)
            return False
        self._httpd.daemon_threads = True
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._thread.start()
        return True

    def stop(self):
        if self._httpd is not None:
            self._httpd.shutdown()
            self._httpd.server_close()
            self._httpd = None
