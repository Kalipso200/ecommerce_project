"""
Core components for the Ecommerce application with lazy loading
"""

def get_settings():
    """Ленивая загрузка настроек"""
    from .config import settings
    return settings

def get_database():
    """Ленивая загрузка компонентов БД"""
    from .database import Base, engine, get_db
    return {
        "Base": Base,
        "engine": engine,
        "get_db": get_db
    }

def get_security():
    """Ленивая загрузка компонентов безопасности"""
    from .security import (
        get_password_hash,
        verify_password,
        create_access_token,
        create_refresh_token,
        verify_token,
        get_current_user,
        get_current_active_user,
        get_current_admin_user
    )
    return {
        "get_password_hash": get_password_hash,
        "verify_password": verify_password,
        "create_access_token": create_access_token,
        "create_refresh_token": create_refresh_token,
        "verify_token": verify_token,
        "get_current_user": get_current_user,
        "get_current_active_user": get_current_active_user,
        "get_current_admin_user": get_current_admin_user
    }

def get_redis():
    """Ленивая загрузка Redis компонентов"""
    from .redis import redis_client, get_redis, cache, invalidate_cache
    return {
        "redis_client": redis_client,
        "get_redis": get_redis,
        "cache": cache,
        "invalidate_cache": invalidate_cache
    }

# Алиасы для обратной совместимости
def settings():
    return get_settings()

def database_components():
    return get_database()

def security_components():
    return get_security()

def redis_components():
    return get_redis()

__all__ = [
    "get_settings",
    "get_database",
    "get_security",
    "get_redis",
    "settings",
    "database_components",
    "security_components",
    "redis_components"
]