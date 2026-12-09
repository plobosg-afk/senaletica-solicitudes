"""Configuración leída desde variables de entorno o backend/.env (nunca se versiona)."""
from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env", env_file_encoding="utf-8", extra="ignore"
    )

    db_host: str = "127.0.0.1"
    db_port: int = 3306
    db_name: str = "senaletica_solicitudes"
    db_user: str = "senaletica_app"
    db_password: str  # obligatorio: sin valor por defecto

    secret_key: str = Field(min_length=32)  # obligatorio, mínimo 32 caracteres
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 60

    upload_dir: Path = BASE_DIR / "uploads"  # "uploads/" está en .gitignore
    max_upload_mb: int = 5
    max_adjuntos_por_solicitud: int = 5

    login_max_intentos: int = 5
    login_bloqueo_minutos: int = 15

    cors_origins: str = "http://localhost:5173"

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip() and o.strip() != "*"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
