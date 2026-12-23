# Practical 1: Configure Cloud Storage Using JustCloud

**Course:** Cloud Computing (315325) — MSBTE Semester 5 (K Scheme)  
**Learning Outcome (LLO 1.1 / CO1):** Configure Cloud storage.

---

## 1. Aim
To configure cloud storage backup, folder synchronization, and versioned file recovery using JustCloud (and verify automated cloud sync workflow locally).

## 2. Theory
Cloud storage allows users to store files on remote servers accessible over the internet with on-demand scalability, automatic synchronization, and off-site backup protection. JustCloud provides continuous background backup, scheduled sync folders, file versioning, and web/mobile access across devices.

## 3. Procedure (JustCloud Setup)
1. Visit the JustCloud portal and register a cloud storage account with email verification.
2. Download and install the JustCloud desktop client on the host system.
3. Sign in to link the local machine with the cloud storage vault.
4. Open **Settings -> Backup Selection** and choose target directories (`Documents`, `Projects`, `College_Notes`).
5. Configure **Sync Folder** for bidirectional synchronization across connected devices.
6. Set **Backup Schedule** (automatic continuous sync or hourly interval) and bandwidth limits.
7. Enable **File Versioning** so overwritten or deleted files can be restored from previous snapshots.
8. Verify uploaded files and version history from the JustCloud Web Control Panel.
9. Test file recovery by restoring a previous version to a local directory.

## 4. Automated Sync Verification Utility
This folder includes a runnable sync engine (`cloud_sync.py`) and configuration (`sync_config.json`) demonstrating:
- Scanning configured local source folders
- SHA-256 content hashing to skip unchanged files
- Copying modified files into a cloud vault while archiving older revisions in `.versions/`
- Generating a sync manifest (`manifest.json`) and restoring any file version on demand

### Run Command
```bash
python cloud_sync.py
```

## 5. Conclusion
Cloud storage configuration with automated synchronization, checksum deduplication, and version retention ensures reliable off-site backup and fast file recovery.
