"""
Database models for the Ecommerce application with lazy loading
"""

def get_user_model():
    """Ленивая загрузка модели пользователя"""
    from .user import User
    return User

def get_product_models():
    """Ленивая загрузка моделей товаров"""
    from .product import Category, Product, Review
    return {
        "Category": Category,
        "Product": Product,
        "Review": Review
    }

def get_order_models():
    """Ленивая загрузка моделей заказов"""
    from .order import Cart, CartItem, Order, OrderItem
    return {
        "Cart": Cart,
        "CartItem": CartItem,
        "Order": Order,
        "OrderItem": OrderItem
    }

def get_all_models():
    """Ленивая загрузка всех моделей для Alembic"""
    models = {}
    models.update({"User": get_user_model()})
    models.update(get_product_models())
    models.update(get_order_models())
    return models

# Алиасы для удобства
def User():
    return get_user_model()

def Category():
    return get_product_models()["Category"]

def Product():
    return get_product_models()["Product"]

def Review():
    return get_product_models()["Review"]

def Cart():
    return get_order_models()["Cart"]

__all__ = [
    "get_user_model",
    "get_product_models",
    "get_order_models",
    "get_all_models",
    "User",
    "Category",
    "Product",
    "Review",
    "Cart"
]