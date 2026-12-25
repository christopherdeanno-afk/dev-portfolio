#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="${OPS_MANAGER_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
MARKER_PATH="${OPS_POD_RUNTIME_MARKER_PATH:-$HOME/.ops_manager_pod_runtime}"

if [[ ! -f "${MARKER_PATH}" ]]; then
  echo "Blocked: push_source_from_pod.sh must run on the pod runtime."
  echo "Missing marker file: ${MARKER_PATH}"
  exit 2
fi

REPO_URL="${1:-}"
BRANCH="${2:-main}"
COMMIT_MSG="${COMMIT_MSG:-chore: sync OPS_MANAGER_AGENT source from pod}"
INCLUDE_FILE="${ROOT_DIR}/config/source_push_include.txt"

cd "${ROOT_DIR}"

if [[ ! -d .git ]]; then
  git init
fi

if [[ -n "${GIT_AUTHOR_NAME:-}" ]]; then
  git config user.name "${GIT_AUTHOR_NAME}"
fi
if [[ -n "${GIT_AUTHOR_EMAIL:-}" ]]; then
  git config user.email "${GIT_AUTHOR_EMAIL}"
fi

if [[ -z "$(git config user.name || true)" || -z "$(git config user.email || true)" ]]; then
  echo "Git identity missing. Set GIT_AUTHOR_NAME and GIT_AUTHOR_EMAIL."
  exit 3
fi

if [[ -n "${REPO_URL}" ]]; then
  if git remote get-url origin >/dev/null 2>&1; then
    git remote set-url origin "${REPO_URL}"
  else
    git remote add origin "${REPO_URL}"
  fi
fi

if ! git remote get-url origin >/dev/null 2>&1; then
  echo "No origin remote configured. Pass repo URL as first argument."
  exit 4
fi

if [[ ! -f "${INCLUDE_FILE}" ]]; then
  echo "Missing source include allowlist: ${INCLUDE_FILE}"
  exit 5
fi

mapfile -t INCLUDE_PATHS < <(sed 's/#.*$//' "${INCLUDE_FILE}" | sed '/^[[:space:]]*$/d')
if [[ "${#INCLUDE_PATHS[@]}" -eq 0 ]]; then
  echo "Source include allowlist is empty: ${INCLUDE_FILE}"
  exit 6
fi

git add -A -- "${INCLUDE_PATHS[@]}"

if git diff --cached --quiet; then
  echo "No source changes to commit."
  exit 0
fi

git commit -m "${COMMIT_MSG}"
git branch -M "${BRANCH}"
git push -u origin "${BRANCH}"
echo "Push complete."
