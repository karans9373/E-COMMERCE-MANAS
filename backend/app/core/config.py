from functools import lru_cache

from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")

    app_name: str = "Aether Library OS"
    environment: str = "development"
    debug: bool = True
    api_v1_prefix: str = "/api/v1"
    secret_key: str = "development-secret-key-change-me"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440
    encryption_key: str = "MDEyMzQ1Njc4OWFiY2RlZjAxMjM0NTY3ODlhYmNkZWY="
    database_url: str = "sqlite:///./library_system.db"
    mysql_url: str = ""
    cors_origins_raw: str = "http://localhost:5173,http://127.0.0.1:5173"
    library_name: str = "Aether Central Library"
    fine_per_day: float = 20.0
    max_books_per_student: int = 3
    reservation_hold_days: int = 2
    smtp_from_email: str = "noreply@aetherlibrary.local"
    openlibrary_cover_base: str = "https://covers.openlibrary.org/b/isbn"

    @computed_field
    @property
    def cors_origins(self) -> list[str]:
        return [item.strip() for item in self.cors_origins_raw.split(",") if item.strip()]

    @computed_field
    @property
    def resolved_database_url(self) -> str:
        return self.mysql_url or self.database_url


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
