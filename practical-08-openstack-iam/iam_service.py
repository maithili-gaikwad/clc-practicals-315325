import hashlib
import hmac
import json
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
POLICY_FILE = BASE_DIR / "policy.json"


class KeystoneIAMService:
    def __init__(self, policy_path):
        self.policy = json.loads(Path(policy_path).read_text(encoding="utf-8"))
        self.domains = {}
        self.projects = {}
        self.users = {}
        self.assignments = {}
        self.tokens = {}

    def create_domain(self, name):
        self.domains[name] = {"name": name, "enabled": True}

    def create_project(self, domain, project_name):
        if domain not in self.domains:
            raise ValueError("Unknown domain")
        self.projects[project_name] = {"domain": domain, "name": project_name}

    def create_user(self, domain, username, password):
        if domain not in self.domains:
            raise ValueError("Unknown domain")
        salt = secrets.token_bytes(16)
        pw_hash = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120000)
        self.users[username] = {
            "domain": domain,
            "salt": salt.hex(),
            "password_hash": pw_hash.hex(),
            "enabled": True
        }

    def assign_role(self, username, project_name, role):
        if username not in self.users or project_name not in self.projects:
            raise ValueError("Invalid user or project")
        self.assignments.setdefault((username, project_name), set()).add(role)

    def issue_token(self, username, password, project_name, ttl_minutes=60):
        user = self.users.get(username)
        if not user or not user["enabled"]:
            raise PermissionError("Authentication failed")
        salt = bytes.fromhex(user["salt"])
        expected = bytes.fromhex(user["password_hash"])
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120000)
        if not hmac.compare_digest(actual, expected):
            raise PermissionError("Invalid credentials")
        roles = sorted(self.assignments.get((username, project_name), set()))
        if not roles:
            raise PermissionError("User has no role in requested project")
        token_id = secrets.token_urlsafe(24)
        self.tokens[token_id] = {
            "username": username,
            "project": project_name,
            "roles": roles,
            "expires_at": datetime.now(timezone.utc) + timedelta(minutes=ttl_minutes)
        }
        return token_id

    def authorize(self, token_id, action):
        info = self.tokens.get(token_id)
        if not info or datetime.now(timezone.utc) > info["expires_at"]:
            return False
        allowed_roles = set(self.policy.get(action, []))
        return bool(allowed_roles.intersection(info["roles"]))


def main():
    iam = KeystoneIAMService(POLICY_FILE)
    iam.create_domain("college_domain")
    iam.create_project("college_domain", "sem5_cloud_project")

    iam.create_user("college_domain", "cloud_admin", "Admin@Cloud315")
    iam.create_user("college_domain", "dev_user", "Dev@Cloud315")
    iam.create_user("college_domain", "auditor_user", "Audit@Cloud315")

    iam.assign_role("cloud_admin", "sem5_cloud_project", "admin")
    iam.assign_role("dev_user", "sem5_cloud_project", "member")
    iam.assign_role("auditor_user", "sem5_cloud_project", "reader")

    tokens = {
        "cloud_admin": iam.issue_token("cloud_admin", "Admin@Cloud315", "sem5_cloud_project"),
        "dev_user": iam.issue_token("dev_user", "Dev@Cloud315", "sem5_cloud_project"),
        "auditor_user": iam.issue_token("auditor_user", "Audit@Cloud315", "sem5_cloud_project")
    }

    actions = [
        "identity:create_user",
        "compute:create_instance",
        "storage:read_object",
        "audit:view_logs"
    ]
    for user, tok in tokens.items():
        results = {act: iam.authorize(tok, act) for act in actions}
        print(f"RBAC Check [{user}]:", json.dumps(results))


if __name__ == "__main__":
    main()
