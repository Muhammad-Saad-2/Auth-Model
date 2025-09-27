"""
Pydantic Settings class for managing environment variables
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database configuration  
    database_url: str = "postgresql://localhost:5432/testdb"
    
    # JWT configuration
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    
    # Redis configuration
    redis_url: str = "redis://127.0.0.1:6379"
    otp_expire_minutes: int = 15
    
    # Email configuration
    mail_username: str = ""
    mail_password: str = ""
    mail_from: str = ""
    mail_port: int = 587
    mail_server: str = ""
    mail_from_name: str = "FastAPI Auth System"
    mail_starttls: bool = True
    mail_ssl_tls: bool = False
    
    # Application configuration
    app_name: str = "FastAPI Authentication System"
    debug: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()