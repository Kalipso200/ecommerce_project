from fastapi import FastAPI
import time
import logging

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """Фабрика приложения с ленивой загрузкой"""

    # Ленивая загрузка настроек
    from app.core import get_settings
    settings = get_settings()

    app = FastAPI(
        title=settings.project_name,
        version=settings.version,
        docs_url="/docs"
    )

    def init_database():
        """Инициализация базы данных из CSV файла"""
        # Ленивая загрузка компонентов БД
        from app.core import get_database
        from app.utils import initialize_database_from_csv

        db_components = get_database()
        Base = db_components["Base"]
        engine = db_components["engine"]
        get_db = db_components["get_db"]

        # Создаем таблицы
        Base.metadata.create_all(bind=engine)

        # Инициализируем данные из CSV
        db = next(get_db())
        try:
            initialize_database_from_csv(db, "sample_products.csv")
            print("✅ База данных инициализирована из CSV файла")
        except Exception as e:
            print(f"⚠️ Ошибка инициализации БД из CSV: {e}")
            print("🔄 Продолжаем работу с пустой БД...")
        finally:
            db.close()

    def wait_for_redis(max_retries: int = 5, delay: int = 5):
        """Ожидание подключения к Redis"""
        from app.core import get_redis
        redis_components = get_redis()
        redis_client = redis_components["redis_client"]

        for i in range(max_retries):
            try:
                redis_client.ping()
                print("✅ Redis подключен успешно")
                return True
            except Exception as e:
                if i < max_retries - 1:
                    print(f"⏳ Ожидание Redis... попытка {i + 1}/{max_retries}")
                    time.sleep(delay)
                else:
                    print(f"❌ Не удалось подключиться к Redis после {max_retries} попыток: {e}")
                    return False

    @app.on_event("startup")
    async def startup_event():
        # Ожидаем подключения к Redis
        wait_for_redis()

        # Инициализация БД
        init_database()

    # Ленивая загрузка роутеров
    from app.api import get_all_routers
    routers = get_all_routers()

    # Подключаем роутеры
    app.include_router(routers[0], prefix="/api/auth", tags=["auth"])
    app.include_router(routers[1], prefix="/api/products", tags=["products"])
    app.include_router(routers[2], prefix="/api/reviews", tags=["reviews"])
    app.include_router(routers[3], prefix="/api/cart", tags=["cart"])
    app.include_router(routers[4], prefix="/api/admin", tags=["admin"])

    @app.get("/")
    async def root():
        return {"message": "Ecommerce API with Lazy Loading & Docker"}

    @app.get("/health")
    async def health_check():
        # Ленивая загрузка компонентов для health check
        from app.core import get_database, get_redis

        db_components = get_database()
        redis_components = get_redis()

        db_status = "healthy"
        redis_status = "healthy"

        try:
            db = next(db_components["get_db"]())
            db.execute("SELECT 1")
        except Exception:
            db_status = "unhealthy"

        try:
            redis_components["redis_client"].ping()
        except Exception:
            redis_status = "unhealthy"

        return {
            "status": "healthy" if db_status == "healthy" and redis_status == "healthy" else "degraded",
            "database": db_status,
            "redis": redis_status
        }

    @app.get("/cache/clear")
    async def clear_cache(pattern: str = "cache:*"):
        """Очистка кеша (для админов)"""
        from app.core import get_redis
        redis_components = get_redis()

        try:
            redis_components["invalidate_cache"](pattern)
            return {"message": f"Cache cleared for pattern: {pattern}"}
        except Exception as e:
            return {"error": f"Failed to clear cache: {str(e)}"}

    @app.get("/cache/info")
    async def cache_info():
        """Информация о кеше"""
        from app.core import get_redis
        redis_components = get_redis()

        try:
            info = redis_components["redis_client"].info()
            keys_count = len(redis_components["redis_client"].keys("cache:*"))
            return {
                "redis_version": info.get("redis_version"),
                "used_memory": info.get("used_memory_human"),
                "connected_clients": info.get("connected_clients"),
                "cached_keys": keys_count
            }
        except Exception as e:
            return {"error": f"Failed to get cache info: {str(e)}"}

    return app


# Создаем экземпляр приложения
app = create_app()

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)