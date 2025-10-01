"""
API route modules with lazy loading
"""

def get_auth_router():
    """Ленивая загрузка роутера аутентификации"""
    from .auth import router as auth_router
    return auth_router

def get_products_router():
    """Ленивая загрузка роутера товаров"""
    from .products import router as products_router
    return products_router

def get_reviews_router():
    """Ленивая загрузка роутера отзывов"""
    from .reviews import router as reviews_router
    return reviews_router

def get_cart_router():
    """Ленивая загрузка роутера корзины"""
    from .cart import router as cart_router
    return cart_router

def get_admin_router():
    """Ленивая загрузка роутера администрирования"""
    from .admin import router as admin_router
    return admin_router

def get_all_routers():
    """Получить все роутеры"""
    return [
        get_auth_router(),
        get_products_router(),
        get_reviews_router(),
        get_cart_router(),
        get_admin_router()
    ]

# Алиасы для обратной совместимости
def auth_router():
    return get_auth_router()

def products_router():
    return get_products_router()

def reviews_router():
    return get_reviews_router()

def cart_router():
    return get_cart_router()

def admin_router():
    return get_admin_router()

__all__ = [
    "get_auth_router",
    "get_products_router",
    "get_reviews_router",
    "get_cart_router",
    "get_admin_router",
    "get_all_routers",
    "auth_router",
    "products_router",
    "reviews_router",
    "cart_router",
    "admin_router"
]