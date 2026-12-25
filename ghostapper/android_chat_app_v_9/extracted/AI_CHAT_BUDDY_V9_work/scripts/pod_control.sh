#!/usr/bin/env bash
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$REPO_ROOT/scripts/_load_runpod_env.sh"
mkdir -p "$REPO_ROOT/logs/terminal"
LOG="$REPO_ROOT/logs/terminal/pod_control_$(date -u +%Y%m%d_%H%M%S).log"
exec > >(tee -a "$LOG") 2>&1

echo "AI Chat Buddy Pod Control"
echo "Repo: $REPO_ROOT"
echo "Log: $LOG"
echo
echo "1) Backend self-check"
echo "2) Start backend"
echo "3) Build Android"
echo "4) Collect logs/state bundle"
echo "5) Show current state"
echo "6) GitHub push APPROVAL_REQUIRED"
echo "7) Exit"
read -r -p "Choose: " choice
case "$choice" in
  1) "$REPO_ROOT/scripts/runpod_self_check.sh" ;;
  2) "$REPO_ROOT/scripts/runpod_start_backend.sh" ;;
  3) "$REPO_ROOT/scripts/runpod_build_android.sh" ;;
  4) "$REPO_ROOT/scripts/runpod_collect_logs.sh"; "$REPO_ROOT/scripts/export_state_bundle.sh" ;;
  5) cat "$REPO_ROOT/ops_state/CURRENT_STATE.md"; echo; cat "$REPO_ROOT/STARTUP_TRUTH_REPORT.md" ;;
  6) echo "BLOCKED unless APPROVED_GITHUB_PUSH=true"; "$REPO_ROOT/scripts/runpod_push_to_github_APPROVAL_REQUIRED.sh" ;;
  *) echo "No action." ;;
esac
