def get_all_routers():
    """Ленивая загрузка всех роутеров"""
    from .routes.products import router as products_router
    from .routes.reviews import router as reviews_router
    from .routes.cart import router as cart_router
    return [products_router, reviews_router, cart_router]

def get_products_router():
    from .routes.products import router
    return router

def get_reviews_router():
    from .routes.reviews import router
    return router

def get_cart_router():
    from .routes.cart import router
    return router

__all__ = [
    "get_all_routers",
    "get_products_router",
    "get_reviews_router",
    "get_cart_router"
]