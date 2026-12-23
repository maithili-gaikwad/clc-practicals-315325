import json
import urllib.error
import urllib.request


BASE_URL = "http://127.0.0.1:8091"
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def scan_card(uid, base_url=BASE_URL):
    body = json.dumps({"uid": uid}).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url}/api/scan",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    try:
        with OPENER.open(req, timeout=5) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as err:
        return err.code, json.loads(err.read().decode("utf-8"))


def main():
    sequence = ["A4-3B-91-2C", "B7-19-4F-88", "FF-00-99-AA", "A4-3B-91-2C"]
    for uid in sequence:
        code, result = scan_card(uid)
        print(f"Scan {uid} -> HTTP {code} | {result}")


if __name__ == "__main__":
    main()
