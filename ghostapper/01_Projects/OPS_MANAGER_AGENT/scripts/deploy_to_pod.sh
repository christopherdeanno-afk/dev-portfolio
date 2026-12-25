#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
EXCLUDES_FILE="${ROOT_DIR}/config/pod_sync_excludes.txt"

POD_HOST="${POD_HOST:-103.196.86.88}"
POD_PORT="${POD_PORT:-56394}"
POD_USER="${POD_USER:-root}"
POD_SSH_KEY="${POD_SSH_KEY:-$HOME/.ssh/id_ed25519}"
REMOTE_DIR="${REMOTE_DIR:-/root/OPS_MANAGER_AGENT}"
REMOTE_APP_PORT="${REMOTE_APP_PORT:-8011}"
MARKER_PATH="${OPS_POD_RUNTIME_MARKER_PATH:-/root/.ops_manager_pod_runtime}"

if [[ ! -f "${POD_SSH_KEY}" ]]; then
  echo "Missing SSH key: ${POD_SSH_KEY}"
  exit 1
fi
if [[ ! -f "${EXCLUDES_FILE}" ]]; then
  echo "Missing excludes file: ${EXCLUDES_FILE}"
  exit 1
fi

SSH_CMD=(ssh -o BatchMode=yes -o ConnectTimeout=20 -i "${POD_SSH_KEY}" -p "${POD_PORT}" "${POD_USER}@${POD_HOST}")

echo "Syncing source-only content to ${POD_USER}@${POD_HOST}:${REMOTE_DIR}"
"${SSH_CMD[@]}" "mkdir -p '${REMOTE_DIR}'"

if command -v rsync >/dev/null 2>&1; then
  rsync -az --delete --human-readable \
    --exclude-from="${EXCLUDES_FILE}" \
    -e "ssh -o BatchMode=yes -o ConnectTimeout=20 -i '${POD_SSH_KEY}' -p '${POD_PORT}'" \
    "${ROOT_DIR}/" "${POD_USER}@${POD_HOST}:${REMOTE_DIR}/"
else
  echo "rsync not found; using tar fallback."
  tar -C "${ROOT_DIR}" --exclude-from="${EXCLUDES_FILE}" -czf - . \
    | "${SSH_CMD[@]}" "tar -xzf - -C '${REMOTE_DIR}'"
fi

echo "Installing pod boot auto-recovery hook (/pre_start.sh)."
PRE_START_SCRIPT="$(cat <<EOF
#!/usr/bin/env bash
set -euo pipefail
APP_DIR='${REMOTE_DIR}'
MARKER_PATH='${MARKER_PATH}'
APP_PORT='${REMOTE_APP_PORT}'
LOG_FILE='/var/log/ops_manager_autorecover.log'
mkdir -p \$(dirname "\${LOG_FILE}") >/dev/null 2>&1 || true
{
  echo "[\$(date -Iseconds)] OPS_MANAGER_AGENT auto-recover start"
  if [[ -d "\${APP_DIR}" ]]; then
    mkdir -p \$(dirname "\${MARKER_PATH}") >/dev/null 2>&1 || true
    echo 'OPS_MANAGER_AGENT pod runtime marker' > "\${MARKER_PATH}"
    OPS_MANAGER_ROOT="\${APP_DIR}" \
    OPS_POD_RUNTIME_MARKER_PATH="\${MARKER_PATH}" \
    REMOTE_APP_PORT="\${APP_PORT}" \
    OPS_RUNTIME_REBUILD_ON_BOOT="\${OPS_RUNTIME_REBUILD_ON_BOOT:-1}" \
    OPS_RUNTIME_REBUILD_ASYNC="\${OPS_RUNTIME_REBUILD_ASYNC:-1}" \
    OPS_RUNTIME_INDEX_REBUILD_ON_BOOT="\${OPS_RUNTIME_INDEX_REBUILD_ON_BOOT:-1}" \
    OPS_RUNTIME_VECTOR_SYNC_ON_BOOT="\${OPS_RUNTIME_VECTOR_SYNC_ON_BOOT:-1}" \
    OPS_VECTOR_STORE_RECREATE_ON_SYNC="\${OPS_VECTOR_STORE_RECREATE_ON_SYNC:-1}" \
    bash "\${APP_DIR}/scripts/pod_install_runtime.sh"
  else
    echo "[\$(date -Iseconds)] app dir missing: \${APP_DIR}"
  fi
  echo "[\$(date -Iseconds)] OPS_MANAGER_AGENT auto-recover end"
} >> "\${LOG_FILE}" 2>&1
EOF
)"
printf "%s\n" "${PRE_START_SCRIPT}" | "${SSH_CMD[@]}" "cat > /pre_start.sh && chmod +x /pre_start.sh"

echo "Creating pod runtime marker and running pod-only install script."
"${SSH_CMD[@]}" "mkdir -p \"$(dirname "${MARKER_PATH}")\" && echo 'OPS_MANAGER_AGENT pod runtime marker' > '${MARKER_PATH}'"
"${SSH_CMD[@]}" "OPS_MANAGER_ROOT='${REMOTE_DIR}' \
OPS_POD_RUNTIME_MARKER_PATH='${MARKER_PATH}' \
REMOTE_APP_PORT='${REMOTE_APP_PORT}' \
OPS_RUNTIME_REBUILD_ON_BOOT='${OPS_RUNTIME_REBUILD_ON_BOOT:-1}' \
OPS_RUNTIME_REBUILD_ASYNC='${OPS_RUNTIME_REBUILD_ASYNC:-1}' \
OPS_RUNTIME_INDEX_REBUILD_ON_BOOT='${OPS_RUNTIME_INDEX_REBUILD_ON_BOOT:-1}' \
OPS_RUNTIME_VECTOR_SYNC_ON_BOOT='${OPS_RUNTIME_VECTOR_SYNC_ON_BOOT:-1}' \
OPS_VECTOR_STORE_RECREATE_ON_SYNC='${OPS_VECTOR_STORE_RECREATE_ON_SYNC:-1}' \
bash '${REMOTE_DIR}/scripts/pod_install_runtime.sh'"

echo "Deployment complete."
echo "Health URL from pod context: http://127.0.0.1:${REMOTE_APP_PORT}/health"
