from pathlib import Path
def load_registry():
    p=Path(__file__).resolve().parents[2]/"ops_state/CAPABILITY_REGISTRY.md"
    return {"markdown": p.read_text(encoding="utf-8") if p.exists() else "", "path": str(p)}
