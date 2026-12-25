from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from app.core import ensure_dirs, init_db
from app.tools.self_check import run_self_check
if __name__=='__main__':
    ensure_dirs(); init_db(); r=run_self_check('bootstrap')
    print(r.model_dump_json(indent=2))
