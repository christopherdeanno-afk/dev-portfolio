#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="${OPS_MANAGER_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
MARKER_PATH="${OPS_POD_RUNTIME_MARKER_PATH:-$HOME/.ops_manager_pod_runtime}"
APP_PORT="${REMOTE_APP_PORT:-8011}"
PID_FILE="${ROOT_DIR}/.ops_uvicorn.pid"
REQ_STAMP_FILE="${ROOT_DIR}/.ops_requirements.sha256"
RUNTIME_REBUILD_PID_FILE="${ROOT_DIR}/.ops_runtime_rebuild.pid"
RUNTIME_REBUILD_LOG="${ROOT_DIR}/logs/runtime_rebuild.out"

if [[ ! -f "${MARKER_PATH}" && "${ALLOW_NON_POD_INSTALL:-0}" != "1" ]]; then
  echo "Blocked by pod-only install guardrail."
  echo "This install script only runs where ${MARKER_PATH} exists."
  echo "If you intentionally need local install, set ALLOW_NON_POD_INSTALL=1."
  exit 2
fi

cd "${ROOT_DIR}"
python3 -m venv .venv
. .venv/bin/activate

REQ_HASH="$(sha256sum requirements.txt | awk '{print $1}')"
PREV_HASH=""
if [[ -f "${REQ_STAMP_FILE}" ]]; then
  PREV_HASH="$(cat "${REQ_STAMP_FILE}")"
fi

if [[ "${REQ_HASH}" != "${PREV_HASH}" ]]; then
  pip install -r requirements.txt
  echo "${REQ_HASH}" > "${REQ_STAMP_FILE}"
  echo "Dependency step: installed/updated."
else
  echo "Dependency step: skipped (requirements unchanged)."
fi

python3 app/bootstrap.py > /tmp/ops_manager_bootstrap_latest.json

if [[ "${SKIP_RESTART:-0}" == "1" ]]; then
  echo "Restart step: skipped."
  exit 0
fi

if [[ -f "${PID_FILE}" ]]; then
  OLD_PID="$(cat "${PID_FILE}" || true)"
  if [[ -n "${OLD_PID}" ]] && kill -0 "${OLD_PID}" 2>/dev/null; then
    kill "${OLD_PID}" || true
    sleep 1
  fi
fi

# If another process still owns the app port, clear it explicitly.
if command -v fuser >/dev/null 2>&1; then
  fuser -k "${APP_PORT}/tcp" >/dev/null 2>&1 || true
  sleep 1
elif command -v ss >/dev/null 2>&1; then
  PORT_PIDS="$(ss -ltnp "( sport = :${APP_PORT} )" 2>/dev/null | sed -nE 's/.*pid=([0-9]+).*/\1/p' | sort -u)"
  if [[ -n "${PORT_PIDS}" ]]; then
    for pid in ${PORT_PIDS}; do
      kill "${pid}" >/dev/null 2>&1 || true
    done
    sleep 1
  fi
fi

nohup .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port "${APP_PORT}" > logs/uvicorn.out 2>&1 < /dev/null &
NEW_PID="$!"
echo "${NEW_PID}" > "${PID_FILE}"
sleep 3

if ! kill -0 "${NEW_PID}" 2>/dev/null; then
  echo "Uvicorn failed to stay up. Recent log lines:"
  tail -n 80 logs/uvicorn.out || true
  exit 3
fi

curl -fsS -m 10 "http://127.0.0.1:${APP_PORT}/health" >/tmp/ops_manager_health_latest.json
echo "Restart step: success. PID=${NEW_PID} port=${APP_PORT}"

if [[ "${OPS_RUNTIME_REBUILD_ON_BOOT:-1}" == "1" ]]; then
  if [[ -f "${RUNTIME_REBUILD_PID_FILE}" ]]; then
    OLD_REBUILD_PID="$(cat "${RUNTIME_REBUILD_PID_FILE}" || true)"
    if [[ -n "${OLD_REBUILD_PID}" ]] && kill -0 "${OLD_REBUILD_PID}" 2>/dev/null; then
      kill "${OLD_REBUILD_PID}" >/dev/null 2>&1 || true
      sleep 1
    fi
  fi
  if [[ "${OPS_RUNTIME_REBUILD_ASYNC:-1}" == "1" ]]; then
    if command -v timeout >/dev/null 2>&1; then
      nohup timeout "${OPS_RUNTIME_REBUILD_TIMEOUT_SEC:-1800}" .venv/bin/python app/scripts/pod_runtime_rebuild.py > "${RUNTIME_REBUILD_LOG}" 2>&1 < /dev/null &
    else
      nohup .venv/bin/python app/scripts/pod_runtime_rebuild.py > "${RUNTIME_REBUILD_LOG}" 2>&1 < /dev/null &
    fi
    REBUILD_PID="$!"
    echo "${REBUILD_PID}" > "${RUNTIME_REBUILD_PID_FILE}"
    echo "Runtime rebuild step: started in background. PID=${REBUILD_PID} log=${RUNTIME_REBUILD_LOG}"
  else
    .venv/bin/python app/scripts/pod_runtime_rebuild.py | tee "${RUNTIME_REBUILD_LOG}"
    echo "Runtime rebuild step: completed."
  fi
else
  echo "Runtime rebuild step: skipped by OPS_RUNTIME_REBUILD_ON_BOOT=0."
fi
