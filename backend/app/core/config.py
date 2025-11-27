"""
Application Configuration Settings
"""
from pydantic_settings import BaseSettings
from typing import Optional, List

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "OceanAI Author Backend"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Database
    DATABASE_URL: str = "sqlite:///./dev.db"
    # For PostgreSQL: "postgresql://user:password@localhost/dbname"
    
    # JWT Authentication
    SECRET_KEY: str = "your-secret-key-change-in-production"  # TODO: Generate secure key in production
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours default
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]  # Frontend origin
    
    # LLM Configuration
    LLM_PROVIDER: str = "mock"  # Options: "mock", "openai", "anthropic", etc.
    LLM_API_KEY: Optional[str] = None
    LLM_MODEL: str = "gpt-4"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

