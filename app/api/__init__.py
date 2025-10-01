"""
API routes and dependencies with lazy loading
"""

def get_dependencies():
    """Ленивая загрузка зависимостей"""
    from .dependencies import get_db_session, get_read_only_user, get_admin_user
    return {
        "get_db_session": get_db_session,
        "get_read_only_user": get_read_only_user,
        "get_admin_user": get_admin_user
    }

def get_routers():
    """Ленивая загрузка всех роутеров"""
    from .routes import (
        get_auth_router,
        get_products_router,
        get_reviews_router,
        get_cart_router,
        get_admin_router
    )
    return {
        "auth_router": get_auth_router(),
        "products_router": get_products_router(),
        "reviews_router": get_reviews_router(),
        "cart_router": get_cart_router(),
        "admin_router": get_admin_router()
    }

def get_all_routers():
    """Получить список всех роутеров для main.py"""
    from .routes import get_all_routers as get_routers_list
    return get_routers_list()

# Алиасы для удобства
def dependencies():
    return get_dependencies()

def routers():
    return get_routers()

__all__ = [
    "get_dependencies",
    "get_routers",
    "get_all_routers",
    "dependencies",
    "routers"
]