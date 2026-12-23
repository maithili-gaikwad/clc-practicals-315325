import json
import random
import urllib.request


CLOUD_ENDPOINT = "http://127.0.0.1:8090/api/telemetry"
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def read_sensors(step):
    temp = round(26.5 + step * 2.4 + random.uniform(-0.4, 0.4), 2)
    humidity = round(55.0 + random.uniform(-3.0, 3.0), 2)
    aqi = 310 + step * 42
    return {
        "device_id": "rpi-sensor-node-01",
        "temperature_c": temp,
        "humidity_pct": humidity,
        "air_quality_ppm": aqi
    }


def push_telemetry(reading, endpoint=CLOUD_ENDPOINT):
    body = json.dumps(reading).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    with OPENER.open(req, timeout=5) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    random.seed(15)
    for step in range(1, 6):
        sample = read_sensors(step)
        reply = push_telemetry(sample)
        print(f"Cycle {step} | Sent: {sample} | Cloud Reply: {reply}")


if __name__ == "__main__":
    main()
