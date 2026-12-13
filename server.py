#!/usr/bin/env python3
"""Browser demo, single command: python3 server.py  -> http://localhost:8765"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from storyboard import generate, to_markdown, to_csv, SAMPLE_LYRICS, SAMPLE_CHARACTER, PRESETS

ROOT = Path(__file__).parent

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, body, ctype="text/html; charset=utf-8"):
        b = body.encode() if isinstance(body, str) else body
        self.send_response(200); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send((ROOT / "static/index.html").read_text(encoding="utf-8"))
        elif self.path == "/api/sample":
            self._send(json.dumps({"lyrics": SAMPLE_LYRICS, "character": SAMPLE_CHARACTER,
                                   "presets": list(PRESETS)}, ensure_ascii=False), "application/json")
        else:
            self.send_response(404); self.end_headers()
    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        rows, note = generate(data.get("lyrics", ""), data.get("character", ""),
                              data.get("preset", "武侠"), data.get("aspect", "16:9"))
        fmt = data.get("format", "json")
        if fmt == "md": self._send(to_markdown(rows), "text/markdown; charset=utf-8")
        elif fmt == "csv": self._send(to_csv(rows), "text/csv; charset=utf-8")
        else: self._send(json.dumps({"rows": rows, "note": note}, ensure_ascii=False), "application/json")

if __name__ == "__main__":
    print("Lyric MV Storyboard Helper demo: http://localhost:8765")
    HTTPServer(("127.0.0.1", 8765), H).serve_forever()
