import logging
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.db.base_class import Base
from app.db.session import engine
from app.core.security import get_password_hash

# Импортируем все модели
from app.models.user import User
from app.models.product import Category, Product, Review
from app.models.order import Cart, CartItem

logger = logging.getLogger(__name__)


def init_database() -> None:
    """Инициализация базы данных - создание таблиц"""
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Таблицы базы данных успешно созданы")
    except Exception as e:
        print(f"❌ Ошибка при создании таблиц: {e}")
        raise


def seed_database() -> None:
    """Заполнение базы данных тестовыми данными"""
    db = SessionLocal()
    try:
        # Создаем категории
        categories_data = [
            {"id": 1, "name": "Смартфоны", "description": "Мобильные телефоны и смартфоны"},
            {"id": 2, "name": "Ноутбуки", "description": "Портативные компьютеры"},
            {"id": 3, "name": "Наушники", "description": "Беспроводные и проводные наушники"},
            {"id": 4, "name": "Планшеты", "description": "Планшетные компьютеры"},
            {"id": 5, "name": "Умные часы", "description": "Смарт-часы и фитнес-трекеры"},
            {"id": 6, "name": "Игровые консоли", "description": "Игровые приставки и аксессуары"}
        ]

        for category_data in categories_data:
            existing_category = db.query(Category).filter(Category.id == category_data["id"]).first()
            if not existing_category:
                category = Category(**category_data)
                db.add(category)
                print(f"✅ Создана категория: {category_data['name']}")

        # Создаем администратора
        existing_admin = db.query(User).filter(User.email == "admin@example.com").first()
        if not existing_admin:
            admin_user = User(
                email="admin@example.com",
                username="admin",
                hashed_password=get_password_hash("admin123"),
                first_name="Admin",
                last_name="User",
                is_superuser=True
            )
            db.add(admin_user)
            print("✅ Создан администратор")

        # Создаем обычного пользователя
        existing_user = db.query(User).filter(User.email == "user@example.com").first()
        if not existing_user:
            regular_user = User(
                email="user@example.com",
                username="user",
                hashed_password=get_password_hash("user123"),
                first_name="Regular",
                last_name="User",
                is_superuser=False
            )
            db.add(regular_user)
            print("✅ Создан обычный пользователь")

        # Создаем тестовые товары
        products_data = [
            {
                "id": 1, "name": "iPhone 14 Pro", "description": "Смартфон Apple с камерой 48 МП",
                "price": 999.99, "category_id": 1, "stock_quantity": 50,
                "image_url": "https://example.com/iphone14.jpg", "rating": 4.8, "review_count": 125
            },
            {
                "id": 2, "name": "Samsung Galaxy S23", "description": "Android смартфон с экраном 120 Гц",
                "price": 849.99, "category_id": 1, "stock_quantity": 75,
                "image_url": "https://example.com/galaxyS23.jpg", "rating": 4.6, "review_count": 89
            },
            {
                "id": 3, "name": "MacBook Pro 16", "description": "Ноутбук Apple с процессором M2",
                "price": 2399.99, "category_id": 2, "stock_quantity": 25,
                "image_url": "https://example.com/macbook16.jpg", "rating": 4.9, "review_count": 67
            },
            {
                "id": 4, "name": "Dell XPS 13", "description": "Ультрабук с безрамочным экраном",
                "price": 1299.99, "category_id": 2, "stock_quantity": 40,
                "image_url": "https://example.com/dellxps13.jpg", "rating": 4.5, "review_count": 42
            },
            {
                "id": 5, "name": "Sony WH-1000XM4", "description": "Беспроводные наушники с шумоподавлением",
                "price": 349.99, "category_id": 3, "stock_quantity": 100,
                "image_url": "https://example.com/sonyxm4.jpg", "rating": 4.7, "review_count": 156
            }
        ]

        for product_data in products_data:
            existing_product = db.query(Product).filter(Product.id == product_data["id"]).first()
            if not existing_product:
                product = Product(**product_data)
                db.add(product)
                print(f"✅ Создан товар: {product_data['name']}")

        # Создаем тестовые отзывы
        reviews_data = [
            {"product_id": 1, "user_id": 2, "rating": 5, "comment": "Отличный телефон! Камера просто супер."},
            {"product_id": 1, "user_id": 1, "rating": 4, "comment": "Хороший смартфон, но цена завышена."},
            {"product_id": 2, "user_id": 2, "rating": 5, "comment": "Лучший Android на рынке!"},
            {"product_id": 3, "user_id": 1, "rating": 5, "comment": "Мощный ноутбук для работы."},
            {"product_id": 5, "user_id": 2, "rating": 5, "comment": "Шумоподавление работает идеально."},
        ]

        for review_data in reviews_data:
            existing_review = db.query(Review).filter(
                Review.product_id == review_data["product_id"],
                Review.user_id == review_data["user_id"]
            ).first()
            if not existing_review:
                review = Review(**review_data)
                db.add(review)
                print(f"✅ Создан отзыв для товара {review_data['product_id']}")

        # Создаем тестовую корзину для пользователя
        existing_cart = db.query(Cart).filter(Cart.user_id == 2).first()
        if not existing_cart:
            cart = Cart(user_id=2)
            db.add(cart)
            db.flush()  # Получаем ID корзины

            # Добавляем товары в корзину
            cart_items_data = [
                {"cart_id": cart.id, "product_id": 1, "quantity": 1},
                {"cart_id": cart.id, "product_id": 5, "quantity": 2},
            ]

            for item_data in cart_items_data:
                cart_item = CartItem(**item_data)
                db.add(cart_item)

            print("✅ Создана тестовая корзина с товарами")

        db.commit()
        print("✅ Тестовые данные успешно добавлены в базу данных")

    except Exception as e:
        db.rollback()
        print(f"❌ Ошибка при заполнении базы данных: {e}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        db.close()


def init() -> None:
    """Полная инициализация базы данных"""
    print("🚀 Начинаем инициализацию базы данных...")
    init_database()
    seed_database()
    print("🎉 База данных успешно инициализирована!")


if __name__ == "__main__":
    init()