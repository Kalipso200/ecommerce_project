import redis
import json
import pickle
from functools import wraps
from fastapi import Request, Response
from app.core.config import settings

# Подключение к Redis
redis_client = redis.Redis(
    host=settings.redis_host,
    port=settings.redis_port,
    db=settings.redis_db,
    password=settings.redis_password,
    decode_responses=True
)


def get_redis():
    return redis_client


def cache_key_builder(request: Request) -> str:
    """Генерация ключа кеша на основе запроса"""
    path = request.url.path
    query_params = str(sorted(request.query_params.items()))
    return f"cache:{path}:{hash(query_params)}"


async def get_cached_response(key: str) -> Response | None:
    """Получение закешированного ответа"""
    cached = redis_client.get(key)
    if cached:
        return pickle.loads(cached)
    return None


async def set_cached_response(key: str, response: Response, expire: int = 300):
    """Сохранение ответа в кеш"""
    redis_client.setex(key, expire, pickle.dumps(response))


def cache(expire: int = 300):
    """Декоратор для кеширования эндпоинтов"""

    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Ищем request в аргументах
            request = None
            for arg in args:
                if isinstance(arg, Request):
                    request = arg
                    break

            if not request:
                for value in kwargs.values():
                    if isinstance(value, Request):
                        request = value
                        break

            if request:
                cache_key = cache_key_builder(request)
                cached_response = await get_cached_response(cache_key)

                if cached_response:
                    return cached_response

            # Выполняем оригинальную функцию
            response = await func(*args, **kwargs)

            # Кешируем ответ
            if request and response:
                await set_cached_response(cache_key, response, expire)

            return response

        return wrapper

    return decorator


def invalidate_cache(pattern: str = None):
    """Инвалидация кеша по паттерну"""
    if pattern:
        keys = redis_client.keys(pattern)
        if keys:
            redis_client.delete(*keys)