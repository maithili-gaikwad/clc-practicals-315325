import base64
import hashlib
import json
import os
import re
import shutil
import sqlite3
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from database import CloudDatabase


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "cloud_data"
STATIC_DIR = BASE_DIR / "static"


def sanitize_name(value, fallback="unnamed"):
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", str(value).strip())
    cleaned = cleaned.strip(".")
    return cleaned or fallback


class PersonalCloudHandler(BaseHTTPRequestHandler):
    db = None
    vault_dir = None
    started_at = time.time()

    def _send_json(self, payload, status=200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_bytes(self, data, content_type, download_name=None, status=200):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        if download_name:
            self.send_header("Content-Disposition", f'attachment; filename="{download_name}"')
        self.end_headers()
        self.wfile.write(data)

    def _read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length == 0:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def _current_user(self):
        header = self.headers.get("Authorization", "")
        if header.startswith("Bearer "):
            token = header[7:].strip()
            return self.db.get_user_by_token(token), token
        return None, None

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self._send_bytes((STATIC_DIR / "index.html").read_bytes(), "text/html; charset=utf-8")
            return
        if self.path == "/static/style.css":
            self._send_bytes((STATIC_DIR / "style.css").read_bytes(), "text/css; charset=utf-8")
            return
        if self.path == "/static/app.js":
            self._send_bytes((STATIC_DIR / "app.js").read_bytes(), "application/javascript; charset=utf-8")
            return
        if self.path == "/api/health":
            stats = self.db.get_system_stats()
            stats["status"] = "online"
            stats["uptime_seconds"] = round(time.time() - self.started_at, 2)
            self._send_json(stats)
            return

        if self.path.startswith("/share/"):
            share_token = self.path.split("/share/", 1)[1].strip("/")
            record = self.db.resolve_share_link(share_token)
            if not record:
                self._send_json({"error": "Invalid or expired share link"}, status=404)
                return
            file_path = self.vault_dir / record["storage_relpath"]
            if not file_path.exists():
                self._send_json({"error": "Stored file missing"}, status=404)
                return
            self._send_bytes(file_path.read_bytes(), "application/octet-stream", download_name=record["filename"])
            return

        user, _ = self._current_user()
        if not user:
            self._send_json({"error": "Unauthorized"}, status=401)
            return

        if self.path == "/api/me":
            used = self.db.get_used_bytes(user["id"])
            files = self.db.list_files(user["id"])
            self._send_json({
                "username": user["username"],
                "role": user["role"],
                "used_bytes": used,
                "quota_bytes": user["quota_bytes"],
                "file_count": len(files)
            })
            return

        if self.path == "/api/files":
            self._send_json({"files": self.db.list_files(user["id"])})
            return

        if self.path == "/api/audit":
            self._send_json({"logs": self.db.get_audit_logs(user["username"])})
            return

        if self.path.startswith("/api/files/download/"):
            raw_id = self.path.split("/api/files/download/", 1)[1].strip("/")
            if not raw_id.isdigit():
                self._send_json({"error": "Invalid file ID"}, status=400)
                return
            record = self.db.get_file(int(raw_id), user["id"])
            if not record:
                self._send_json({"error": "File not found"}, status=404)
                return
            file_path = self.vault_dir / record["storage_relpath"]
            self.db.log_action(user["username"], "DOWNLOAD", f"{record['folder']}/{record['filename']}")
            self._send_bytes(file_path.read_bytes(), "application/octet-stream", download_name=record["filename"])
            return

        self._send_json({"error": "Not found"}, status=404)

    def do_POST(self):
        if self.path == "/api/register":
            payload = self._read_json()
            username = sanitize_name(payload.get("username", ""), fallback="")
            password = str(payload.get("password", ""))
            if len(username) < 3 or len(password) < 6:
                self._send_json({"error": "Username (>=3 chars) and password (>=6 chars) required"}, status=400)
                return
            try:
                user_id = self.db.create_user(username, password)
            except sqlite3.IntegrityError:
                self._send_json({"error": "Username already exists"}, status=409)
                return
            self._send_json({"status": "registered", "user_id": user_id, "username": username}, status=201)
            return

        if self.path == "/api/login":
            payload = self._read_json()
            username = str(payload.get("username", "")).strip()
            password = str(payload.get("password", ""))
            session = self.db.authenticate(username, password)
            if not session:
                self._send_json({"error": "Invalid username or password"}, status=401)
                return
            self._send_json(session, status=200)
            return

        user, token = self._current_user()
        if not user:
            self._send_json({"error": "Unauthorized"}, status=401)
            return

        if self.path == "/api/logout":
            self.db.delete_session(token)
            self.db.log_action(user["username"], "LOGOUT", "Session revoked")
            self._send_json({"status": "logged_out"})
            return

        if self.path == "/api/files/upload":
            payload = self._read_json()
            filename = sanitize_name(payload.get("filename", ""), fallback="file.bin")
            folder = sanitize_name(payload.get("folder", "root"), fallback="root")
            encoded = payload.get("content_base64", "")
            raw = base64.b64decode(encoded.encode("ascii"))

            used = self.db.get_used_bytes(user["id"])
            if used + len(raw) > user["quota_bytes"]:
                self._send_json({"error": "Storage quota exceeded"}, status=413)
                return

            user_folder = self.vault_dir / user["username"] / folder
            user_folder.mkdir(parents=True, exist_ok=True)
            dest = user_folder / filename
            if dest.exists():
                versions_dir = self.vault_dir / user["username"] / ".versions" / folder
                versions_dir.mkdir(parents=True, exist_ok=True)
                stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
                shutil.copy2(dest, versions_dir / f"{filename}.{stamp}")

            dest.write_bytes(raw)
            digest = hashlib.sha256(raw).hexdigest()
            relpath = dest.relative_to(self.vault_dir).as_posix()
            record = self.db.upsert_file(user["id"], folder, filename, len(raw), digest, relpath)
            self.db.log_action(user["username"], "UPLOAD", f"{folder}/{filename} (v{record['version']})")
            self._send_json({"file": record}, status=201)
            return

        match = re.fullmatch(r"/api/files/(\d+)/share", self.path)
        if match:
            file_id = int(match.group(1))
            record = self.db.get_file(file_id, user["id"])
            if not record:
                self._send_json({"error": "File not found"}, status=404)
                return
            payload = self._read_json()
            ttl_hours = int(payload.get("ttl_hours", 24))
            link = self.db.create_share_link(file_id, ttl_hours=ttl_hours)
            self.db.log_action(user["username"], "SHARE", f"Shared {record['filename']} for {ttl_hours}h")
            self._send_json({
                "share_token": link["share_token"],
                "share_url": f"/share/{link['share_token']}",
                "expires_at": link["expires_at"]
            }, status=201)
            return

        self._send_json({"error": "Not found"}, status=404)

    def do_DELETE(self):
        user, _ = self._current_user()
        if not user:
            self._send_json({"error": "Unauthorized"}, status=401)
            return
        match = re.fullmatch(r"/api/files/(\d+)", self.path)
        if not match:
            self._send_json({"error": "Not found"}, status=404)
            return
        deleted = self.db.delete_file(int(match.group(1)), user["id"])
        if not deleted:
            self._send_json({"error": "File not found"}, status=404)
            return
        target = self.vault_dir / deleted["storage_relpath"]
        if target.exists():
            target.unlink()
        self.db.log_action(user["username"], "DELETE", f"{deleted['folder']}/{deleted['filename']}")
        self._send_json({"status": "deleted", "id": deleted["id"]})

    def log_message(self, format, *args):
        return


def create_server(host="0.0.0.0", port=None, data_dir=DATA_DIR):
    bind_port = int(port if port is not None else os.environ.get("PORT", "8085"))
    data_root = Path(data_dir)
    vault_dir = data_root / "vault"
    vault_dir.mkdir(parents=True, exist_ok=True)
    db = CloudDatabase(data_root / "personal_cloud.db")
    handler = type(
        "BoundPersonalCloudHandler",
        (PersonalCloudHandler,),
        {"db": db, "vault_dir": vault_dir, "started_at": time.time()}
    )
    return ThreadingHTTPServer((host, bind_port), handler)


if __name__ == "__main__":
    srv = create_server()
    print(f"Personal Cloud Server running on http://127.0.0.1:{srv.server_port}")
    srv.serve_forever()
