from __future__ import annotations
from pathlib import Path
import os, yaml
from app.core import ROOT

def load_allowed_paths() -> list[Path]:
    """Load allowed project roots from config/allowed_paths.yaml.

    Defaults to OPS_MANAGER_ROOT only. This prevents import scans and terminal
    work from wandering into arbitrary filesystem locations unless the owner
    explicitly allows that path.
    """
    paths: list[Path] = [ROOT]
    cfg = ROOT / "config" / "allowed_paths.yaml"
    if cfg.exists():
        try:
            data = yaml.safe_load(cfg.read_text(encoding="utf-8")) or {}
            raw = data.get("allowed_paths") or data.get("paths") or []
            for item in raw:
                if not item:
                    continue
                expanded = Path(os.path.expandvars(str(item))).expanduser().resolve()
                paths.append(expanded)
        except Exception:
            # Do not silently fail in callers; they will surface NOT_CONFIGURED if needed.
            pass
    # de-dupe preserving order
    seen = set()
    out = []
    for p in paths:
        s = str(p)
        if s not in seen:
            seen.add(s); out.append(p)
    return out

def is_path_allowed(path: Path) -> bool:
    resolved = path.expanduser().resolve()
    for root in load_allowed_paths():
        try:
            if resolved == root or resolved.is_relative_to(root):
                return True
        except AttributeError:
            if str(resolved).startswith(str(root)):
                return True
    return False

def allowed_paths_text() -> str:
    return "\n".join(f"- {p}" for p in load_allowed_paths())
