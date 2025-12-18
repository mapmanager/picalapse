# readme-dev.md
**Developer notes for picalapse (Raspberry Pi timelapse controller)**

This document is for developers working *on the Raspberry Pi itself* (typically via SSH).
It explains environment setup, dependency gotchas (notably Picamera2), and systemd deployment.

---

## Scope and assumptions

- Raspberry Pi OS (Trixie / Debian-based)
- Development happens on the Pi (SSH is fine)
- `picalapse` is Pi-only (Picamera2 / libcamera)
- You use **uv** for venv + installs

---

## Python environment

Create and activate a virtual environment:

```bash
cd /path/to/picalapse
uv venv
source .venv/bin/activate
```

---

## Picamera2: APT vs pip (important)

`picamera2` is not pure Python. It pulls in native dependencies (including `python-prctl`), so install choice matters.

### Option A (recommended): Use APT for Picamera2

```bash
sudo apt update
sudo apt install -y python3-picamera2
```

Then install your project without dependencies (so uv/pip doesn’t try to reinstall Picamera2):

```bash
uv pip install -e ".[dev]" --no-deps
```

### Option B: Use pip/uv for Picamera2

If you install Picamera2 via uv/pip, you must install build headers first:

```bash
sudo apt update
sudo apt install -y \
  libcap-dev \
  python3-dev \
  build-essential \
  pkg-config
```

Then:

```bash
uv pip install -e ".[dev]"
```

---

## Installing picalapse (developer mode)

After choosing one Picamera2 strategy above:

```bash
uv pip install -e ".[dev]"
```

Verify the CLI is installed *in the venv*:

```bash
which picalapse
picalapse --help
```

---

---

## Runtime data directory

During development, picalapse writes captured data to a directory defined in
`picalapse.toml` under `[paths].output_dir`.

The current default used in examples is:

    /media/picalapse-data

Create this directory once and make it writable by the `pi` user:

```bash
sudo mkdir -p /media/picalapse-data
sudo chown pi:pi /media/picalapse-data
sudo chmod 755 /media/picalapse-data
```

---

## Running the CLI

If your venv is active, this should work:

```bash
picalapse --help
picalapse serve --port 8888 --config ./picalapse.toml
```

If you don’t want to activate the venv, run through uv:

```bash
uv run picalapse serve --port 8888 --config ./picalapse.toml
```

---

## systemd deployment recipe

Below is a copy/paste friendly recipe. The key rules:

- **Do not rely on PATH** in systemd.
- Use **absolute paths** to your repo and venv.
- Prefer `ExecStart=/…/.venv/bin/picalapse ...` (not `uv run ...`) for reliability.

### 1) Install the service file

Assume your repo lives at:

- `/home/pi/picalapse`
- venv: `/home/pi/picalapse/.venv`

Copy the service into systemd:

```bash
sudo cp /home/pi/picalapse/deploy/systemd/picalapse.service /etc/systemd/system/picalapse.service
```

### 2) Edit the service (set correct paths)

```bash
sudo nano /etc/systemd/system/picalapse.service
```

Use a service like this (adjust paths/port/config):

```ini
[Unit]
Description=picalapse service
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=pi
Group=pi
WorkingDirectory=/home/pi/picalapse

# IMPORTANT: use absolute path to the venv-installed CLI
ExecStart=/home/pi/picalapse/.venv/bin/picalapse serve --port 8888 --config /home/pi/picalapse/picalapse.toml

Restart=on-failure
RestartSec=2

# optional: more predictable logs
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
```

### 3) Reload systemd + enable + start

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now picalapse.service
```

### 4) Check status and logs

```bash
sudo systemctl status picalapse.service --no-pager
journalctl -u picalapse.service -n 200 --no-pager
```

To follow logs live:

```bash
journalctl -u picalapse.service -f
```

To restart after changes:

```bash
sudo systemctl restart picalapse.service
```

---

## Project layout

```
picalapse/
  pyproject.toml
  README.md          # user-facing overview
  readme-dev.md      # this file (developer notes)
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

---

## Linting and testing

```bash
ruff check .
pytest
mypy src/picalapse
```

---

## Common pitfalls

- `picalapse: command not found` usually means:
  - venv not activated, or
  - editable install not done, or
  - running outside `uv run ...`

- Picamera2 via pip/uv without system headers (`libcap-dev`, etc.)

- systemd unit using `ExecStart=picalapse ...` instead of an absolute path

