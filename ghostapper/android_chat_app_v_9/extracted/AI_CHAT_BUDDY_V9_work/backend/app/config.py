from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND_DIR.parent

class Settings(BaseSettings):
    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"
    jwt_secret: str = "change-me-in-runpod"
    database_url: str = "sqlite:///./ai_chat_buddy.db"
    cors_origins: str = "*"
    log_raw_chat: bool = False
    allow_server_chat_storage: bool = False
    personal_ad_config_path: str = "../config/ad_config.json"
    billing_products_config_path: str = "../config/billing_products.json"
    ops_state_dir: str = "../ops_state"
    logs_dir: str = "../logs"
    runpod_public_url: str = ""
    google_play_package_name: str = "com.aichatbuddy.app"
    google_play_service_account_json: str = ""
    admob_app_id: str = ""
    admob_banner_ad_unit_id: str = ""

    model_config = SettingsConfigDict(
        env_file=[
            str(REPO_ROOT / "runpod_env" / ".env"),
            str(REPO_ROOT / "runpod_env" / "backend.env"),
            str(BACKEND_DIR / ".env"),
            str(REPO_ROOT / ".env"),
        ],
        extra="ignore",
    )

settings = Settings()

def path_from_backend(p: str) -> Path:
    candidate = Path(p)
    if candidate.is_absolute():
        return candidate
    return (BACKEND_DIR / p).resolve()
