from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "production"
    database_url: str = "postgresql+psycopg2://USER:PASSWORD@HOST:5432/DATABASE?sslmode=require"
    admin_api_key: str = "change-me-admin-key-forte"
    cors_origins: str = "*"

    embedding_dim: int = 512
    embedding_model_name: str = "w600k_r50"
    embedding_model_version: str = "buffalo_l"
    default_cosine_threshold: float = 0.40
    match_margin: float = 0.05

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
