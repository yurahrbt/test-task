from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    
    postgres_user: str
    postgres_password: str
    postgres_host: str
    postgres_port: int
    postgres_db: str
    
    @property
    def database_url(self) -> str:
        """Construct async PostgreSQL database URL"""
        return f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
    
    @property
    def database_url_sync(self) -> str:
        """Construct sync PostgreSQL database URL for Alembic"""
        return f"postgresql://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
    
    shipengine_api_key: str
    shipengine_base_url: str
    
    shipengine_max_retries: int = Field(
        default=3,
        description="Maximum number of retry attempts for API requests"
    )
    shipengine_retry_backoff: float = Field(
        default=1.0,
        description="Base delay in seconds for exponential backoff"
    )
    shipengine_retry_max_delay: float = Field(
        default=10.0,
        description="Maximum delay in seconds between retries"
    )
    
    redis_host: str
    redis_port: int
    redis_db: int
    redis_password: str
    
    @property
    def redis_url(self) -> str:
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"
    
    app_name: str
    debug: bool = Field(default=False)
    log_level: str = Field(default="INFO", description="Logging level: DEBUG, INFO, WARNING, ERROR")
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )


settings = Settings()
