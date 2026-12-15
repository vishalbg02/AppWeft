"""Serve an authenticated dashboard on this machine only."""

import json
import secrets
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .api import invoke


def dashboard(bridge, port):
    token = secrets.token_urlsafe(32)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send(self, code, payload, mime="application/json"):
            self.send_response(code)
            self.send_header("Content-Type", mime + "; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
            )
            self.end_headers()
            self.wfile.write(payload)

        def valid_host(self):
            return self.headers.get("Host") == host

        def do_GET(self):
            pages = {
                "/": ("index.html", "text/html"),
                "/ui.js": ("ui.js", "text/javascript"),
                "/ui.css": ("ui.css", "text/css"),
            }
            if not self.valid_host() or self.path not in pages:
                return self.send(404, b"{}")
            name, mime = pages[self.path]
            self.send(200, (Path(__file__).parent / "static" / name).read_bytes(), mime)

        def do_POST(self):
            if (
                not self.valid_host()
                or self.path != "/api"
                or self.headers.get("Origin") != "http://" + host
                or not secrets.compare_digest(
                    self.headers.get("Authorization", "").encode(),
                    ("Bearer " + token).encode(),
                )
            ):
                return self.send(
                    403, b'{"error":"Open the dashboard from App Weft again."}'
                )
            try:
                size = int(self.headers["Content-Length"])
                if not 0 < size < 2_000_000:
                    raise ValueError("Invalid request size")
                req = json.loads(self.rfile.read(size))
                if req["tool"] == "workspace":
                    result = {"name": bridge.root.name, "path": str(bridge.root)}
                else:
                    result = invoke(bridge, req["tool"], req.get("params", {}))
                self.send(200, json.dumps(result).encode())
            except Exception as exc:  # noqa: BLE001 - return API and validation failures as JSON
                self.send(400, json.dumps({"error": str(exc)[:1200]}).encode())

    http = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    host = f"127.0.0.1:{http.server_port}"
    return http, "http://" + host + "/#" + token


def serve(bridge, port, no_open):
    http, url = dashboard(bridge, port)
    with http:
        print(url, flush=True)
        if not no_open:
            webbrowser.open(url)
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass
