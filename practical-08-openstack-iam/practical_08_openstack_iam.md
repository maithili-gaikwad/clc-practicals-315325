# Practical 8: Implement Identity Management and Access Management Using OpenStack

**Course:** Cloud Computing (315325) — MSBTE Semester 5 (K Scheme)  
**Learning Outcome (LLO 8.1 / CO4):** Implement Identity Management and Access Management using Cloud computing infrastructure.

---

## 1. Aim
To configure Identity and Access Management (IAM) using OpenStack **Keystone**, including domains, projects (tenants), users, roles, scoped authentication tokens, and Role-Based Access Control (RBAC).

## 2. Keystone IAM Architecture
- **Domain:** High-level administrative boundary grouping users and projects.
- **Project (Tenant):** Isolated container for cloud resources (VMs, volumes, networks).
- **User:** Authenticated identity assigned one or more roles within a project.
- **Role:** Permission tier (`admin`, `member`, `reader`) enforced against API policies (`policy.json`).
- **Token:** Time-limited cryptographic bearer credential issued upon valid authentication.

## 3. Procedure (OpenStack CLI)
1. Authenticate as cloud administrator (`source admin-openrc.sh`).
2. Create domain `college_domain` and project `sem5_cloud_project`.
3. Create users (`cloud_admin`, `dev_user`, `auditor_user`) with strong passwords.
4. Create and assign roles (`admin`, `member`, `reader`) on `sem5_cloud_project`.
5. Issue a scoped authentication token (`openstack token issue`) and verify least-privilege access per role.

## 4. Files Included
- `keystone_iam_setup.sh` — OpenStack Keystone CLI provisioning commands.
- `policy.json` — Role-Based Access Control (RBAC) policy rules.
- `iam_service.py` — Runnable Python IAM engine implementing PBKDF2-SHA256 salted password storage, token issuance with expiration, and RBAC permission enforcement.

### Run Command
```bash
python iam_service.py
```
