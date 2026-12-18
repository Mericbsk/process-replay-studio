"""Small local-only HTTP interface shared by the demo applications."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent

class Handler(BaseHTTPRequestHandler):
    def send_data(self, status, data, kind="application/json; charset=utf-8"):
        payload = data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            self.send_data(200, (ROOT / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif path in ("/app.js", "/style.css"):
            kind = "text/javascript; charset=utf-8" if path.endswith(".js") else "text/css; charset=utf-8"
            self.send_data(200, (ROOT / path[1:]).read_bytes(), kind)
        elif path == "/api/example":
            self.send_data(200, EXAMPLE)
        elif path == "/api/models" and "models" in globals():
            try:
                self.send_data(200, {"models": models()})
            except Exception as exc:
                self.send_data(503, {"error": str(exc)})
        else:
            self.send_data(404, {"error": "Not found"})

    def do_POST(self):
        if urlparse(self.path).path != "/api/run":
            self.send_data(404, {"error": "Not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 100000:
                raise ValueError("Invalid request size")
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError("Expected an object")
            self.send_data(200, run(data))
        except (ValueError, KeyError) as exc:
            self.send_data(400, {"error": str(exc)})
        except Exception as exc:
            self.send_data(503, {"error": str(exc)})

def serve():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    print(f"Open http://127.0.0.1:{args.port}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()
