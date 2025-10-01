from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models.order import Cart, CartItem
from app.schemas.cart import CartItemCreate, CartItemUpdate


class CartRepository:
    """Репозиторий для работы с корзиной"""

    def __init__(self):
        self.cart_model = Cart
        self.cart_item_model = CartItem

    def get_user_cart(self, db: Session, user_id: int) -> Optional[Cart]:
        return db.query(self.cart_model).filter(
            self.cart_model.user_id == user_id
        ).first()

    def create_user_cart(self, db: Session, user_id: int) -> Cart:
        cart = self.cart_model(user_id=user_id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
        return cart

    def get_or_create_cart(self, db: Session, user_id: int) -> Cart:
        cart = self.get_user_cart(db, user_id)
        if not cart:
            cart = self.create_user_cart(db, user_id)
        return cart

    def add_item_to_cart(self, db: Session, user_id: int, item_in: CartItemCreate) -> CartItem:
        cart = self.get_or_create_cart(db, user_id)

        # Проверяем, есть ли уже такой товар в корзине
        existing_item = db.query(self.cart_item_model).filter(
            and_(
                self.cart_item_model.cart_id == cart.id,
                self.cart_item_model.product_id == item_in.product_id
            )
        ).first()

        if existing_item:
            # Обновляем количество
            existing_item.quantity += item_in.quantity
            db.commit()
            db.refresh(existing_item)
            return existing_item
        else:
            # Добавляем новый товар
            cart_item = self.cart_item_model(
                cart_id=cart.id,
                product_id=item_in.product_id,
                quantity=item_in.quantity
            )
            db.add(cart_item)
            db.commit()
            db.refresh(cart_item)
            return cart_item

    def update_cart_item(self, db: Session, user_id: int, item_id: int, item_in: CartItemUpdate) -> Optional[CartItem]:
        cart = self.get_user_cart(db, user_id)
        if not cart:
            return None

        cart_item = db.query(self.cart_item_model).filter(
            and_(
                self.cart_item_model.id == item_id,
                self.cart_item_model.cart_id == cart.id
            )
        ).first()

        if cart_item:
            cart_item.quantity = item_in.quantity
            db.commit()
            db.refresh(cart_item)

        return cart_item

    def remove_item_from_cart(self, db: Session, user_id: int, item_id: int) -> bool:
        cart = self.get_user_cart(db, user_id)
        if not cart:
            return False

        cart_item = db.query(self.cart_item_model).filter(
            and_(
                self.cart_item_model.id == item_id,
                self.cart_item_model.cart_id == cart.id
            )
        ).first()

        if cart_item:
            db.delete(cart_item)
            db.commit()
            return True
        return False

    def clear_cart(self, db: Session, user_id: int) -> bool:
        cart = self.get_user_cart(db, user_id)
        if cart:
            db.query(self.cart_item_model).filter(
                self.cart_item_model.cart_id == cart.id
            ).delete()
            db.commit()
            return True
        return False


cart_repo = CartRepository()