import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
CONFIG_FILE = BASE_DIR / "sync_config.json"


def file_sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def seed_sample_files(source_dir):
    source_dir.mkdir(parents=True, exist_ok=True)
    samples = {
        "notes/cloud_unit1.txt": "Cloud computing provides on-demand self-service, broad network access, and resource pooling.\n",
        "reports/lab_schedule.csv": "Practical,Topic,Status\n1,JustCloud Storage,Configured\n2,Google Docs,Ready\n",
        "temp_cache.tmp": "temporary data\n"
    }
    for rel, content in samples.items():
        target = source_dir / rel
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")


def sync_folder(config):
    source_dir = BASE_DIR / config["source_dir"]
    vault_dir = BASE_DIR / config["vault_dir"]
    versions_dir = vault_dir / ".versions"
    manifest_file = vault_dir / "manifest.json"
    excluded = set(config.get("excluded_extensions", []))

    seed_sample_files(source_dir)
    vault_dir.mkdir(parents=True, exist_ok=True)
    versions_dir.mkdir(parents=True, exist_ok=True)

    manifest = {}
    if manifest_file.exists():
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))

    uploaded = 0
    skipped = 0
    versioned = 0

    for item in sorted(source_dir.rglob("*")):
        if not item.is_file() or item.suffix.lower() in excluded:
            continue
        rel_path = item.relative_to(source_dir).as_posix()
        current_hash = file_sha256(item)
        dest = vault_dir / rel_path
        prev = manifest.get(rel_path)

        if prev and prev["sha256"] == current_hash and dest.exists():
            skipped += 1
            continue

        if dest.exists():
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            backup = versions_dir / f"{rel_path}.{stamp}"
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dest, backup)
            versioned += 1

        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(item, dest)
        manifest[rel_path] = {
            "sha256": current_hash,
            "size_bytes": item.stat().st_size,
            "synced_at": datetime.now(timezone.utc).isoformat()
        }
        uploaded += 1

    manifest_file.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return {"uploaded": uploaded, "skipped": skipped, "versioned": versioned, "total_tracked": len(manifest)}


def restore_file(config, rel_path, destination_dir):
    vault_file = BASE_DIR / config["vault_dir"] / rel_path
    out_path = BASE_DIR / destination_dir / rel_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(vault_file, out_path)
    return out_path


def main():
    config = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    first_run = sync_folder(config)
    print("Initial sync:", json.dumps(first_run))

    sample_note = BASE_DIR / config["source_dir"] / "notes" / "cloud_unit1.txt"
    with sample_note.open("a", encoding="utf-8") as handle:
        handle.write("Updated with rapid elasticity and measured service.\n")

    second_run = sync_folder(config)
    print("Incremental sync:", json.dumps(second_run))

    restored = restore_file(config, "notes/cloud_unit1.txt", "restored_files")
    print("Restored file:", restored.name)


if __name__ == "__main__":
    main()
