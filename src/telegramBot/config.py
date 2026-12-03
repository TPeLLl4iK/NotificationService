from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DB_HOST: str 
    DB_PORT: int
    DB_NAME: str
    DB_USER: str
    DB_PASS: str

    @property
    def DB_URL(self):
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    BOT_TOKEN: str
    BASE_SITE: str
    ADMIN_ID: int
    
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / '.env.tgBot',
    )

    @property
    def get_webhook_url(self):
        return f"{self.BASE_SITE}/webhook"

settings = Settings()

