import hashlib
import hmac
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path


def now_iso():
    return datetime.now(timezone.utc).isoformat()


class CloudDatabase:
    def __init__(self, db_path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self):
        conn = self._connect()
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                salt TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                quota_bytes INTEGER NOT NULL DEFAULT 104857600,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                expires_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );
            CREATE TABLE IF NOT EXISTS files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_id INTEGER NOT NULL,
                folder TEXT NOT NULL DEFAULT 'root',
                filename TEXT NOT NULL,
                size_bytes INTEGER NOT NULL,
                sha256 TEXT NOT NULL,
                version INTEGER NOT NULL DEFAULT 1,
                storage_relpath TEXT NOT NULL,
                uploaded_at TEXT NOT NULL,
                UNIQUE(owner_id, folder, filename),
                FOREIGN KEY (owner_id) REFERENCES users(id)
            );
            CREATE TABLE IF NOT EXISTS share_links (
                share_token TEXT PRIMARY KEY,
                file_id INTEGER NOT NULL,
                expires_at TEXT NOT NULL,
                download_count INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (file_id) REFERENCES files(id)
            );
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                action TEXT NOT NULL,
                detail TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )
        conn.commit()
        conn.close()

    def create_user(self, username, password, role="user", quota_mb=100):
        salt = secrets.token_bytes(16)
        pw_hash = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120000)
        conn = self._connect()
        try:
            cur = conn.execute(
                "INSERT INTO users (username, salt, password_hash, role, quota_bytes, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (username, salt.hex(), pw_hash.hex(), role, int(quota_mb) * 1024 * 1024, now_iso())
            )
            conn.commit()
            user_id = cur.lastrowid
        finally:
            conn.close()
        self.log_action(username, "REGISTER", f"Account created with {quota_mb} MB quota")
        return user_id

    def authenticate(self, username, password):
        conn = self._connect()
        row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        if not row:
            conn.close()
            return None
        salt = bytes.fromhex(row["salt"])
        expected = bytes.fromhex(row["password_hash"])
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120000)
        if not hmac.compare_digest(actual, expected):
            conn.close()
            return None
        token = secrets.token_urlsafe(32)
        expires = (datetime.now(timezone.utc) + timedelta(hours=12)).isoformat()
        conn.execute("INSERT INTO sessions (token, user_id, expires_at) VALUES (?, ?, ?)", (token, row["id"], expires))
        conn.commit()
        conn.close()
        self.log_action(username, "LOGIN", "Issued session token")
        return {"token": token, "username": row["username"], "role": row["role"], "expires_at": expires}

    def get_user_by_token(self, token):
        if not token:
            return None
        conn = self._connect()
        row = conn.execute(
            """
            SELECT u.*, s.expires_at
            FROM sessions s
            JOIN users u ON u.id = s.user_id
            WHERE s.token = ?
            """,
            (token,)
        ).fetchone()
        conn.close()
        if not row:
            return None
        if datetime.fromisoformat(row["expires_at"]) < datetime.now(timezone.utc):
            return None
        return dict(row)

    def delete_session(self, token):
        conn = self._connect()
        conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
        conn.commit()
        conn.close()

    def get_used_bytes(self, owner_id):
        conn = self._connect()
        row = conn.execute("SELECT COALESCE(SUM(size_bytes), 0) AS used FROM files WHERE owner_id = ?", (owner_id,)).fetchone()
        conn.close()
        return int(row["used"])

    def upsert_file(self, owner_id, folder, filename, size_bytes, sha256, storage_relpath):
        conn = self._connect()
        existing = conn.execute(
            "SELECT id, version FROM files WHERE owner_id = ? AND folder = ? AND filename = ?",
            (owner_id, folder, filename)
        ).fetchone()
        if existing:
            new_version = int(existing["version"]) + 1
            conn.execute(
                "UPDATE files SET size_bytes = ?, sha256 = ?, version = ?, storage_relpath = ?, uploaded_at = ? WHERE id = ?",
                (size_bytes, sha256, new_version, storage_relpath, now_iso(), existing["id"])
            )
            file_id = existing["id"]
        else:
            new_version = 1
            cur = conn.execute(
                "INSERT INTO files (owner_id, folder, filename, size_bytes, sha256, version, storage_relpath, uploaded_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (owner_id, folder, filename, size_bytes, sha256, new_version, storage_relpath, now_iso())
            )
            file_id = cur.lastrowid
        conn.commit()
        row = conn.execute("SELECT * FROM files WHERE id = ?", (file_id,)).fetchone()
        conn.close()
        return dict(row)

    def list_files(self, owner_id):
        conn = self._connect()
        rows = conn.execute(
            "SELECT id, folder, filename, size_bytes, sha256, version, uploaded_at FROM files WHERE owner_id = ? ORDER BY uploaded_at DESC",
            (owner_id,)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def get_file(self, file_id, owner_id=None):
        conn = self._connect()
        if owner_id is None:
            row = conn.execute("SELECT * FROM files WHERE id = ?", (file_id,)).fetchone()
        else:
            row = conn.execute("SELECT * FROM files WHERE id = ? AND owner_id = ?", (file_id, owner_id)).fetchone()
        conn.close()
        return dict(row) if row else None

    def delete_file(self, file_id, owner_id):
        conn = self._connect()
        row = conn.execute("SELECT * FROM files WHERE id = ? AND owner_id = ?", (file_id, owner_id)).fetchone()
        if not row:
            conn.close()
            return None
        conn.execute("DELETE FROM share_links WHERE file_id = ?", (file_id,))
        conn.execute("DELETE FROM files WHERE id = ?", (file_id,))
        conn.commit()
        conn.close()
        return dict(row)

    def create_share_link(self, file_id, ttl_hours=24):
        share_token = secrets.token_urlsafe(16)
        expires = (datetime.now(timezone.utc) + timedelta(hours=ttl_hours)).isoformat()
        conn = self._connect()
        conn.execute(
            "INSERT INTO share_links (share_token, file_id, expires_at, download_count) VALUES (?, ?, ?, 0)",
            (share_token, file_id, expires)
        )
        conn.commit()
        conn.close()
        return {"share_token": share_token, "expires_at": expires}

    def resolve_share_link(self, share_token):
        conn = self._connect()
        row = conn.execute(
            """
            SELECT sl.share_token, sl.expires_at, sl.download_count, f.*
            FROM share_links sl
            JOIN files f ON f.id = sl.file_id
            WHERE sl.share_token = ?
            """,
            (share_token,)
        ).fetchone()
        if not row:
            conn.close()
            return None
        if datetime.fromisoformat(row["expires_at"]) < datetime.now(timezone.utc):
            conn.close()
            return None
        conn.execute("UPDATE share_links SET download_count = download_count + 1 WHERE share_token = ?", (share_token,))
        conn.commit()
        conn.close()
        return dict(row)

    def log_action(self, username, action, detail):
        conn = self._connect()
        conn.execute(
            "INSERT INTO audit_logs (username, action, detail, created_at) VALUES (?, ?, ?, ?)",
            (username, action, detail, now_iso())
        )
        conn.commit()
        conn.close()

    def get_audit_logs(self, username, limit=25):
        conn = self._connect()
        rows = conn.execute(
            "SELECT action, detail, created_at FROM audit_logs WHERE username = ? ORDER BY id DESC LIMIT ?",
            (username, limit)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def get_system_stats(self):
        conn = self._connect()
        users = conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
        files = conn.execute("SELECT COUNT(*) AS c, COALESCE(SUM(size_bytes), 0) AS s FROM files").fetchone()
        shares = conn.execute("SELECT COUNT(*) AS c FROM share_links").fetchone()["c"]
        conn.close()
        return {
            "total_users": int(users),
            "total_files": int(files["c"]),
            "total_storage_bytes": int(files["s"]),
            "active_share_links": int(shares)
        }
