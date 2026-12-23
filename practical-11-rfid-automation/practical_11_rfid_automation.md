# Practical 11: Design an Automated Cloud Application Using RFID

**Course:** Cloud Computing (315325) — MSBTE Semester 5 (K Scheme)  
**Learning Outcome (LLO 11.1 / CO5):** Design Cloud based application.

---

## 1. Aim
To design an automated **Cloud-Based Smart Attendance & Lab Access Control System** using an RC522 RFID reader and a centralized cloud backend with SQLite persistence and CSV attendance reporting.

## 2. Workflow
1. Student/employee taps an RFID card on the MFRC522 reader module connected to Arduino / ESP8266.
2. The reader extracts the unique card UID (e.g., `A4-3B-91-2C`) and sends an HTTP POST scan event to `/api/scan`.
3. The cloud backend verifies the UID against the registered directory:
   - **Authorized UID:** Toggles `CHECK_IN` / `CHECK_OUT`, logs timestamp in SQLite, and returns `ACCESS_GRANTED` (triggers green LED / door relay).
   - **Unknown UID:** Logs a security event and returns `ACCESS_DENIED` (triggers red LED / buzzer).
4. Administrators retrieve real-time attendance logs (`/api/logs`) or export CSV reports (`/api/export`).

## 3. Hardware Pinout (Arduino + MFRC522)
- `SDA (SS)` -> `D10`, `SCK` -> `D13`, `MOSI` -> `D11`, `MISO` -> `D12`, `RST` -> `D9`, `3.3V` -> `3.3V`, `GND` -> `GND`

## 4. Files Included
- `rfid_reader.ino` — Arduino MFRC522 RFID card reader sketch outputting UID scans over serial/network.
- `rfid_cloud_app.py` — Cloud RFID backend supporting card registration, automated check-in/check-out toggling, unauthorized scan alerts, and CSV export.
- `simulate_scans.py` — Automated test client simulating authorized and unauthorized RFID card scans.

### Run Command
Terminal 1:
```bash
python rfid_cloud_app.py
```
Terminal 2:
```bash
python simulate_scans.py
```
