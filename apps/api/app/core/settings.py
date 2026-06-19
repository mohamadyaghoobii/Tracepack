from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Tracepack"
    app_version: str = "0.2.0"
    cors_origins: str = Field(default="http://localhost:3000")
    ai_provider: str = Field(default="none")

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def ai_enabled(self) -> bool:
        return self.ai_provider.lower() not in {"", "none", "off", "disabled"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
