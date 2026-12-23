import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "sample_sshd_config.conf"

DESIRED_POLICY = {
    "PermitRootLogin": "no",
    "PasswordAuthentication": "no",
    "MaxAuthTries": "3",
    "X11Forwarding": "no",
    "ClientAliveInterval": "300"
}


def seed_insecure_config():
    raw = "\n".join([
        "Port 22",
        "PermitRootLogin yes",
        "PasswordAuthentication yes",
        "MaxAuthTries 6",
        "X11Forwarding yes"
    ]) + "\n"
    CONFIG_PATH.write_text(raw, encoding="utf-8")


def parse_config(path):
    values = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.strip().split()
        if len(parts) >= 2:
            values[parts[0]] = parts[1]
    return values


def audit_config(path):
    current = parse_config(path)
    findings = []
    for key, expected in DESIRED_POLICY.items():
        actual = current.get(key, "MISSING")
        if actual != expected:
            findings.append({"directive": key, "actual": actual, "expected": expected})
    return findings


def remediate_config(path):
    current = parse_config(path)
    current.update(DESIRED_POLICY)
    lines = [f"{k} {v}" for k, v in current.items()]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    seed_insecure_config()
    before = audit_config(CONFIG_PATH)
    print("Initial Drift Findings:", len(before), json.dumps(before))

    remediate_config(CONFIG_PATH)
    after = audit_config(CONFIG_PATH)
    print("Post-Remediation Findings:", len(after), "Compliant:", len(after) == 0)


if __name__ == "__main__":
    main()
