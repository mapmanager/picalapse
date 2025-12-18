# path: deploy/systemd/install_picalapse_service.sh
#!/usr/bin/env bash
set -euo pipefail

#!/usr/bin/env bash
set -euo pipefail

# -----------------------------------------------------------------------------
# PRODUCTION / DEPLOYMENT SCRIPT
#
# This script installs picalapse as a systemd service.
#
# ⚠️ NOT intended for day-to-day development.
# ⚠️ Assumes:
#   - picalapse.toml already exists and is finalized
#   - system-wide paths (/etc, /var/lib) are desired
#
# During development, run:
#   uv run picalapse serve
# -----------------------------------------------------------------------------

if [[ "${PICALAPSE_PROD_INSTALL:-}" != "yes" ]]; then
  echo "ERROR: This script is for production installs only."
  echo "Set PICALAPSE_PROD_INSTALL=yes to proceed."
  exit 1
fi

# to run
# PICALAPSE_PROD_INSTALL=yes sudo ./install_picalapse_service.sh

SERVICE_NAME="picalapse"
SERVICE_USER="picalapse"

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
UNIT_SRC="${REPO_ROOT}/deploy/systemd/picalapse.service"
UNIT_DST="/etc/systemd/system/picalapse.service"

CONFIG_SRC="./picalapse.toml"
CONFIG_DST_DIR="/etc/picalapse"
CONFIG_DST="${CONFIG_DST_DIR}/picalapse.toml"

OUTPUT_ROOT="/mnt/usb/picalapse"
PORT="8888"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --config) CONFIG_SRC="$2"; shift 2 ;;
    --output-root) OUTPUT_ROOT="$2"; shift 2 ;;
    --port) PORT="$2"; shift 2 ;;
    -h|--help)
      echo "Usage: $0 [--config ./picalapse.toml] [--output-root /mnt/usb/picalapse] [--port 8888]"
      exit 0 ;;
    *) echo "Unknown argument: $1"; exit 2 ;;
  esac
done

[[ -f "$UNIT_SRC" ]] || { echo "ERROR: unit missing: $UNIT_SRC"; exit 1; }
[[ -f "$CONFIG_SRC" ]] || { echo "ERROR: config missing: $CONFIG_SRC"; exit 1; }

echo "==> Creating service user '${SERVICE_USER}' (if missing)"
sudo useradd --system --create-home --home-dir /var/lib/picalapse --shell /usr/sbin/nologin "$SERVICE_USER" 2>/dev/null || true

echo "==> Ensuring output root exists and is writable: ${OUTPUT_ROOT}"
sudo mkdir -p "$OUTPUT_ROOT"
sudo chown -R "$SERVICE_USER:$SERVICE_USER" "$OUTPUT_ROOT"

echo "==> Installing config to ${CONFIG_DST}"
sudo mkdir -p "$CONFIG_DST_DIR"
sudo cp "$CONFIG_SRC" "$CONFIG_DST"
sudo chown root:root "$CONFIG_DST"
sudo chmod 644 "$CONFIG_DST"

echo "==> Copying systemd unit to ${UNIT_DST}"
sudo cp "$UNIT_SRC" "$UNIT_DST"

echo "==> Setting port=${PORT} in installed unit"
sudo sed -i "s/--port 8888/--port ${PORT}/" "$UNIT_DST"

echo "==> Reloading systemd and enabling service"
sudo systemctl daemon-reload
sudo systemctl enable --now "${SERVICE_NAME}"

echo "==> Done."
echo "  sudo systemctl status ${SERVICE_NAME} --no-pager"
echo "  journalctl -u ${SERVICE_NAME} -f"
