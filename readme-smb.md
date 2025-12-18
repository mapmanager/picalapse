# readme-smb.md
**SMB (Samba) setup on Raspberry Pi OS Trixie 64-bit**

This document describes a minimal, reliable Samba (SMB) setup for a headless
Raspberry Pi running Raspberry Pi OS Trixie (Debian-based). The primary goal is
to allow file access from macOS (Finder / VS Code) while all execution and system
control is done via SSH.

This setup assumes:
- You connect by **IP address** (not hostname)
- You use **SSH** for control and execution
- Samba is for file access only

---

## 1. Install Samba

```bash
sudo apt update
sudo apt install -y samba samba-common-bin
```

Verify that the SMB daemon is installed:

```bash
systemctl status smbd
```

---

## 2. Confirm user account

This recipe assumes a standard user account (e.g. `pi`).

```bash
whoami
```

If needed, create the user:

```bash
sudo adduser pi
```

---

## 3. Set Samba password

Samba uses its own password database (separate from Linux login passwords).

```bash
sudo smbpasswd -a pi
```

Enable the Samba user:

```bash
sudo smbpasswd -e pi
```

---

## 4. Configure the Samba share

Edit the Samba configuration file:

```bash
sudo nano /etc/samba/smb.conf
```

Add the following block **at the end of the file**:

```ini
[pihome]
   path = /home/pi
   browseable = yes
   writable = yes
   read only = no
   valid users = pi
   create mask = 0644
   directory mask = 0755
   hide dot files = yes
   veto files = /._*/.DS_Store/
```

Optional (recommended) global settings to ensure local authentication behaves
predictably:

```ini
[global]
   server role = standalone server
   map to guest = never
```

Save and exit.

---

## 5. Restart and enable SMB service

Only `smbd` is required for this workflow. The legacy NetBIOS service (`nmbd`)
is not needed when connecting by IP address.

```bash
sudo systemctl restart smbd
sudo systemctl enable smbd
```

(Optional) Explicitly disable NetBIOS name service:

```bash
sudo systemctl disable --now nmbd
```

---

## 6. Firewall (usually not required)

Raspberry Pi OS typically does not enable a firewall by default. If you are
using `ufw`, allow Samba:

```bash
sudo ufw allow samba
```

---

## 7. Connect from macOS (Finder)

1. Open **Finder**
2. Select **Go → Connect to Server**
3. Enter:

   ```
   smb://<pi-ip-address>/pihome
   ```

4. Login using:
   - Username: `pi`
   - Password: (the Samba password you set)

The share will appear as a mounted network drive.

---

## 8. Connect from macOS (Terminal)

```bash
mkdir -p ~/mnt/pi
mount_smbfs //pi@<pi-ip-address>/pihome ~/mnt/pi
```

Unmount:

```bash
umount ~/mnt/pi
```

---

## 9. VS Code workflows

### Option A — VS Code with SMB mount
- Mount the SMB share
- Open the mounted folder in VS Code
- Simple and reliable for browsing/editing files

### Option B — VS Code Remote SSH (recommended for Python)
- Install the **Remote – SSH** extension
- Connect directly to the Pi
- Edit files in-place over SSH
- Use SMB only for bulk file transfer if needed

You can safely mix both approaches.

---

## 10. Service control and logs

```bash
# service status
systemctl status smbd

# stop/start
sudo systemctl stop smbd
sudo systemctl start smbd

# logs
journalctl -u smbd -f
```

---

## 11. Common issues

### Permission denied when accessing files

Check ownership:

```bash
ls -ld /home/pi
```

Fix if needed:

```bash
sudo chown -R pi:pi /home/pi
```

---

### macOS repeatedly asks for password

- Remove old credentials in **Keychain Access**
- Reconnect to the SMB share

---

### Slow performance

- Normal for SMB on a Raspberry Pi
- Use wired Ethernet if possible
- Avoid browsing very large directories in Finder

---

## Summary

- `smbd` is required
- `nmbd` (NetBIOS) is not required for IP-based connections
- SMB provides file access only
- SSH remains the authoritative control channel

This setup is stable, minimal, and works unchanged on Debian and Raspberry Pi OS
Trixie.
