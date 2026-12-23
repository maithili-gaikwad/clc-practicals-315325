import base64
import json
import tempfile
import threading
import urllib.request
from pathlib import Path

from server import create_server


OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def request_json(url, method="GET", payload=None, token=None):
    headers = {}
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with OPENER.open(req, timeout=5) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def run_tests():
    with tempfile.TemporaryDirectory() as tmp:
        srv = create_server(host="127.0.0.1", port=0, data_dir=Path(tmp))
        port = srv.server_port
        base = f"http://127.0.0.1:{port}"
        thread = threading.Thread(target=srv.serve_forever, daemon=True)
        thread.start()
        try:
            code, reg = request_json(f"{base}/api/register", "POST", {"username": "maithili", "password": "CloudUser@123"})
            assert code == 201 and reg["username"] == "maithili"

            code, login = request_json(f"{base}/api/login", "POST", {"username": "maithili", "password": "CloudUser@123"})
            assert code == 200
            token = login["token"]

            v1_bytes = b"Cloud Computing Semester 5 Notes - Version 1"
            code, up1 = request_json(
                f"{base}/api/files/upload",
                "POST",
                {"filename": "notes.txt", "folder": "sem5", "content_base64": base64.b64encode(v1_bytes).decode("ascii")},
                token=token
            )
            assert code == 201 and up1["file"]["version"] == 1
            file_id = up1["file"]["id"]

            v2_bytes = b"Cloud Computing Semester 5 Notes - Version 2 Updated"
            code, up2 = request_json(
                f"{base}/api/files/upload",
                "POST",
                {"filename": "notes.txt", "folder": "sem5", "content_base64": base64.b64encode(v2_bytes).decode("ascii")},
                token=token
            )
            assert code == 201 and up2["file"]["version"] == 2

            req = urllib.request.Request(f"{base}/api/files/download/{file_id}", headers={"Authorization": f"Bearer {token}"})
            with OPENER.open(req, timeout=5) as resp:
                assert resp.read() == v2_bytes

            code, share = request_json(f"{base}/api/files/{file_id}/share", "POST", {"ttl_hours": 12}, token=token)
            assert code == 201
            with OPENER.open(f"{base}{share['share_url']}", timeout=5) as resp:
                assert resp.read() == v2_bytes

            code, health = request_json(f"{base}/api/health")
            assert code == 200 and health["total_files"] == 1 and health["total_users"] == 1

            code, deleted = request_json(f"{base}/api/files/{file_id}", "DELETE", token=token)
            assert code == 200 and deleted["status"] == "deleted"

            print("ALL_PERSONAL_CLOUD_TESTS_PASSED")
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    run_tests()
