import os
from pathlib import Path
from typing import Literal

import cloudinary
from pydantic import EmailStr, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[1] / ".env",
        extra="ignore"
    )
    PROJECT_NAME: str
    
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8
    FRONTEND_HOST: str = "http://localhost:5173"
    FASTAPI_ENV: Literal["development"] | None = None

    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str

    DATABASE_URL: str

    SMTP_TLS: bool = True
    SMTP_SSL: bool = False
    SMTP_PORT: int = 587
    SMTP_HOST: str | None = None
    SMTP_USER: str | None = None
    SMTP_PASSWORD: str | None = None
    EMAILS_FROM_EMAIL: EmailStr | None = None
    EMAILS_FROM_NAME: str | None = None

    EMAIL_RESET_TOKEN_EXPIRE_HOURS: int = 48

    @computed_field # type: ignore[prop-decorator]
    @property
    def emails_enabled(self) -> bool:
        return bool(self.SMTP_HOST and self.EMAILS_FROM_EMAIL)

    @property
    def cors_origins(self) -> list[str]:
        configured = [
            host.strip() for host in self.FRONTEND_HOST.split(",") if host.strip()
        ]
        origins: set[str] = set(configured)
        for host in configured:
            if "localhost" in host:
                origins.add(host.replace("localhost", "127.0.0.1"))
            elif "127.0.0.1" in host:
                origins.add(host.replace("127.0.0.1", "localhost"))
        return sorted(origins)

    EMAIL_TEST_USER: EmailStr = "test@example.com"
    FIRST_SUPERUSER: EmailStr
    FIRST_SUPERUSER_PASSWORD: str

    CLOUDINARY_URL: str


settings = Settings() # type: ignore
os.environ["CLOUDINARY_URL"] = settings.CLOUDINARY_URL
cloudinary.config( 
    secure=True
)
