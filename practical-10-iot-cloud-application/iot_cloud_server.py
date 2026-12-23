import json
import sqlite3
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DB_FILE = BASE_DIR / "iot_telemetry.db"
TEMP_THRESHOLD = 35.0
AQI_THRESHOLD = 450


def init_db(db_path=DB_FILE):
    conn = sqlite3.connect(db_path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS telemetry (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id TEXT NOT NULL,
            temperature_c REAL NOT NULL,
            humidity_pct REAL NOT NULL,
            air_quality_ppm INTEGER NOT NULL,
            alert_triggered INTEGER NOT NULL,
            recorded_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


class IoTCloudHandler(BaseHTTPRequestHandler):
    db_path = DB_FILE

    def _send_json(self, data, status=200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/api/telemetry":
            self._send_json({"error": "Not found"}, status=404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length).decode("utf-8"))
        device_id = str(payload["device_id"])
        temp = float(payload["temperature_c"])
        hum = float(payload["humidity_pct"])
        aqi = int(payload["air_quality_ppm"])
        alert = 1 if (temp > TEMP_THRESHOLD or aqi > AQI_THRESHOLD) else 0
        now = datetime.now(timezone.utc).isoformat()

        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "INSERT INTO telemetry (device_id, temperature_c, humidity_pct, air_quality_ppm, alert_triggered, recorded_at) VALUES (?, ?, ?, ?, ?, ?)",
            (device_id, temp, hum, aqi, alert, now)
        )
        conn.commit()
        conn.close()

        self._send_json({"status": "stored", "alert_triggered": bool(alert), "recorded_at": now}, status=201)

    def do_GET(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        if self.path == "/api/telemetry":
            rows = [dict(r) for r in conn.execute("SELECT * FROM telemetry ORDER BY id DESC LIMIT 50")]
            conn.close()
            self._send_json({"readings": rows})
        elif self.path == "/api/alerts":
            rows = [dict(r) for r in conn.execute("SELECT * FROM telemetry WHERE alert_triggered = 1 ORDER BY id DESC LIMIT 50")]
            conn.close()
            self._send_json({"alerts": rows})
        else:
            conn.close()
            self._send_json({"error": "Not found"}, status=404)

    def log_message(self, format, *args):
        return


def create_server(host="127.0.0.1", port=8090, db_path=DB_FILE):
    init_db(db_path)
    handler = type("BoundIoTHandler", (IoTCloudHandler,), {"db_path": db_path})
    return HTTPServer((host, port), handler)


if __name__ == "__main__":
    srv = create_server()
    print(f"IoT Cloud Server listening on http://127.0.0.1:{srv.server_port}")
    srv.serve_forever()
