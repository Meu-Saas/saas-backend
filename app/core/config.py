from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    RESET_TOKEN_EXPIRE_MINUTES: int = 15
    
    DATABASE_URL: str = ""
    DATABASE_POOL_MIN_SIZE: int = 2
    DATABASE_POOL_MAX_SIZE: int = 5
    
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o-mini"
    WHISPER_MODEL: str = "whisper-1"
    
    EMAIL_SENDER_ADDRESS: str = ""
    EMAIL_SENDER_KEY: str = ""
    EMAIL_SENDER_NAME: str = "KAM CRM"
    
    FRONTEND_URL: str = "https://saas-development-guide-kki1omz4.devinapps.com"
    
    MAX_UPLOAD_SIZE: int = 5 * 1024 * 1024  # 5 MB
    ALLOWED_AUDIO_EXTENSIONS: list = [".mp3", ".wav", ".m4a", ".ogg"]
    
    class Config:
        env_file = ".env"


settings = Settings()
