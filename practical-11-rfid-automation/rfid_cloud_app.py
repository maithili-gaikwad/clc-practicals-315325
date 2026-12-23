import csv
import io
import json
import sqlite3
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DB_FILE = BASE_DIR / "rfid_attendance.db"


def init_db(db_path=DB_FILE):
    conn = sqlite3.connect(db_path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS cards (
            uid TEXT PRIMARY KEY,
            holder_name TEXT NOT NULL,
            department TEXT NOT NULL,
            active INTEGER NOT NULL DEFAULT 1
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS access_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uid TEXT NOT NULL,
            holder_name TEXT NOT NULL,
            event_type TEXT NOT NULL,
            decision TEXT NOT NULL,
            scanned_at TEXT NOT NULL
        )
        """
    )
    seed_cards = [
        ("A4-3B-91-2C", "Rohan Patil", "Computer Engineering", 1),
        ("B7-19-4F-88", "Sneha Joshi", "Computer Engineering", 1),
        ("C2-80-5D-14", "Aarav Deshmukh", "Information Technology", 1)
    ]
    conn.executemany(
        "INSERT OR IGNORE INTO cards (uid, holder_name, department, active) VALUES (?, ?, ?, ?)",
        seed_cards
    )
    conn.commit()
    conn.close()


class RFIDCloudHandler(BaseHTTPRequestHandler):
    db_path = DB_FILE

    def _send_json(self, data, status=200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length).decode("utf-8"))
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row

        if self.path == "/api/cards":
            uid = str(payload["uid"]).strip().upper()
            name = str(payload["holder_name"]).strip()
            dept = str(payload.get("department", "General")).strip()
            conn.execute(
                "INSERT OR REPLACE INTO cards (uid, holder_name, department, active) VALUES (?, ?, ?, 1)",
                (uid, name, dept)
            )
            conn.commit()
            conn.close()
            self._send_json({"status": "registered", "uid": uid}, status=201)
            return

        if self.path == "/api/scan":
            uid = str(payload["uid"]).strip().upper()
            now = datetime.now(timezone.utc).isoformat()
            card = conn.execute("SELECT * FROM cards WHERE uid = ? AND active = 1", (uid,)).fetchone()
            if not card:
                conn.execute(
                    "INSERT INTO access_logs (uid, holder_name, event_type, decision, scanned_at) VALUES (?, ?, ?, ?, ?)",
                    (uid, "Unknown", "INTRUSION_ALERT", "ACCESS_DENIED", now)
                )
                conn.commit()
                conn.close()
                self._send_json({"uid": uid, "decision": "ACCESS_DENIED", "event_type": "INTRUSION_ALERT"}, status=403)
                return

            last = conn.execute(
                "SELECT event_type FROM access_logs WHERE uid = ? AND decision = 'ACCESS_GRANTED' ORDER BY id DESC LIMIT 1",
                (uid,)
            ).fetchone()
            next_event = "CHECK_OUT" if (last and last["event_type"] == "CHECK_IN") else "CHECK_IN"
            conn.execute(
                "INSERT INTO access_logs (uid, holder_name, event_type, decision, scanned_at) VALUES (?, ?, ?, ?, ?)",
                (uid, card["holder_name"], next_event, "ACCESS_GRANTED", now)
            )
            conn.commit()
            conn.close()
            self._send_json({
                "uid": uid,
                "holder_name": card["holder_name"],
                "event_type": next_event,
                "decision": "ACCESS_GRANTED",
                "scanned_at": now
            }, status=200)
            return

        conn.close()
        self._send_json({"error": "Not found"}, status=404)

    def do_GET(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        if self.path == "/api/logs":
            rows = [dict(r) for r in conn.execute("SELECT * FROM access_logs ORDER BY id DESC LIMIT 100")]
            conn.close()
            self._send_json({"logs": rows})
        elif self.path == "/api/export":
            rows = conn.execute("SELECT id, uid, holder_name, event_type, decision, scanned_at FROM access_logs ORDER BY id ASC").fetchall()
            conn.close()
            buf = io.StringIO()
            writer = csv.writer(buf)
            writer.writerow(["ID", "UID", "Holder_Name", "Event_Type", "Decision", "Scanned_At"])
            for r in rows:
                writer.writerow(list(r))
            raw = buf.getvalue().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/csv")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        else:
            conn.close()
            self._send_json({"error": "Not found"}, status=404)

    def log_message(self, format, *args):
        return


def create_server(host="127.0.0.1", port=8091, db_path=DB_FILE):
    init_db(db_path)
    handler = type("BoundRFIDHandler", (RFIDCloudHandler,), {"db_path": db_path})
    return HTTPServer((host, port), handler)


if __name__ == "__main__":
    srv = create_server()
    print(f"RFID Cloud Attendance Server listening on http://127.0.0.1:{srv.server_port}")
    srv.serve_forever()
