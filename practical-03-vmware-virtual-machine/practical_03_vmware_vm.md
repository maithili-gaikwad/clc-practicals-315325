# Practical 3: Create and Delete Virtual Machines Using VMware (Private Cloud)

**Course:** Cloud Computing (315325) — MSBTE Semester 5 (K Scheme)  
**Learning Outcome (LLO 3.1 / CO2):** Create virtual environment.

---

## 1. Aim
To create, configure, boot, snapshot, verify, and cleanly delete a Virtual Machine (VM) using VMware Workstation / ESXi in a private cloud environment.

## 2. Requirements
- Host OS: Windows 10/11 (64-bit) with Intel VT-x / AMD-V enabled in BIOS
- Hypervisor: VMware Workstation Pro / Player (Type-2) or VMware ESXi (Type-1)
- Guest OS ISO: Ubuntu Server 24.04 LTS (`ubuntu-24.04-live-server-amd64.iso`)
- Allocated Resources: 2 vCPUs, 4 GB RAM, 20 GB Thin-Provisioned Virtual Disk (`.vmdk`), NAT Network Adapter

## 3. Procedure
### Part A — Creating a Virtual Machine in VMware
1. Launch **VMware Workstation** and select **File -> New Virtual Machine**.
2. Choose **Typical (Recommended)** and select the downloaded Ubuntu Server ISO under **Installer disc image file**.
3. Set VM Name as `PrivateCloud-Ubuntu-VM01` and select the datastore folder.
4. Allocate **20 GB** maximum disk size and select **Store virtual disk as a single file** (or split into multiple files).
5. Click **Customize Hardware**:
   - Memory: `4096 MB`
   - Processors: `2 cores`
   - Network Adapter: `NAT` (or `Bridged` for direct LAN IP)
6. Click **Finish** to generate the `.vmx` configuration and `.vmdk` virtual disk.
7. Power on the VM, complete the Ubuntu Server installation, and verify IP address (`ip addr`) and network connectivity (`ping -c 4 8.8.8.8`).
8. Take a baseline snapshot (**VM -> Snapshot -> Take Snapshot -> Clean_Base_State**).

### Part B — Deleting the Virtual Machine After Completion
1. Shut down the guest OS cleanly (`sudo shutdown -h now`) or select **VM -> Power -> Shut Down Guest**.
2. Verify the VM state is **Powered Off** (never delete a running/suspended VM).
3. Right-click `PrivateCloud-Ubuntu-VM01` in the Library pane and choose **Manage -> Delete from Disk**.
4. Confirm permanent removal so the `.vmx`, `.vmdk`, `.nvram`, and snapshot files are freed from storage.

## 4. Files Included
- `ubuntu_private_cloud.vmx` — VMware Virtual Machine configuration descriptor.
- `vm_lifecycle.py` — Private cloud VM lifecycle manager script demonstrating create, boot, snapshot, status inspection, power-off, and delete-from-disk workflows.

### Run Command
```bash
python vm_lifecycle.py
```
