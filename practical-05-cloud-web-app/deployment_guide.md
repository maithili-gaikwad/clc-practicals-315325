# Practical 5: Create and Host a Simple Web Application on Google Cloud

**Course:** Cloud Computing (315325) — MSBTE Semester 5 (K Scheme)  
**Learning Outcome (LLO 5.1 / CO3):** Create and Host Web Application.

---

## 1. Aim
To develop a Python web application and deploy it to Google Cloud Platform (Google App Engine Standard Environment / Cloud Run).

## 2. Application Overview
A lightweight **Cloud Task & Status Board** built with Python's standard HTTP server (`app.py`), clean HTML/CSS UI, REST endpoints (`/api/tasks`, `/health`), Google App Engine descriptor (`app.yaml`), and container definition (`Dockerfile`).

## 3. Local Run & Verification
```bash
python app.py
```
Open `http://127.0.0.1:8080` in a browser to add and manage cloud tasks.

## 4. Deployment on Google App Engine (PaaS)
1. Install and initialize Google Cloud CLI:
   ```bash
   gcloud init
   gcloud auth login
   ```
2. Select or create a GCP project:
   ```bash
   gcloud projects create clc-webapp-315325
   gcloud config set project clc-webapp-315325
   ```
3. Create an App Engine application in the desired region:
   ```bash
   gcloud app create --region=asia-south1
   ```
4. Deploy the web application using `app.yaml`:
   ```bash
   gcloud app deploy app.yaml
   ```
5. Open the live hosted URL:
   ```bash
   gcloud app browse
   ```

## 5. Alternative Deployment on Google Cloud Run (Containerized)
```bash
gcloud run deploy clc-task-board --source . --region asia-south1 --allow-unauthenticated
```
