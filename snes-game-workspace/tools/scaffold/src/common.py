from __future__ import annotations
import hashlib, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PC = ROOT / 'project_control'
REPORTS = ROOT / 'generated' / 'reports'
REPORTS.mkdir(parents=True, exist_ok=True)

AUTHORITY_RANK = {
    'current_state': 100,
    'accepted_contract': 90,
    'accepted_design': 80,
    'verified_evidence': 70,
    'local_owner': 60,
    'generated_projection': 20,
    'historical': 10,
}

def load_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))

def write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()

def words(text: str) -> set[str]:
    return {x for x in re.findall(r'[a-z0-9]+', text.casefold()) if len(x) > 2}

def current_pass() -> int:
    p = PC / 'CURRENT_PASS.json'
    if not p.exists():
        return 0
    return int(load_json(p).get('pass', 0))

def managed_paths() -> list[str]:
    cfg = load_json(ROOT / 'russian_doll_config.json')
    return [str(e['path']) for e in cfg.get('managed_folders', [])]
