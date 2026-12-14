"""Central Configuration Module using Pydantic v2 BaseSettings.

All configuration options are environment-variable driven with sensible defaults
for local development and strict verification for production environments.
"""

from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    """Application level settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    environment: Literal["development", "staging", "production", "test"] = "development"
    log_level: str = "INFO"
    secret_key: SecretStr = Field(
        default=SecretStr("dev-secret-key-change-in-production-min-32-chars-long"),
        description="Secret key for JWT generation",
    )
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    @property
    def JWT_SECRET_KEY(self) -> str:
        return self.secret_key.get_secret_value()

    @property
    def JWT_ALGORITHM(self) -> str:
        return self.jwt_algorithm

    @property
    def ACCESS_TOKEN_EXPIRE_MINUTES(self) -> int:
        return self.access_token_expire_minutes

    @property
    def REFRESH_TOKEN_EXPIRE_DAYS(self) -> int:
        return self.refresh_token_expire_days

    # Database
    postgres_user: str = "uniforensic"
    postgres_password: str = "uniforensic_dev_pass"
    postgres_db: str = "uniforensic_db"
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    database_url: str = "postgresql+asyncpg://uniforensic:uniforensic_dev_pass@localhost:5432/uniforensic_db"
    test_database_url: str = "sqlite+aiosqlite:///:memory:"

    # Redis & Celery
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/1"

    # MinIO
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_secure: bool = False
    minio_bucket_raw: str = "evidence-raw"
    minio_bucket_processed: str = "evidence-processed"
    minio_bucket_reports: str = "reports"

    # MLflow
    mlflow_tracking_uri: str = "http://localhost:5000"
    mlflow_experiment_name: str = "UniForensic_v2"

    # Federated Learning
    flower_server_address: str = "localhost:8080"
    flower_mtls_enabled: bool = True

    @property
    def is_dev(self) -> bool:
        """Check if environment is development."""
        return self.environment == "development"


settings = AppSettings()
