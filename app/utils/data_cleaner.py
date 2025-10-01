import logging
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models.product import Product, Review
from app.models.order import CartItem, Cart
from app.models.user import User

logger = logging.getLogger(__name__)


async def delete_products_by_ids(db: Session, product_ids: list[int]):
    """Удаление товаров по списку ID"""
    try:
        # Сначала удаляем связанные записи
        # Удаляем отзывы
        db.query(Review).filter(Review.product_id.in_(product_ids)).delete(synchronize_session=False)

        # Удаляем товары из корзин
        db.query(CartItem).filter(CartItem.product_id.in_(product_ids)).delete(synchronize_session=False)

        # Удаляем сами товары
        result = db.query(Product).filter(Product.id.in_(product_ids)).delete(synchronize_session=False)

        db.commit()
        logger.info(f"Удалено товаров: {result}")
        return {"deleted_products": result}

    except Exception as e:
        db.rollback()
        logger.error(f"Ошибка удаления товаров: {e}")
        raise


async def delete_users_by_ids(db: Session, user_ids: list[int]):
    """Удаление пользователей по списку ID"""
    try:
        # Нельзя удалять администраторов
        admin_users = db.query(User).filter(
            and_(User.id.in_(user_ids), User.is_superuser == True)
        ).count()

        if admin_users > 0:
            return {"error": "Cannot delete admin users", "deleted_users": 0}

        # Сначала удаляем связанные записи
        # Удаляем отзывы пользователей
        db.query(Review).filter(Review.user_id.in_(user_ids)).delete(synchronize_session=False)

        # Удаляем корзины пользователей
        db.query(Cart).filter(Cart.user_id.in_(user_ids)).delete(synchronize_session=False)

        # Удаляем самих пользователей
        result = db.query(User).filter(
            and_(User.id.in_(user_ids), User.is_superuser == False)
        ).delete(synchronize_session=False)

        db.commit()
        logger.info(f"Удалено пользователей: {result}")
        return {"deleted_users": result}

    except Exception as e:
        db.rollback()
        logger.error(f"Ошибка удаления пользователей: {e}")
        raise


async def clear_all_data(db: Session, model_name: str):
    """Очистка всех данных указанной модели"""
    try:
        models = {
            "products": Product,
            "users": User,
            "reviews": Review,
            "cart_items": CartItem,
            "carts": Cart
        }

        if model_name not in models:
            return {"error": f"Unknown model: {model_name}"}

        model = models[model_name]
        result = db.query(model).delete()
        db.commit()

        logger.info(f"Очищена таблица {model_name}: {result} записей")
        return {"cleared_records": result, "model": model_name}

    except Exception as e:
        db.rollback()
        logger.error(f"Ошибка очистки данных: {e}")
        raise