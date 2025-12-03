"""
설정 관리 모듈

Pydantic Settings를 사용하여 환경 변수 기반 설정을 관리합니다.
"""

from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """애플리케이션 설정"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # ===================
    # Application
    # ===================
    APP_NAME: str = "service-template"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"  # development, staging, production
    DEBUG: bool = False

    # ===================
    # Server
    # ===================
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    GRPC_PORT: int = 50051
    WORKERS: int = 1

    # ===================
    # API
    # ===================
    API_V1_PREFIX: str = "/api/v1"
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:8000"

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]

    # ===================
    # Database
    # ===================
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/service_db"
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10
    DATABASE_ECHO: bool = False

    # ===================
    # Redis
    # ===================
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_MAX_CONNECTIONS: int = 10

    # ===================
    # Kafka
    # ===================
    KAFKA_BOOTSTRAP_SERVERS: str = "localhost:9092"
    KAFKA_CONSUMER_GROUP_ID: str = "service-template-group"

    # ===================
    # gRPC
    # ===================
    GRPC_MAX_WORKERS: int = 10
    GRPC_TIMEOUT: float = 5.0

    # 다른 서비스 gRPC URL
    USER_SERVICE_GRPC_URL: str = "localhost:50052"
    PRODUCT_SERVICE_GRPC_URL: str = "localhost:50053"

    # ===================
    # Logging
    # ===================
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"  # json, console
    LOG_FILE_ENABLED: bool = True
    LOG_FILE_PATH: str = "logs"
    LOG_RETENTION_DAYS: int = 30

    # ===================
    # Security
    # ===================
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ===================
    # External Services
    # ===================
    SENTRY_DSN: Optional[str] = None

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"

    @property
    def is_development(self) -> bool:
        return self.ENVIRONMENT == "development"


@lru_cache()
def get_settings() -> Settings:
    """싱글톤 Settings 인스턴스 반환"""
    return Settings()


settings = get_settings()

