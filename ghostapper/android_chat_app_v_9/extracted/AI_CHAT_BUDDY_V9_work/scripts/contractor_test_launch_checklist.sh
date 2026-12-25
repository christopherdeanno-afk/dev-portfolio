#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

mkdir -p logs/contractor_evidence logs/terminal logs/self_checks logs/errors ops_state

echo "AI Chat Buddy contractor test-launch checklist"
echo "Root: $ROOT_DIR"
echo

echo "1) Python compile"
python -m compileall backend/app | tee logs/contractor_evidence/python_compile.log

echo
echo "2) Backend tests"
python -m pytest -q backend/app/tests | tee logs/contractor_evidence/backend_pytest.log

echo
echo "3) Secret scan quick check"
python - <<'PY' | tee logs/contractor_evidence/secret_scan.log
from pathlib import Path
import re, sys
root = Path(".")
skip_dirs = {".git", ".pytest_cache", "__pycache__", ".gradle", "build", ".venv", "venv", "logs"}
patterns = [re.compile(r"sk-[A-Za-z0-9_-]{30,}"), re.compile(r"OPENAI_API_KEY=sk-")]
hits = []
for path in root.rglob("*"):
    if path.is_dir():
        continue
    if any(part in skip_dirs for part in path.parts):
        continue
    if str(path) == "scripts/contractor_test_launch_checklist.sh":
        continue
    if path.suffix.lower() in {".zip", ".png", ".jpg", ".jpeg", ".webp", ".apk", ".aab", ".db"}:
        continue
    try:
        text = path.read_text(errors="ignore")
    except Exception:
        continue
    for pat in patterns:
        if pat.search(text):
            hits.append(str(path))
            break
if hits:
    print("FAILED: possible secret pattern found:")
    for h in hits:
        print(" -", h)
    sys.exit(2)
print("SUCCESS: no obvious OpenAI key pattern found in source/docs/config examples.")
PY

echo
echo "4) Backend env status"
if [[ -f runpod_env/backend.env ]]; then
  echo "runpod_env/backend.env exists locally. Do not commit real secrets." | tee logs/contractor_evidence/env_status.log
else
  echo "runpod_env/backend.env missing. Copy backend.env.example before live OpenAI/pod test." | tee logs/contractor_evidence/env_status.log
fi

echo
echo "5) Android build command reminder"
echo "This script cannot guarantee Android SDK exists. Contractor must run one of:"
echo "cd android && ./gradlew assembleDebug -PAI_CHAT_BUDDY_BACKEND_BASE_URL=https://YOUR-POD-URL/"
echo "cd android && gradle assembleDebug -PAI_CHAT_BUDDY_BACKEND_BASE_URL=https://YOUR-POD-URL/"

echo
echo "Checklist script complete. Now perform live pod + Android evidence steps in docs/TEST_LAUNCH_RUNBOOK.md."
