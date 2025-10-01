def get_product_service():
    """Ленивая загрузка сервиса товаров"""
    from .product_service import ProductService
    return ProductService

__all__ = ["get_product_service"]