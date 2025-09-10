from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    ENVIRONMENT: str = "dev"
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASS: Optional[str] = None
    FROM_EMAIL: str = "no-reply@example.com"
    CONFIRM_BASE_URL: str = "http://127.0.0.1:8000/api/appointments/{id}/confirm"

    class Config:
        env_file = ".env"

settings = Settings()
