from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

router = APIRouter()


class CartItemBase(BaseModel):
    product_id: int
    quantity: int = Field(1, ge=1)


class CartItemCreate(CartItemBase):
    pass


class CartItemUpdate(BaseModel):
    quantity: int = Field(..., ge=1)


class CartItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    product_name: str
    product_price: float
    product_image: Optional[str]
    total_price: float

    class Config:
        from_attributes = True


class CartResponse(BaseModel):
    id: int
    user_id: int
    items: List[CartItemResponse]
    total_items: int
    total_price: float
    created_at: datetime

    class Config:
        from_attributes = True


def get_db():
    """Ленивая загрузка зависимости БД"""
    from app.core import get_database
    db_components = get_database()
    return db_components["get_db"]


def get_security():
    """Ленивая загрузка security зависимостей"""
    from app.core import get_security
    return get_security()


def get_models():
    """Ленивая загрузка моделей"""
    from app.models import get_order_models, get_product_models, get_user_model
    return {
        "Cart": get_order_models()["Cart"],
        "CartItem": get_order_models()["CartItem"],
        "Product": get_product_models()["Product"],
        "User": get_user_model()
    }


def get_current_user_dependency():
    """Ленивая загрузка зависимости текущего пользователя"""
    security_components = get_security()
    return security_components["get_current_active_user"]


def get_or_create_cart(db: Session, user_id: int):
    """Получить или создать корзину"""
    models = get_models()
    Cart = models["Cart"]

    cart = db.query(Cart).filter(Cart.user_id == user_id).first()
    if not cart:
        cart = Cart(user_id=user_id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    return cart


@router.get("/", response_model=CartResponse)
async def get_cart(
        db: Session = Depends(get_db()),
        current_user=Depends(get_current_user_dependency)
):
    """Получить корзину пользователя"""
    models = get_models()

    Cart = models["Cart"]
    CartItem = models["CartItem"]
    Product = models["Product"]

    cart = get_or_create_cart(db, current_user.id)

    # Формируем ответ с деталями
    items_with_details = []
    total_price = 0.0
    total_items = 0

    for item in cart.items:
        product = item.product
        item_total = product.price * item.quantity

        items_with_details.append(CartItemResponse(
            id=item.id,
            product_id=item.product_id,
            quantity=item.quantity,
            product_name=product.name,
            product_price=product.price,
            product_image=product.image_url,
            total_price=item_total
        ))

        total_price += item_total
        total_items += item.quantity

    return CartResponse(
        id=cart.id,
        user_id=cart.user_id,
        items=items_with_details,
        total_items=total_items,
        total_price=round(total_price, 2),
        created_at=cart.created_at
    )


@router.post("/items")
async def add_to_cart(
        item_data: CartItemCreate,
        db: Session = Depends(get_db()),
        current_user=Depends(get_current_user_dependency)
):
    """Добавить товар в корзину"""
    models = get_models()

    Cart = models["Cart"]
    CartItem = models["CartItem"]
    Product = models["Product"]

    cart = get_or_create_cart(db, current_user.id)

    # Проверяем товар
    product = db.query(Product).filter(Product.id == item_data.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Проверяем доступность
    if product.stock_quantity < item_data.quantity:
        raise HTTPException(
            status_code=400,
            detail=f"Not enough stock. Available: {product.stock_quantity}"
        )

    # Ищем существующий товар
    existing_item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.product_id == item_data.product_id
    ).first()

    if existing_item:
        existing_item.quantity += item_data.quantity
    else:
        cart_item = CartItem(
            cart_id=cart.id,
            product_id=item_data.product_id,
            quantity=item_data.quantity
        )
        db.add(cart_item)

    db.commit()
    return {"message": "Item added to cart"}


@router.delete("/items/{item_id}")
async def remove_from_cart(
        item_id: int,
        db: Session = Depends(get_db()),
        current_user=Depends(get_current_user_dependency)
):
    """Удалить товар из корзины"""
    models = get_models()

    CartItem = models["CartItem"]
    Cart = models["Cart"]

    # Находим товар в корзине пользователя
    cart_item = db.query(CartItem).join(CartItem.cart).filter(
        CartItem.id == item_id,
        CartItem.cart.has(user_id=current_user.id)
    ).first()

    if not cart_item:
        raise HTTPException(status_code=404, detail="Cart item not found")

    db.delete(cart_item)
    db.commit()

    return {"message": "Item removed from cart"}