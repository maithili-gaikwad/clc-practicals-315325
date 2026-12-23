# Practical 2: Use Google Docs and Google Sheets for Notes and Spreadsheets

**Course:** Cloud Computing (315325) — MSBTE Semester 5 (K Scheme)  
**Learning Outcome (LLO 2.1 / CO1):** Create document for given application.

---

## 1. Aim
To create, format, collaborate on, and export cloud-based notes using Google Docs and a formula-driven academic/expense spreadsheet using Google Sheets (SaaS model).

## 2. SaaS Characteristics Demonstrated
- **Browser-based Access:** No local office suite installation required.
- **Real-time Collaboration:** Simultaneous editing, commenting, and role-based sharing (`Viewer`, `Commenter`, `Editor`).
- **Automatic Cloud Saving & Version History:** Every edit is saved in Google Drive with named revision checkpoints.
- **Cross-Format Export:** Export documents to `.docx`, `.pdf`, `.md` and spreadsheets to `.xlsx` or `.csv`.

## 3. Procedure
### Part A — Creating Cloud Notes in Google Docs
1. Open [Google Docs](https://docs.google.com) and sign in with a Google account.
2. Create a new blank document titled **Cloud Computing Unit 1 Study Notes**.
3. Structure the document with Heading 1/2 styles, bullet lists, and a comparison table for IaaS, PaaS, and SaaS.
4. Click **Share**, configure link permissions (`Anyone with the link -> Viewer`), and test version history via **File -> Version history**.
5. Export the document for offline reference (`cloud_computing_notes.md`).

### Part B — Creating a Spreadsheet in Google Sheets
1. Open [Google Sheets](https://sheets.google.com) and create **Cloud_Lab_Resource_Tracker**.
2. Enter columns: `Month`, `Compute_Cost`, `Storage_Cost`, `Network_Cost`, `Total_Cost`, `Budget_Limit`, `Variance`, `Status`.
3. Apply formulas:
   - `Total_Cost`: `=SUM(B2:D2)`
   - `Variance`: `=F2-E2`
   - `Status`: `=IF(E2<=F2,"Within Budget","Over Budget")`
   - Summary row using `=SUM(...)`, `=AVERAGE(...)`, `=MAX(...)`, `=MIN(...)`.
4. Apply conditional formatting on the `Status` column and insert a monthly cost chart.
5. Export the sheet as `cloud_cost_tracker.csv` and `cloud_cost_tracker.xlsx`.

## 4. Files Included
- `cloud_computing_notes.md` — Structured cloud computing study notes prepared for Google Docs.
- `cloud_cost_tracker.csv` — Cloud resource budget dataset ready for import into Google Sheets.
- `cloud_cost_tracker.xlsx` — Spreadsheet workbook with live formulas (`SUM`, `AVERAGE`, `IF`) and summary chart.
