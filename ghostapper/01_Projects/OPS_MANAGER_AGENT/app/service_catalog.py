from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

from app.core import ROOT

DEFAULT_SERVICES: list[dict[str, Any]] = [
    {"key": "runpod", "label": "RunPod", "state_reader_tool": "runpod_state_reader", "state_file": "RUNPOD_STATE.md", "dropbox_file": "runpod.txt"},
    {"key": "porkbun", "label": "Porkbun DNS", "state_reader_tool": "porkbun_dns_reader", "state_file": "PORKBUN_DNS_STATE.md", "dropbox_file": "porkbun.txt"},
    {"key": "google_workspace", "label": "Google Workspace", "state_reader_tool": "google_workspace_state_reader", "state_file": "GOOGLE_WORKSPACE_EMAIL_STATE.md", "dropbox_file": "google_workspace.txt"},
    {"key": "google_play", "label": "Google Play", "state_reader_tool": "google_play_state_reader", "state_file": "GOOGLE_PLAY_STATE.md"},
    {"key": "billing", "label": "Billing", "state_reader_tool": "billing_asset_reader", "state_file": "BILLING_STATE.md"},
    {"key": "huggingface", "label": "Hugging Face", "state_reader_tool": "huggingface_model_reader", "state_file": "HUGGINGFACE_STATE.md", "dropbox_file": "huggingface.txt"},
    {"key": "icedrive", "label": "IceDrive", "state_reader_tool": "icedrive_backup_reader", "state_file": "ICEDRIVE_BACKUP_STATE.md", "dropbox_file": "icedrive.txt"},
    {"key": "openai", "label": "OpenAI", "state_reader_tool": "openai_sdk_state_reader", "state_file": "OPENAI_SDK_STATE.md", "dropbox_file": "openai.txt"},
    {"key": "github", "label": "GitHub", "state_reader_tool": "github_repo_state_reader", "state_file": "GIT_REALITY_MAP.md", "dropbox_file": "github.txt"},
    {"key": "lemon_squeezy", "label": "Lemon Squeezy", "dropbox_file": "lemon_squeezy.txt", "state_file": "BILLING_STATE.md"},
    {"key": "paypal", "label": "PayPal", "dropbox_file": "paypal.txt", "state_file": "BILLING_STATE.md"},
]


def _catalog_path() -> Path:
    return ROOT / "config" / "service_catalog.yaml"


def normalize_service_key(text: str) -> str:
    raw = re.sub(r"[^a-z0-9]+", "_", (text or "").strip().lower())
    return raw.strip("_")


def _title_from_key(key: str) -> str:
    return key.replace("_", " ").title()


def _clean_service(row: dict[str, Any]) -> dict[str, str]:
    cleaned: dict[str, str] = {}
    for key in ("key", "label", "state_reader_tool", "state_file", "dropbox_file"):
        val = row.get(key)
        if val is None:
            continue
        text = str(val).strip()
        if text:
            cleaned[key] = text
    key = normalize_service_key(cleaned.get("key", "") or cleaned.get("label", ""))
    if key:
        cleaned["key"] = key
    if "label" not in cleaned and key:
        cleaned["label"] = _title_from_key(key)
    return cleaned


def _merge_rows(rows: list[dict[str, Any]]) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    index_by_key: dict[str, int] = {}
    for row in rows:
        if not isinstance(row, dict):
            continue
        cleaned = _clean_service(row)
        key = cleaned.get("key", "")
        if not key:
            continue
        idx = index_by_key.get(key)
        if idx is None:
            index_by_key[key] = len(out)
            out.append(cleaned)
            continue
        for field, value in cleaned.items():
            if value:
                out[idx][field] = value
    return out


def service_catalog() -> list[dict[str, str]]:
    path = _catalog_path()
    defaults = _merge_rows(DEFAULT_SERVICES)
    if not path.exists():
        return defaults
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        rows = data.get("services")
        if not isinstance(rows, list):
            return defaults
        merged = _merge_rows(rows)
        return merged or defaults
    except Exception:
        return defaults


def save_service_catalog(rows: list[dict[str, Any]]) -> Path:
    path = _catalog_path()
    merged = _merge_rows(rows)
    payload = {"services": merged}
    text = "# Service catalog for UI selections and non-hardcoded routing.\n" + yaml.safe_dump(payload, sort_keys=False, allow_unicode=False)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def ensure_service_catalog_file() -> Path:
    path = _catalog_path()
    if path.exists():
        return path
    return save_service_catalog(DEFAULT_SERVICES)


def upsert_service(
    label: str,
    key: str = "",
    state_file: str = "",
    state_reader_tool: str = "",
    dropbox_file: str = "",
) -> tuple[dict[str, str], Path]:
    catalog = service_catalog()
    service_key = normalize_service_key(key or label)
    if not service_key:
        raise ValueError("Service key could not be derived.")
    candidate = {
        "key": service_key,
        "label": label.strip() or _title_from_key(service_key),
        "state_file": state_file.strip(),
        "state_reader_tool": state_reader_tool.strip(),
        "dropbox_file": dropbox_file.strip(),
    }
    candidate = _clean_service(candidate)
    if not candidate.get("state_reader_tool") and candidate.get("state_file"):
        candidate["state_reader_tool"] = f"{service_key}_state_reader"
    found = False
    for i, row in enumerate(catalog):
        if row.get("key") == service_key:
            found = True
            merged = dict(row)
            for field, value in candidate.items():
                if value:
                    merged[field] = value
            catalog[i] = merged
            candidate = merged
            break
    if not found:
        catalog.append(candidate)
    path = save_service_catalog(catalog)
    return candidate, path


def catalog_options() -> list[dict[str, str]]:
    rows = []
    for row in service_catalog():
        key = row.get("key", "")
        if not key:
            continue
        label = row.get("label", _title_from_key(key))
        rows.append({"key": key, "label": label})
    rows.sort(key=lambda x: x["label"].lower())
    return rows


def external_state_map() -> dict[str, str]:
    out: dict[str, str] = {}
    for row in service_catalog():
        tool = row.get("state_reader_tool", "")
        state_file = row.get("state_file", "")
        if tool and state_file:
            out[tool] = state_file
    return out


def external_state_reader_tools() -> list[str]:
    return sorted(external_state_map().keys())


def dropbox_service_files() -> list[str]:
    files = []
    seen = set()
    for row in service_catalog():
        fname = row.get("dropbox_file", "")
        if fname and fname not in seen:
            seen.add(fname)
            files.append(fname)
    return sorted(files)
