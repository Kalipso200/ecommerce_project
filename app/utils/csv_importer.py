import csv
import logging
import os
from sqlalchemy.orm import Session
from app.models.product import Product, Category
from app.models.user import User
from app.core.security import get_password_hash

logger = logging.getLogger(__name__)


async def initialize_database_from_csv(db: Session, csv_file_path: str = "sample_products.csv"):
    """Инициализация базы данных из CSV файла"""
    try:
        # Создаем базовые категории
        categories_data = [
            {"id": 1, "name": "Смартфоны", "description": "Мобильные телефоны и смартфоны"},
            {"id": 2, "name": "Ноутбуки", "description": "Портативные компьютеры"},
            {"id": 3, "name": "Наушники", "description": "Беспроводные и проводные наушники"},
            {"id": 4, "name": "Планшеты", "description": "Планшетные компьютеры"},
            {"id": 5, "name": "Умные часы", "description": "Смарт-часы и фитнес-трекеры"},
            {"id": 6, "name": "Игровые консоли", "description": "Игровые приставки и аксессуары"}
        ]

        for cat_data in categories_data:
            if not db.query(Category).filter(Category.id == cat_data["id"]).first():
                category = Category(**cat_data)
                db.add(category)

        # Создаем базовых пользователей
        users_data = [
            {
                "id": 1, "email": "admin@example.com", "username": "admin",
                "hashed_password": get_password_hash("admin123"),
                "first_name": "Admin", "last_name": "User", "is_superuser": True
            },
            {
                "id": 2, "email": "user@example.com", "username": "user",
                "hashed_password": get_password_hash("user123"),
                "first_name": "Regular", "last_name": "User", "is_superuser": False
            },
        ]

        for user_data in users_data:
            if not db.query(User).filter(User.id == user_data["id"]).first():
                user = User(**user_data)
                db.add(user)

        # Импортируем товары из CSV
        if os.path.exists(csv_file_path):
            imported_count = await import_products_from_csv(db, csv_file_path)
            logger.info(f"Инициализация БД завершена: {imported_count['imported']} товаров из CSV")
        else:
            logger.warning(f"CSV файл {csv_file_path} не найден, БД будет пустой")

        db.commit()
        return {"status": "success", "message": "Database initialized from CSV"}

    except Exception as e:
        db.rollback()
        logger.error(f"Ошибка инициализации БД: {e}")
        raise


async def import_products_from_csv(db: Session, csv_file_path: str):
    """Импорт товаров из CSV файла"""
    try:
        imported_count = 0
        updated_count = 0

        with open(csv_file_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)

            for row in reader:
                # Преобразуем данные
                product_data = {
                    'id': int(row['id']),
                    'name': row['name'],
                    'description': row.get('description', ''),
                    'price': float(row['price']),
                    'category_id': int(row['category_id']),
                    'image_url': row.get('image_url', ''),
                    'stock_quantity': int(row.get('stock_quantity', 0)),
                    'rating': float(row.get('rating', 0.0)),
                    'review_count': int(row.get('review_count', 0))
                }

                # Проверяем существование товара
                existing_product = db.query(Product).filter(Product.id == product_data['id']).first()

                if existing_product:
                    # Обновляем существующий товар
                    for key, value in product_data.items():
                        setattr(existing_product, key, value)
                    updated_count += 1
                else:
                    # Создаем новый товар
                    product = Product(**product_data)
                    db.add(product)
                    imported_count += 1

        db.commit()
        logger.info(f"CSV импорт завершен: {imported_count} новых, {updated_count} обновленных товаров")
        return {"imported": imported_count, "updated": updated_count}

    except Exception as e:
        db.rollback()
        logger.error(f"Ошибка импорта CSV: {e}")
        raise


async def import_users_from_csv(db: Session, csv_file_path: str):
    """Импорт пользователей из CSV файла"""
    try:
        imported_count = 0

        with open(csv_file_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)

            for row in reader:
                user_data = {
                    'id': int(row['id']),
                    'username': row['username'],
                    'email': row['email'],
                    'hashed_password': get_password_hash(row['password']),
                    'first_name': row.get('first_name', ''),
                    'last_name': row.get('last_name', ''),
                    'is_superuser': row.get('is_superuser', '').lower() == 'true'
                }

                # Проверяем существование пользователя
                existing_user = db.query(User).filter(
                    (User.id == user_data['id']) |
                    (User.username == user_data['username']) |
                    (User.email == user_data['email'])
                ).first()

                if not existing_user:
                    user = User(**user_data)
                    db.add(user)
                    imported_count += 1

        db.commit()
        logger.info(f"Импорт пользователей завершен: {imported_count} новых пользователей")
        return {"imported": imported_count}

    except Exception as e:
        db.rollback()
        logger.error(f"Ошибка импорта пользователей: {e}")
        raise