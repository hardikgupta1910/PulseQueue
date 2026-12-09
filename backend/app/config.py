from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config=SettingsConfigDict(env_file=".env", extra="ignore")

    DATABSE_URL:str

    REDIS_URL:str

    JWT_SECRET:str
    JWT_ALGORITHM:str="HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES:int=60

    MAX_UPLOAD_SIZE_MB:int=5

    UPLOAD_DIR: Path = Path(__file__).resolve().parent.parent / "uploads"
settings=Settings()
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
