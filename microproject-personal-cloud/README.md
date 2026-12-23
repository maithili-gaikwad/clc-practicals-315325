# Personal Cloud Storage & Monitoring Server — Micro-Project

End-to-end **Personal Cloud Platform** developed for **MSBTE Semester 5 (K Scheme) — Cloud Computing (Course Code: 315325)** (aligned with Suggested Micro-Project (d): *Develop Personal Cloud using Raspberry Pi or any equivalent platform*).

## Features
- **Identity & Access Management (IAM):** User registration, PBKDF2-SHA256 salted password hashing, and bearer token authentication with session expiry.
- **Cloud Object Storage & Versioning:** Folder-organized file uploads, SHA-256 integrity checksums, automatic archiving of older file versions on overwrite, and per-user storage quota enforcement.
- **Secure Expiring Share Links:** Generate time-limited download URLs (`/share/<token>`) with download tracking.
- **Audit Logging & SLA Health Monitoring:** Tracks all account and file events in SQLite and exposes `/api/health` for uptime and storage metrics.
- **Zero External Dependencies:** Built purely on Python 3 standard library + SQLite + HTML/CSS/JS so it runs out of the box on Raspberry Pi OS, Linux, or Windows.

## Project Structure

```text
microproject-personal-cloud/
├── static/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── database.py
├── server.py
├── test_personal_cloud.py
├── personal-cloud.service
└── README.md
```

## Running Locally

```bash
python server.py
```

Open `http://127.0.0.1:8085` in your browser.

## Running Automated Verification Tests

```bash
python test_personal_cloud.py
```

## Deploying on Raspberry Pi (systemd)
1. Copy this folder to `/home/pi/personal-cloud`.
2. Install the unit file and enable auto-start on boot:
   ```bash
   sudo cp personal-cloud.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now personal-cloud.service
   sudo systemctl status personal-cloud.service
   ```
3. Access the Personal Cloud from any device on your LAN via `http://<raspberry-pi-ip>:8085`.

## Personal Cloud vs Public Cloud Comparison

| Criteria | Personal Cloud (Raspberry Pi) | Amazon Web Services (AWS S3 / EC2) | Google App Engine (GCP) |
| :--- | :--- | :--- | :--- |
| **Deployment Model** | Private Cloud | Public Cloud (IaaS / Storage) | Public Cloud (PaaS) |
| **Data Ownership** | 100% local physical control | Managed in provider data centers | Managed in provider data centers |
| **Cost Model** | One-time hardware + electricity | Pay-as-you-go monthly usage | Free tier + pay-per-usage scaling |
| **Scalability** | Limited by local hardware & storage | Virtually unlimited elasticity | Automatic horizontal scaling |
| **Best Use Case** | Home/lab private storage & privacy | Enterprise workloads & global scale | Rapid web app deployment |
