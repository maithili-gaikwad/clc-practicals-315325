# Practical 9: Configure Server for Security Using CFEngine / Open-Source Automation

**Course:** Cloud Computing (315325) — MSBTE Semester 5 (K Scheme)  
**Learning Outcome (LLO 9.1 / CO4):** Configure server for security.

---

## 1. Aim
To harden a cloud Linux server automatically using declarative configuration management policies with **CFEngine 3** (and an equivalent **Ansible** security playbook), enforcing SSH lockdown, file permission integrity, and host firewall rules.

## 2. Security Controls Enforced
1. **SSH Hardening (`/etc/ssh/sshd_config`):**
   - `PermitRootLogin no`
   - `PasswordAuthentication no`
   - `MaxAuthTries 3`
   - `X11Forwarding no`
2. **Sensitive File Permissions:**
   - `/etc/shadow` set to `0600` (`root:root`)
   - `/etc/ssh/sshd_config` set to `0600` (`root:root`)
3. **Firewall Enforcement (UFW):**
   - Default deny incoming, allow outgoing
   - Permit only SSH (`22/tcp`), HTTP (`80/tcp`), and HTTPS (`443/tcp`)
4. **Continuous Drift Remediation:** CFEngine `cf-agent` evaluates promises periodically and auto-repairs configuration drift.

## 3. Running CFEngine Policy on Linux Server
```bash
cf-promises -f server_security.cf
sudo cf-agent -KI -f ./server_security.cf
```

## 4. Files Included
- `server_security.cf` — CFEngine 3 security hardening promise policy.
- `security_hardening.yml` — Equivalent Ansible playbook for server hardening.
- `compliance_agent.py` — Runnable Python configuration compliance agent that audits a server config file, detects policy drift, auto-remediates non-compliant settings, and re-verifies 100% compliance.

### Run Command
```bash
python compliance_agent.py
```
