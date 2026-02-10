"""
Core Configuration Module
==========================
This module handles all application configuration using Pydantic Settings.
It provides type-safe configuration management with environment variable validation.

Why Pydantic Settings:
- Type validation ensures configuration correctness at startup
- Environment variables are automatically loaded and validated
- Default values prevent missing configuration errors
- IDE autocomplete for configuration access

When to modify:
- Adding new environment variables
- Changing default values
- Adding new configuration sections
"""

from typing import List, Optional
from pydantic import AnyHttpUrl, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    How it works:
    1. Loads .env file automatically if present
    2. Validates all values against type annotations
    3. Provides defaults for optional values
    4. Raises ValidationError if required values missing
    
    Usage:
        from app.core.config import settings
        database_url = settings.DATABASE_URL
    """
    
    # Model configuration - tells Pydantic where to find .env file
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"  # Ignore extra env vars not defined here
    )
    
    # =========================================================================
    # Application Settings
    # =========================================================================
    PROJECT_NAME: str = "Enterprise Task Manager"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = Field(default="development")
    API_V1_PREFIX: str = "/api/v1"
    
    # =========================================================================
    # Server Configuration
    # =========================================================================
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    WORKERS: int = 4
    RELOAD: bool = True
    
    # =========================================================================
    # Database Configuration
    # =========================================================================
    # Why asyncpg: FastAPI is async-first, asyncpg provides async database access
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://taskuser:taskpass@localhost:5432/taskdb",
        description="Async PostgreSQL connection string"
    )
    DATABASE_POOL_SIZE: int = 20  # Connection pool size for optimal performance
    DATABASE_MAX_OVERFLOW: int = 10  # Extra connections when pool is full
    
    # =========================================================================
    # Redis Configuration
    # =========================================================================
    # Why Redis: Fast in-memory caching, session storage, rate limiting
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_PASSWORD: Optional[str] = None
    REDIS_DB: int = 0
    
    # =========================================================================
    # Security & Authentication
    # =========================================================================
    # JWT (JSON Web Token) for stateless authentication
    SECRET_KEY: str = Field(
        default="change-this-to-a-random-secret-key-min-32-characters",
        min_length=32,
        description="Secret key for JWT encoding/decoding"
    )
    ALGORITHM: str = "HS256"  # HMAC with SHA-256
    
    # Token expiration times
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30  # Short-lived access tokens
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7  # Longer-lived refresh tokens
    
    # =========================================================================
    # CORS (Cross-Origin Resource Sharing)
    # =========================================================================
    # Why CORS: Allow frontend (different origin) to access API
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",  # React dev server (Vite default)
        "http://localhost:5173",  # Alternative React dev port
    ]
    CORS_CREDENTIALS: bool = True  # Allow cookies/auth headers
    CORS_METHODS: List[str] = ["*"]  # Allow all HTTP methods
    CORS_HEADERS: List[str] = ["*"]  # Allow all headers
    
    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, value):
        """
        Parse CORS origins from string or list.
        
        Why: Environment variables are strings, but we need a list.
        When: Called automatically during settings initialization.
        """
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",")]
        return value
    
    # =========================================================================
    # Email Configuration
    # =========================================================================
    # For sending notifications, password resets, etc.
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    EMAILS_FROM_EMAIL: str = "noreply@taskmanager.com"
    EMAILS_FROM_NAME: str = "Task Manager"
    
    # =========================================================================
    # Celery Configuration (Background Tasks)
    # =========================================================================
    # Why Celery: Handle long-running tasks (emails, reports) without blocking API
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # =========================================================================
    # Logging Configuration
    # =========================================================================
    LOG_LEVEL: str = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    LOG_FORMAT: str = "json"  # json or text
    
    # =========================================================================
    # File Upload Configuration
    # =========================================================================
    MAX_UPLOAD_SIZE: int = 10485760  # 10MB in bytes
    ALLOWED_EXTENSIONS: List[str] = ["pdf", "doc", "docx", "jpg", "jpeg", "png", "gif"]
    
    # =========================================================================
    # Rate Limiting
    # =========================================================================
    # Why: Prevent abuse and DDoS attacks
    RATE_LIMIT_PER_MINUTE: int = 60
    
    # =========================================================================
    # Feature Flags
    # =========================================================================
    # Why: Enable/disable features without code changes
    ENABLE_REGISTRATION: bool = True
    ENABLE_EMAIL_VERIFICATION: bool = False
    ENABLE_TWO_FACTOR_AUTH: bool = False
    
    # =========================================================================
    # Monitoring & Analytics
    # =========================================================================
    SENTRY_DSN: Optional[str] = None  # Error tracking with Sentry
    ENABLE_METRICS: bool = True  # Prometheus metrics endpoint
    
    # =========================================================================
    # Computed Properties
    # =========================================================================
    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.ENVIRONMENT == "production"
    
    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.ENVIRONMENT == "development"
    
    @property
    def database_url_sync(self) -> str:
        """
        Get synchronous database URL for Alembic migrations.
        
        Why: Alembic doesn't support asyncpg, needs psycopg2
        When: Used only for database migrations
        """
        return self.DATABASE_URL.replace("+asyncpg", "")


# =========================================================================
# Global Settings Instance
# =========================================================================
# Why singleton: Load configuration once, reuse everywhere
# How: Import this instance throughout the application
# When: At application startup, validated immediately
settings = Settings()

# Validate critical settings at import time
if settings.is_production and settings.SECRET_KEY == "change-this-to-a-random-secret-key-min-32-characters":
    raise ValueError(
        "SECRET_KEY must be changed in production! "
        "Generate one with: openssl rand -hex 32"
    )
