import json
from pathlib import Path
from .schemas import AdBanner
def personal_banner():
    p=Path(__file__).resolve().parents[2]/"config/ad_config.json"
    if not p.exists(): return AdBanner(active=False, status="NOT_CONFIGURED")
    try:
        data=json.loads(p.read_text())
        return AdBanner(active=bool(data.get("active")), status="ACTIVE" if data.get("active") else "DISABLED_FOR_SAFETY", title=data.get("title"), image_url=data.get("image_url"), click_url=data.get("click_url"))
    except Exception:
        return AdBanner(active=False, status="FAILED_SELF_TEST")
