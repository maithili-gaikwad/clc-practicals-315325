# Practical 10: Design an IoT-Based Cloud Application Using Arduino / Raspberry Pi

**Course:** Cloud Computing (315325) — MSBTE Semester 5 (K Scheme)  
**Learning Outcome (LLO 10.1 / CO5):** Design IoT based application.

---

## 1. Aim
To design and implement an end-to-end **Smart Environment Monitoring IoT Application** using Arduino / Raspberry Pi sensors connected to a Cloud Telemetry Ingestion and Alerting Server.

## 2. System Architecture
```text
[DHT22 Temp/Humidity + MQ-135 Air Quality]
            |
            v
[Arduino ESP8266 / Raspberry Pi Edge Node]
            |  HTTP POST /api/telemetry (JSON)
            v
[Cloud Ingestion Server + SQLite Store + Threshold Alert Engine]
            |
            v
[Live Web Monitoring Dashboard / REST API]
```

## 3. Hardware Connections (Arduino / ESP8266)
- `DHT22 VCC` -> `3.3V`, `GND` -> `GND`, `DATA` -> `D4 (GPIO2)`
- `MQ-135 VCC` -> `5V`, `GND` -> `GND`, `AO` -> `A0`
- Status Alert LED -> `D5 (GPIO14)` via 220-ohm resistor

## 4. Files Included
- `smart_env_monitor.ino` — Arduino / ESP8266 sketch reading DHT22 and MQ-135 sensors and posting JSON telemetry to the cloud endpoint.
- `iot_cloud_server.py` — Cloud HTTP telemetry server storing readings in SQLite, evaluating threshold alerts (`temperature > 35 C` or `air_quality_ppm > 450`), and exposing `/api/telemetry` and `/api/alerts`.
- `rpi_sensor_client.py` — Raspberry Pi Python edge client pushing periodic sensor telemetry to the cloud server.

### Run Command
Terminal 1:
```bash
python iot_cloud_server.py
```
Terminal 2:
```bash
python rpi_sensor_client.py
```
