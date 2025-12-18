# readme-dev.md
**Developer notes for picalapse (Raspberry Pi timelapse controller)**

This document is for developers working *on the Raspberry Pi itself* (typically via SSH).
It covers environment setup, Picamera2 installation gotchas, and a **from-scratch systemd setup**
that survives reboots.

---

## Scope and assumptions

- Raspberry Pi OS (Trixie / Debian-based)
- You develop and run on the Pi (SSH is fine)
- You use **uv** to run commands (`uv run ...`)
- `picalapse` is Pi-only (Picamera2 / libcamera)

---

## Picamera2: APT vs pip (important)

### Option A (recommended): Use APT for Picamera2

```bash
sudo apt update
sudo apt install -y python3-picamera2
```

Then install your project *without* dependencies (so uv/pip doesn’t try to reinstall Picamera2):

```bash
cd /home/pi/picalapse
uv pip install -e ".[dev]" --no-deps
```

### Option B: Use pip/uv for Picamera2 (needs headers)

```bash
sudo apt update
sudo apt install -y   libcap-dev   python3-dev   build-essential   pkg-config
```

Then:

```bash
cd /home/pi/picalapse
uv pip install -e ".[dev]"
```

---

## Run locally (developer)

From repo root:

```bash
cd /home/pi/picalapse
uv run picalapse --help
uv run picalapse serve --host 0.0.0.0 --port 8888 --config ./picalapse.toml
```

---

## systemd setup (from scratch, reboot-safe)

### Choose a service user model

You have two valid choices:

**A) Simplest (OK for personal Pi): run as `pi`**
- Fewer moving parts
- Easiest to debug
- Slightly weaker isolation

**B) Best practice: create a dedicated system user `picalapse`**
- Least privilege
- Cleaner separation of data/config
- Recommended if this will run unattended long-term

This guide uses **B**.

---

### 1) Create a dedicated system user

```bash
sudo useradd   --system   --home /var/lib/picalapse   --create-home   --shell /usr/sbin/nologin   picalapse
```

Verify:

```bash
getent passwd picalapse
```

---

### 2) Create config and state directories

```bash
sudo mkdir -p /etc/picalapse
sudo mkdir -p /var/lib/picalapse
sudo chown -R picalapse:picalapse /var/lib/picalapse
sudo chmod 0755 /etc/picalapse /var/lib/picalapse
```

Put your config at:

```bash
sudo cp /home/pi/picalapse/picalapse.toml /etc/picalapse/picalapse.toml
sudo chown root:root /etc/picalapse/picalapse.toml
sudo chmod 0644 /etc/picalapse/picalapse.toml
```

---

### 3) Ensure the service can read your repo

Your repo is owned by `pi:pi` under `/home/pi/picalapse`. The `picalapse` service user
needs read/execute access:

```bash
sudo chmod -R o+rX /home/pi/picalapse
```

(For tighter control later, use a shared group; this is fine for now.)

---

### 4) Install and configure the systemd unit

Copy the unit file:

```bash
sudo cp /home/pi/picalapse/deploy/systemd/picalapse.service /etc/systemd/system/picalapse.service
```

Edit it:

```bash
sudo nano /etc/systemd/system/picalapse.service
```

Use this **uv-based** unit (matches your “always `uv run`” workflow):

```ini
[Unit]
Description=Picalapse Camera Controller
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=picalapse
Group=picalapse

# Make uv find the project
WorkingDirectory=/home/pi/picalapse

Environment=PYTHONUNBUFFERED=1

# Do not rely on PATH; use full path to uv
ExecStart=/home/pi/.local/bin/uv run picalapse serve --host 0.0.0.0 --port 8888 --config /etc/picalapse/picalapse.toml

Restart=on-failure
RestartSec=2
NoNewPrivileges=true
PrivateTmp=true

[Install]
WantedBy=multi-user.target
```

> If `/home/pi/.local/bin/uv` differs, replace it with: `command -v uv`

---

### 5) Reload, enable, start

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now picalapse
```

Notes:
- `picalapse` and `picalapse.service` are equivalent names to systemctl.
- `enable` makes it start on reboot.

---

### 6) Check status and logs

```bash
sudo systemctl status picalapse --no-pager
journalctl -u picalapse -n 200 --no-pager
journalctl -u picalapse -f
```

Restart after edits:

```bash
sudo systemctl restart picalapse
```

---

### 7) Debugging checklist

1) Confirm service user exists:
```bash
getent passwd picalapse
```

2) Confirm uv path:
```bash
command -v uv
ls -la /home/pi/.local/bin/uv
```

3) Run the exact ExecStart manually (as root first):
```bash
cd /home/pi/picalapse
/home/pi/.local/bin/uv run picalapse --help
```

4) Emulate systemd’s user (after you create it):
```bash
sudo -u picalapse -H /home/pi/.local/bin/uv run picalapse --help
```

If you previously saw “unknown user picalapse”, that simply meant the user did not exist yet.

---

## Project layout

```
picalapse/
  pyproject.toml
  README.md
  readme-dev.md
  LICENSE
  deploy/
    systemd/
      picalapse.service
      install_picalapse_service.sh
  src/
    picalapse/
      __init__.py
      __main__.py
      logging_setup.py
      api/
        __init__.py
        app.py
        server.py
      cli/
        __init__.py
        main.py
```
