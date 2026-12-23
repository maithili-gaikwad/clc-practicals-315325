import json
import os
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
TASKS = [
    {"id": 1, "title": "Configure GCP Project", "status": "Completed"},
    {"id": 2, "title": "Prepare app.yaml Manifest", "status": "Completed"},
    {"id": 3, "title": "Deploy to Google App Engine", "status": "In Progress"}
]


class CloudAppHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload, status=200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path, content_type):
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self._send_file(BASE_DIR / "templates" / "index.html", "text/html; charset=utf-8")
        elif self.path == "/static/style.css":
            self._send_file(BASE_DIR / "static" / "style.css", "text/css; charset=utf-8")
        elif self.path == "/api/tasks":
            self._send_json({"tasks": TASKS})
        elif self.path == "/health":
            self._send_json({
                "status": "healthy",
                "environment": os.environ.get("APP_ENV", "local"),
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
        else:
            self._send_json({"error": "Not found"}, status=404)

    def do_POST(self):
        if self.path != "/api/tasks":
            self._send_json({"error": "Not found"}, status=404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length).decode("utf-8"))
        title = str(payload.get("title", "")).strip()
        if not title:
            self._send_json({"error": "Title is required"}, status=400)
            return
        next_id = max((item["id"] for item in TASKS), default=0) + 1
        record = {"id": next_id, "title": title, "status": "Pending"}
        TASKS.append(record)
        self._send_json(record, status=201)

    def log_message(self, format, *args):
        return


def create_server(host="0.0.0.0", port=None):
    bind_port = int(port if port is not None else os.environ.get("PORT", "8080"))
    return HTTPServer((host, bind_port), CloudAppHandler)


if __name__ == "__main__":
    server = create_server()
    print(f"Cloud Task Board running on http://127.0.0.1:{server.server_port}")
    server.serve_forever()
