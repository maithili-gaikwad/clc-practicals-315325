# Practical 4: Implement Storage Service on Cloud Using OpenStack

**Course:** Cloud Computing (315325) — MSBTE Semester 5 (K Scheme)  
**Learning Outcome (LLO 4.1 / CO3):** Implement storage service on Cloud.

---

## 1. Aim
To configure and operate Cloud Storage services using OpenStack **Swift** (Object Storage) and **Cinder** (Block Storage).

## 2. OpenStack Storage Components
- **OpenStack Swift (Object Storage):** Stores unstructured data (files, images, backups) inside logical containers with REST API access, metadata tags, and multi-replica durability.
- **OpenStack Cinder (Block Storage):** Provides persistent block-level volumes that can be created, formatted, attached to Nova compute instances, snapshotted, and detached independently of VM lifecycle.

## 3. Procedure (OpenStack CLI & Horizon Dashboard)
### Part A — Object Storage (Swift)
1. Source OpenStack credentials (`source admin-openrc.sh`).
2. Create an object container: `openstack container create clc-lab-bucket`.
3. Upload an object: `openstack object create clc-lab-bucket sample_dataset.csv`.
4. List objects and inspect metadata: `openstack object list clc-lab-bucket` and `openstack object show clc-lab-bucket sample_dataset.csv`.
5. Download and verify the object: `openstack object save clc-lab-bucket sample_dataset.csv --file downloaded.csv`.

### Part B — Block Storage (Cinder)
1. Create a 5 GB persistent volume: `openstack volume create --size 5 clc-data-vol`.
2. Verify volume status (`available`): `openstack volume list`.
3. Attach the volume to a compute instance: `openstack server add volume <server-id> clc-data-vol`.
4. Create a volume snapshot: `openstack volume snapshot create --volume clc-data-vol clc-data-snap1`.
5. Detach and clean up when finished.

## 4. Files Included
- `openstack_storage_setup.sh` — Complete OpenStack CLI automation script for Swift and Cinder operations.
- `storage_service.py` — Runnable Python implementation modeling Swift Object Storage (containers, objects, SHA-256 ETag, metadata, download, delete) and Cinder Block Volumes (create, attach, snapshot, detach).

### Run Command
```bash
python storage_service.py
```
