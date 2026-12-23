# Practical 7: Provisioning and Scaling a Website Using Codenvy

**Course:** Cloud Computing (315325) — MSBTE Semester 5 (K Scheme)  
**Learning Outcome (LLO 7.1 / CO3):** Create a workspace platform for development.

---

## 1. Aim
To create a cloud developer workspace in Codenvy (Eclipse Che), provision a containerized website, and demonstrate horizontal scaling under varying traffic loads.

## 2. Procedure (Codenvy / Eclipse Che Cloud Workspace)
1. Sign in to Codenvy / Eclipse Che and select **Create Workspace**.
2. Choose a Python/Web stack defined by `devfile.yaml` with RAM allocation (`2 GB`) and exposed port `8080`.
3. Import the website project repository into the cloud workspace terminal.
4. Start the web service using `docker compose up -d --scale web=2`.
5. Simulate traffic load and scale up horizontally: `docker compose up -d --scale web=4`.
6. Observe balanced request distribution across instances and scale back down (`--scale web=1`) during idle periods to save cloud resources.

## 3. Files Included
- `devfile.yaml` — Cloud workspace stack manifest (Codenvy / Eclipse Che format).
- `docker-compose.yml` — Multi-instance containerized web deployment specification.
- `index.html` — Static web frontend served by provisioned instances.
- `auto_scaler.py` — Runnable Python provisioning and horizontal auto-scaling simulator showing scale-out (`1 -> 4` instances) during peak requests/sec and scale-in during low load.

### Run Command
```bash
python auto_scaler.py
```
