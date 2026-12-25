from datetime import datetime, timedelta, timezone

def utc_now() -> datetime:
    return datetime.now(timezone.utc)

def utc_iso() -> str:
    return utc_now().isoformat().replace("+00:00", "Z")

def utc_plus_days(days: int) -> datetime:
    return utc_now() + timedelta(days=days)
