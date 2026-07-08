"""
Центральный модуль конфигурации IDENTITY AI.
"""
import os
from pathlib import Path
from typing import Optional

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    TELEGRAM_BOT_TOKEN: str
    GEMINI_API_KEY: str
    ENVIRONMENT: str = "production"

    # Persistent storage (Railway Volume → /data)
    DATA_ROOT: str = "data"
    DATABASE_URL: Optional[str] = None
    DATABASE_PATH: str = ""
    MODELS_PATH: str = ""
    TEMP_PATH: str = ""

    FACE_SWAP_MODEL: str = "inswapper_128.onnx"
    INSWAPPER_MODEL_URL: str = (
        "https://github.com/deepinsight/insightface/releases/download/v0.7/inswapper_128.onnx"
    )
    AUTO_DOWNLOAD_MODELS: bool = True

    BOT_MODE: str = "polling"
    WEBHOOK_URL: Optional[str] = None
    WEBHOOK_PATH: str = "/webhook"
    WEBAPP_HOST: str = "0.0.0.0"
    WEBAPP_PORT: int = 8080

    REDIS_URL: Optional[str] = None
    ADMIN_USER_IDS: str = ""

    MAX_CONCURRENT_TASKS: int = 1
    DAILY_GENERATION_LIMIT: int = 30
    IMAGE_SIZE: int = 1024
    JPEG_QUALITY: int = 95
    LOG_LEVEL: str = "INFO"
    MIN_SELFIES: int = 3
    MAX_SELFIES: int = 5
    GENERATION_TIMEOUT: int = 120
    CACHE_TTL_SECONDS: int = 3600
    THROTTLE_RATE_SECONDS: float = 0.5

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("ADMIN_USER_IDS", mode="before")
    @classmethod
    def _strip_admin_ids(cls, v: object) -> str:
        return str(v or "").strip()

    @model_validator(mode="after")
    def _resolve_storage_paths(self) -> "Settings":
        root = Path(self.DATA_ROOT)
        if not self.DATABASE_PATH:
            object.__setattr__(self, "DATABASE_PATH", str(root / "identity.db"))
        if not self.MODELS_PATH:
            object.__setattr__(self, "MODELS_PATH", str(root / "models"))
        if not self.TEMP_PATH:
            object.__setattr__(self, "TEMP_PATH", str(root / "temp"))
        return self

    @property
    def effective_webapp_port(self) -> int:
        return int(os.getenv("PORT", self.WEBAPP_PORT))

    @property
    def full_webhook_url(self) -> str:
        if not self.WEBHOOK_URL:
            raise ValueError("WEBHOOK_URL обязателен для режима webhook")
        return f"{self.WEBHOOK_URL.rstrip('/')}{self.WEBHOOK_PATH}"

    @property
    def is_webhook_mode(self) -> bool:
        return self.BOT_MODE.lower() == "webhook"

    @property
    def admin_ids(self) -> set[int]:
        if not self.ADMIN_USER_IDS:
            return set()
        return {int(x.strip()) for x in self.ADMIN_USER_IDS.split(",") if x.strip().isdigit()}

    def is_admin(self, user_id: int) -> bool:
        return user_id in self.admin_ids


settings = Settings()

Path(settings.MODELS_PATH).mkdir(parents=True, exist_ok=True)
Path(settings.TEMP_PATH).mkdir(parents=True, exist_ok=True)
if not settings.DATABASE_URL:
    Path(settings.DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)
