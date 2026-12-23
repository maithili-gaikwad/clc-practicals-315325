import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
CLUSTER_DIR = BASE_DIR / "hdfs_cluster"


class DataNode:
    def __init__(self, node_id, root_dir):
        self.node_id = node_id
        self.alive = True
        self.block_dir = Path(root_dir) / node_id
        self.block_dir.mkdir(parents=True, exist_ok=True)
        self.last_heartbeat = datetime.now(timezone.utc).isoformat()

    def write_block(self, block_id, data):
        (self.block_dir / block_id).write_bytes(data)

    def read_block(self, block_id):
        if not self.alive:
            raise RuntimeError(f"DataNode {self.node_id} is offline")
        return (self.block_dir / block_id).read_bytes()

    def block_count(self):
        return sum(1 for _ in self.block_dir.iterdir())


class NameNode:
    def __init__(self, cluster_dir, block_size=64, replication_factor=3):
        self.cluster_dir = Path(cluster_dir)
        self.block_size = block_size
        self.replication_factor = replication_factor
        self.datanodes = {
            f"dn-{i}": DataNode(f"dn-{i}", self.cluster_dir)
            for i in range(1, 5)
        }
        self.namespace = {}

    def _select_nodes(self, count, exclude=None):
        excluded = set(exclude or [])
        candidates = [
            dn for dn in self.datanodes.values()
            if dn.alive and dn.node_id not in excluded
        ]
        candidates.sort(key=lambda dn: dn.block_count())
        return candidates[:count]

    def put_file(self, hdfs_path, content):
        raw = content.encode("utf-8") if isinstance(content, str) else content
        blocks = []
        for idx in range(0, len(raw), self.block_size):
            chunk = raw[idx:idx + self.block_size]
            block_id = f"blk_{hashlib.sha1(f'{hdfs_path}:{idx}'.encode()).hexdigest()[:10]}"
            targets = self._select_nodes(self.replication_factor)
            for dn in targets:
                dn.write_block(block_id, chunk)
            blocks.append({
                "block_id": block_id,
                "size": len(chunk),
                "checksum": hashlib.sha256(chunk).hexdigest()[:16],
                "locations": [dn.node_id for dn in targets]
            })
        self.namespace[hdfs_path] = {
            "size": len(raw),
            "replication": self.replication_factor,
            "blocks": blocks
        }
        return self.namespace[hdfs_path]

    def get_file(self, hdfs_path):
        meta = self.namespace[hdfs_path]
        chunks = []
        for blk in meta["blocks"]:
            data = None
            for node_id in blk["locations"]:
                dn = self.datanodes[node_id]
                if dn.alive:
                    data = dn.read_block(blk["block_id"])
                    break
            if data is None:
                raise RuntimeError(f"Block {blk['block_id']} unavailable")
            chunks.append(data)
        return b"".join(chunks).decode("utf-8")

    def fail_datanode(self, node_id):
        self.datanodes[node_id].alive = False

    def heartbeat_and_rebalance(self):
        replicated = 0
        for meta in self.namespace.values():
            for blk in meta["blocks"]:
                live_locs = [n for n in blk["locations"] if self.datanodes[n].alive]
                missing = self.replication_factor - len(live_locs)
                if missing > 0 and live_locs:
                    source_data = self.datanodes[live_locs[0]].read_block(blk["block_id"])
                    new_nodes = self._select_nodes(missing, exclude=live_locs)
                    for dn in new_nodes:
                        dn.write_block(blk["block_id"], source_data)
                        live_locs.append(dn.node_id)
                        replicated += 1
                blk["locations"] = live_locs
        return replicated


def main():
    nn = NameNode(CLUSTER_DIR, block_size=64, replication_factor=3)
    sample_text = (
        "HDFS distributes large files into fixed-size blocks across DataNodes. "
        "The NameNode tracks block locations, processes DataNode heartbeats, "
        "and restores replication automatically if a node fails."
    )
    meta = nn.put_file("/user/cloudlab/input/cluster_notes.txt", sample_text)
    print("Stored file metadata:", json.dumps(meta, indent=2))

    nn.fail_datanode("dn-1")
    repaired = nn.heartbeat_and_rebalance()
    print(f"Simulated dn-1 failure. Re-replicated blocks: {repaired}")

    restored = nn.get_file("/user/cloudlab/input/cluster_notes.txt")
    print("Integrity verified:", restored == sample_text)


if __name__ == "__main__":
    main()
