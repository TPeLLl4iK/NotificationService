from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DB_HOST: str 
    DB_PORT: int
    DB_NAME: str
    DB_USER: str
    DB_PASS: str

    EMAIL_SMTP_HOST: str
    EMAIL_SMTP_PORT: int
    EMAIL_SMTP_USER: str
    EMAIL_SMTP_PASSWORD: str
    EMAIL_FROM: str

    SMSAERO_EMAIL: str
    SMSAERO_API_KEY: str
    SMSAERO_SIGN: str

    REDIS_URL: str
    CELERY_BROKER_URL: str | None = None

    @property
    def DB_URL(self):
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    model_config = SettingsConfigDict(
        env_file=(
            Path(__file__).resolve().parents[2] / '.env',
            Path(__file__).resolve().parents[2] / '.env.email',
            Path(__file__).resolve().parents[2] / '.env.sms',
        )
    )


settings = Settings()
