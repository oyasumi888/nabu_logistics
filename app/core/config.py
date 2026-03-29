from pathlib import Path
from urllib.parse import quote_plus

from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict

_PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Application settings loaded from environment variables and optional `.env` file."""

    model_config = SettingsConfigDict(
        env_file=_PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    postgres_host: str = Field(
        default="localhost",
        description="PostgreSQL host (POSTGRES_HOST)",
        validation_alias="POSTGRES_HOST",
    )
    postgres_port: int = Field(
        default=5432,
        description="PostgreSQL port (POSTGRES_PORT)",
        validation_alias="POSTGRES_PORT",
    )
    postgres_user: str = Field(
        default="postgres",
        description="PostgreSQL user (POSTGRES_USER)",
        validation_alias="POSTGRES_USER",
    )
    postgres_password: str = Field(
        description="PostgreSQL password (POSTGRES_PASSWORD)",
        validation_alias="POSTGRES_PASSWORD",
    )
    postgres_db: str = Field(
        default="nabu_logistics",
        description="PostgreSQL database name (POSTGRES_DB)",
        validation_alias="POSTGRES_DB",
    )

    secret_key: str = Field(
        description="Secret key for JWT signing (SECRET_KEY)",
        validation_alias="SECRET_KEY",
    )
    access_token_expire_minutes: int = Field(
        default=30,
        description="JWT access token lifetime in minutes (ACCESS_TOKEN_EXPIRE_MINUTES)",
        validation_alias="ACCESS_TOKEN_EXPIRE_MINUTES",
    )

    @computed_field  # type: ignore[prop-decorator]
    @property
    def DATABASE_URL(self) -> str:
        """PostgreSQL URL for sync drivers (psycopg2), built from POSTGRES_* variables."""
        user = quote_plus(self.postgres_user)
        password = quote_plus(self.postgres_password)
        return (
            f"postgresql://{user}:{password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @computed_field  # type: ignore[prop-decorator]
    @property
    def async_database_url(self) -> str:
        """Async SQLAlchemy / asyncpg URL, built from the same POSTGRES_* variables."""
        user = quote_plus(self.postgres_user)
        password = quote_plus(self.postgres_password)
        return (
            f"postgresql+asyncpg://{user}:{password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


settings = Settings()
