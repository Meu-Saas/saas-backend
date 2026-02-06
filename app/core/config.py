from pydantic_settings import BaseSettings
from typing import Optional, List
from functools import lru_cache


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "KAM CRM API"
    APP_VERSION: str = "2.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    RESET_TOKEN_EXPIRE_MINUTES: int = 15
    
    # Database
    DATABASE_URL: str = ""
    DATABASE_POOL_MIN_SIZE: int = 2
    DATABASE_POOL_MAX_SIZE: int = 10
    
    # CORS - Environment specific origins (comma-separated list)
    # Include localhost for development and common deployment domains
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173,https://saas-development-guide-kki1omz4.devinapps.com"
    
    # OpenAI
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o-mini"
    WHISPER_MODEL: str = "whisper-1"
    
    # Email (Resend)
    EMAIL_SENDER_ADDRESS: str = ""
    EMAIL_SENDER_KEY: str = ""
    EMAIL_SENDER_NAME: str = "KAM CRM"
    
    # Frontend
    FRONTEND_URL: str = "http://localhost:5173"
    
    # File Upload
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10 MB
    ALLOWED_AUDIO_EXTENSIONS: List[str] = [".mp3", ".wav", ".m4a", ".ogg"]
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    AUTH_RATE_LIMIT_PER_MINUTE: int = 10
    
    # AWS (future)
    AWS_REGION: str = "us-east-1"
    AWS_S3_BUCKET: Optional[str] = None
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Get list of allowed CORS origins, always including required deployment domains."""
        origins = [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]
        # Always include the devinapps.com frontend domains for deployment
        required_origins = [
            "https://saas-development-guide-kki1omz4.devinapps.com",
            "https://project-history-app-a5gvymkw.devinapps.com",
            "https://saas-crm-audit-app-dsyg3dyj.devinapps.com",
            "https://saas-crm-audit-app-7v4k5vf6.devinapps.com",
            "https://session-tracker-app-c2gfwedn.devinapps.com",
            "https://kam-crm-app-olrzb745.devinapps.com",
        ]
        for required in required_origins:
            if required not in origins:
                origins.append(required)
        return origins
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
