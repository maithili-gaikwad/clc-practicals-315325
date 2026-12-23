import json
import shutil
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATASTORE_DIR = BASE_DIR / "vmware_datastore"


class VirtualMachineManager:
    def __init__(self, datastore):
        self.datastore = Path(datastore)
        self.datastore.mkdir(parents=True, exist_ok=True)
        self.registry_file = self.datastore / "vm_registry.json"
        if not self.registry_file.exists():
            self._save_registry({})

    def _load_registry(self):
        return json.loads(self.registry_file.read_text(encoding="utf-8"))

    def _save_registry(self, data):
        self.registry_file.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def create_vm(self, name, guest_os, vcpus, ram_mb, disk_gb, network="NAT"):
        registry = self._load_registry()
        vm_dir = self.datastore / name
        vm_dir.mkdir(parents=True, exist_ok=True)

        vmx_content = "\n".join([
            '.encoding = "UTF-8"',
            'config.version = "8"',
            f'displayName = "{name}"',
            f'guestOS = "{guest_os}"',
            f'numvcpus = "{vcpus}"',
            f'memsize = "{ram_mb}"',
            f'ethernet0.connectionType = "{network.lower()}"',
            f'scsi0:0.fileName = "{name}.vmdk"'
        ])
        (vm_dir / f"{name}.vmx").write_text(vmx_content, encoding="utf-8")
        (vm_dir / f"{name}.vmdk").write_text(f"VMDK_DESCRIPTOR size_gb={disk_gb}\n", encoding="utf-8")

        registry[name] = {
            "name": name,
            "guest_os": guest_os,
            "vcpus": vcpus,
            "ram_mb": ram_mb,
            "disk_gb": disk_gb,
            "network": network,
            "state": "POWERED_OFF",
            "snapshots": [],
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        self._save_registry(registry)
        return registry[name]

    def set_power_state(self, name, state):
        registry = self._load_registry()
        registry[name]["state"] = state
        self._save_registry(registry)
        return registry[name]

    def create_snapshot(self, name, snapshot_label):
        registry = self._load_registry()
        vm_dir = self.datastore / name
        snap_file = vm_dir / f"{snapshot_label}.vmsn"
        snap_file.write_text(f"SNAPSHOT {snapshot_label} {datetime.now(timezone.utc).isoformat()}\n", encoding="utf-8")
        registry[name]["snapshots"].append(snapshot_label)
        self._save_registry(registry)
        return registry[name]

    def delete_vm(self, name):
        registry = self._load_registry()
        if registry[name]["state"] != "POWERED_OFF":
            raise RuntimeError("VM must be powered off before deletion.")
        vm_dir = self.datastore / name
        if vm_dir.exists():
            shutil.rmtree(vm_dir)
        del registry[name]
        self._save_registry(registry)
        return True


def main():
    mgr = VirtualMachineManager(DATASTORE_DIR)
    vm = mgr.create_vm("PrivateCloud-Ubuntu-VM01", "ubuntu-64", 2, 4096, 20, "NAT")
    print("Created VM:", vm["name"], "State:", vm["state"])

    vm = mgr.set_power_state("PrivateCloud-Ubuntu-VM01", "RUNNING")
    print("Powered On:", vm["name"], "State:", vm["state"])

    vm = mgr.create_snapshot("PrivateCloud-Ubuntu-VM01", "Clean_Base_State")
    print("Snapshots:", vm["snapshots"])

    vm = mgr.set_power_state("PrivateCloud-Ubuntu-VM01", "POWERED_OFF")
    print("Powered Off:", vm["name"], "State:", vm["state"])

    mgr.delete_vm("PrivateCloud-Ubuntu-VM01")
    print("Deleted VM from disk cleanly. Remaining VMs:", len(mgr._load_registry()))


if __name__ == "__main__":
    main()
