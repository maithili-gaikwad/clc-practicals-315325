import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
STORAGE_ROOT = BASE_DIR / "openstack_storage_data"


class SwiftObjectStore:
    def __init__(self, root):
        self.root = Path(root) / "swift"
        self.root.mkdir(parents=True, exist_ok=True)
        self.meta_file = self.root / "metadata.json"
        if not self.meta_file.exists():
            self._save_meta({})

    def _load_meta(self):
        return json.loads(self.meta_file.read_text(encoding="utf-8"))

    def _save_meta(self, data):
        self.meta_file.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def create_container(self, container_name):
        meta = self._load_meta()
        (self.root / container_name).mkdir(parents=True, exist_ok=True)
        meta.setdefault(container_name, {"created_at": datetime.now(timezone.utc).isoformat(), "objects": {}})
        self._save_meta(meta)

    def put_object(self, container_name, object_name, payload, content_type="text/plain"):
        raw = payload.encode("utf-8") if isinstance(payload, str) else payload
        obj_path = self.root / container_name / object_name
        obj_path.parent.mkdir(parents=True, exist_ok=True)
        obj_path.write_bytes(raw)
        etag = hashlib.sha256(raw).hexdigest()
        meta = self._load_meta()
        meta[container_name]["objects"][object_name] = {
            "etag": etag,
            "size_bytes": len(raw),
            "content_type": content_type,
            "uploaded_at": datetime.now(timezone.utc).isoformat()
        }
        self._save_meta(meta)
        return meta[container_name]["objects"][object_name]

    def get_object(self, container_name, object_name):
        return (self.root / container_name / object_name).read_bytes()

    def list_objects(self, container_name):
        meta = self._load_meta()
        return list(meta[container_name]["objects"].keys())


class CinderBlockStore:
    def __init__(self, root):
        self.root = Path(root) / "cinder"
        self.root.mkdir(parents=True, exist_ok=True)
        self.vol_file = self.root / "volumes.json"
        if not self.vol_file.exists():
            self._save({})

    def _load(self):
        return json.loads(self.vol_file.read_text(encoding="utf-8"))

    def _save(self, data):
        self.vol_file.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def create_volume(self, name, size_gb):
        vols = self._load()
        vol_id = str(uuid.uuid4())[:8]
        vols[vol_id] = {
            "id": vol_id,
            "name": name,
            "size_gb": size_gb,
            "status": "available",
            "attached_to": None,
            "snapshots": [],
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        self._save(vols)
        return vols[vol_id]

    def attach_volume(self, vol_id, instance_name):
        vols = self._load()
        vols[vol_id]["status"] = "in-use"
        vols[vol_id]["attached_to"] = instance_name
        self._save(vols)
        return vols[vol_id]

    def create_snapshot(self, vol_id, snap_name):
        vols = self._load()
        vols[vol_id]["snapshots"].append({
            "name": snap_name,
            "created_at": datetime.now(timezone.utc).isoformat()
        })
        self._save(vols)
        return vols[vol_id]

    def detach_volume(self, vol_id):
        vols = self._load()
        vols[vol_id]["status"] = "available"
        vols[vol_id]["attached_to"] = None
        self._save(vols)
        return vols[vol_id]


def main():
    swift = SwiftObjectStore(STORAGE_ROOT)
    swift.create_container("clc-lab-bucket")
    obj_info = swift.put_object(
        "clc-lab-bucket",
        "sample_dataset.csv",
        "id,service,region\n1,Swift,RegionOne\n2,Cinder,RegionOne\n",
        "text/csv"
    )
    print("Swift Object Uploaded:", obj_info["etag"][:16], "Size:", obj_info["size_bytes"])
    print("Swift Container Objects:", swift.list_objects("clc-lab-bucket"))

    cinder = CinderBlockStore(STORAGE_ROOT)
    vol = cinder.create_volume("clc-data-vol", 5)
    vol = cinder.attach_volume(vol["id"], "nova-web-01")
    vol = cinder.create_snapshot(vol["id"], "clc-data-snap1")
    print("Cinder Volume:", vol["name"], "Status:", vol["status"], "Attached:", vol["attached_to"])
    vol = cinder.detach_volume(vol["id"])
    print("Cinder Volume After Detach:", vol["status"])


if __name__ == "__main__":
    main()
