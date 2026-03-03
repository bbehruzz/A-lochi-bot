import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()

class Settings(BaseSettings):
    BOT_TOKEN: str
    DB_URL: str = "sqlite+aiosqlite:///./school_journal.db"
    SUPER_ADMIN_ID: int

    class Config:
        env_file = ".env"

settings = Settings()
