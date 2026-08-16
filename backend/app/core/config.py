import os
from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings and environment configurations."""

    PROJECT_NAME: str = "CarbonPositive AI"
    PROJECT_DESCRIPTION: str = "India-scale intelligent geo-spatial decision support platform for afforestation"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"

    # CORS Settings
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "https://*.onrender.com",
    ]

    # Database configuration (PostgreSQL 15+ + PostGIS 3.x)
    POSTGRES_SERVER: str = os.getenv("POSTGRES_SERVER", "localhost")
    POSTGRES_PORT: str = os.getenv("POSTGRES_PORT", "5432")
    POSTGRES_USER: str = os.getenv("POSTGRES_USER", "postgres")
    POSTGRES_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "postgres")
    POSTGRES_DB: str = os.getenv("POSTGRES_DB", "carbonpositive")
    DATABASE_URL: str | None = os.getenv("DATABASE_URL", None)

    @property
    def cors_origins(self) -> List[str]:
        """Parse ALLOWED_ORIGINS from environment or defaults."""
        raw = os.getenv("ALLOWED_ORIGINS", "")
        if raw:
            if raw.strip() == "*":
                return ["*"]
            return [origin.strip() for origin in raw.split(",") if origin.strip()]
        return self.ALLOWED_ORIGINS

    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        """Returns the PostgreSQL connection URI with psycopg driver."""
        if self.DATABASE_URL:
            url = self.DATABASE_URL
            # Handle Render/Heroku postgres:// schema prefix
            if url.startswith("postgres://"):
                url = url.replace("postgres://", "postgresql+psycopg://", 1)
            elif url.startswith("postgresql://") and not url.startswith("postgresql+psycopg://"):
                url = url.replace("postgresql://", "postgresql+psycopg://", 1)
            return url
        return (
            f"postgresql+psycopg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    class Config:
        case_sensitive = True
        env_file = (".env", "../.env")
        extra = "ignore"


settings = Settings()
