"""Local-only HTTP server on 127.0.0.1:18540."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from .core import route, demo_result
from .web import PAGE
PORT = 18540
class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json"):
        raw = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def do_GET(self):
        if self.path == "/": self._send(200, PAGE, "text/html; charset=utf-8")
        elif self.path == "/api/health": self._send(200, json.dumps({"ok": True, "agente": "ara1854", "porta": PORT}))
        elif self.path == "/api/demo": self._send(200, json.dumps(demo_result()))
        else: self._send(404, json.dumps({"error": "not found"}))
    def do_POST(self):
        if self.path != "/api/route": return self._send(404, json.dumps({"error": "not found"}))
        try:
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            self._send(200, json.dumps(route(data)))
        except Exception as exc: self._send(400, json.dumps({"error": str(exc)}))
    def log_message(self, *args): pass
def serve(port=PORT):
    print(f"ARA 1854 at http://127.0.0.1:{port} (local only)")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
