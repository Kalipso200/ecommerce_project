"""
Pydantic schemas for request/response validation with lazy loading
"""

def get_user_schemas():
    """Ленивая загрузка схем пользователей"""
    from .user import UserBase, UserCreate, UserUpdate, UserResponse
    return {
        "UserBase": UserBase,
        "UserCreate": UserCreate,
        "UserUpdate": UserUpdate,
        "UserResponse": UserResponse
    }

def get_auth_schemas():
    """Ленивая загрузка схем аутентификации"""
    from .auth import UserLogin, UserRegister, Token, TokenData
    return {
        "UserLogin": UserLogin,
        "UserRegister": UserRegister,
        "Token": Token,
        "TokenData": TokenData
    }

def get_product_schemas():
    """Ленивая загрузка схем товаров"""
    from .product import (
        CategoryBase, CategoryCreate, CategoryUpdate, CategoryResponse,
        ProductBase, ProductCreate, ProductUpdate, ProductResponse, ProductListResponse
    )
    return {
        "CategoryBase": CategoryBase,
        "CategoryCreate": CategoryCreate,
        "CategoryUpdate": CategoryUpdate,
        "CategoryResponse": CategoryResponse,
        "ProductBase": ProductBase,
        "ProductCreate": ProductCreate,
        "ProductUpdate": ProductUpdate,
        "ProductResponse": ProductResponse,
        "ProductListResponse": ProductListResponse
    }

def get_review_schemas():
    """Ленивая загрузка схем отзывов"""
    from .review import (
        ReviewBase, ReviewCreate, ReviewUpdate, ReviewResponse, ReviewListResponse
    )
    return {
        "ReviewBase": ReviewBase,
        "ReviewCreate": ReviewCreate,
        "ReviewUpdate": ReviewUpdate,
        "ReviewResponse": ReviewResponse,
        "ReviewListResponse": ReviewListResponse
    }

def get_cart_schemas():
    """Ленивая загрузка схем корзины"""
    from .cart import (
        CartItemBase, CartItemCreate, CartItemUpdate, CartItemResponse,
        CartResponse
    )
    return {
        "CartItemBase": CartItemBase,
        "CartItemCreate": CartItemCreate,
        "CartItemUpdate": CartItemUpdate,
        "CartItemResponse": CartItemResponse,
        "CartResponse": CartResponse
    }

# Алиасы для часто используемых схем
def UserResponse():
    return get_user_schemas()["UserResponse"]

def ProductResponse():
    return get_product_schemas()["ProductResponse"]

def Token():
    return get_auth_schemas()["Token"]

__all__ = [
    "get_user_schemas",
    "get_auth_schemas",
    "get_product_schemas",
    "get_review_schemas",
    "get_cart_schemas",
    "UserResponse",
    "ProductResponse",
    "Token"
]