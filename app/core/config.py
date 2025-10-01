from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Основные настройки
    project_name: str = "Ecommerce API"
    version: str = "1.0.0"
    database_url: str = "sqlite:///./ecommerce.db"
    secret_key: str = "your-secret-key"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Redis настройки (значения по умолчанию для Docker)
    redis_host: str = "redis"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: str = ""

    # Кеширование
    cache_ttl: int = 300  # 5 минут по умолчанию

    class Config:
        env_file = ".env"


settings = Settings()