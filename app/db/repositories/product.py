from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc, asc
from app.models.product import Product, Category
from app.schemas.product import ProductCreate, ProductUpdate, CategoryCreate, CategoryUpdate


class ProductRepository:
    """
    Репозиторий для работы с товарами
    """

    def __init__(self):
        self.model = Product

    def get(self, db: Session, id: int):
        return db.query(self.model).filter(self.model.id == id).first()

    def get_multi_with_filters(
            self,
            db: Session,
            *,
            skip: int = 0,
            limit: int = 100,
            category_id: Optional[int] = None,
            min_price: Optional[float] = None,
            max_price: Optional[float] = None,
            min_rating: Optional[float] = None,
            in_stock: Optional[bool] = None,
            sort_by: str = "id",
            sort_order: str = "asc"
    ) -> List:
        """Получить товары с фильтрами и сортировкой"""
        query = db.query(self.model).filter(self.model.is_active == True)

        # Применяем фильтры
        if category_id:
            query = query.filter(self.model.category_id == category_id)
        if min_price is not None:
            query = query.filter(self.model.price >= min_price)
        if max_price is not None:
            query = query.filter(self.model.price <= max_price)
        if min_rating is not None:
            query = query.filter(self.model.rating >= min_rating)
        if in_stock:
            query = query.filter(self.model.stock_quantity > 0)

        # Применяем сортировку
        sort_field = getattr(self.model, sort_by, self.model.id)
        if sort_order == "desc":
            query = query.order_by(desc(sort_field))
        else:
            query = query.order_by(asc(sort_field))

        return query.offset(skip).limit(limit).all()

    def search_products(
            self,
            db: Session,
            search_term: str,
            skip: int = 0,
            limit: int = 100
    ) -> List[Product]:
        """Поиск товаров по названию и описанию"""
        return db.query(self.model).filter(
            and_(
                self.model.is_active == True,
                or_(
                    self.model.name.ilike(f"%{search_term}%"),
                    self.model.description.ilike(f"%{search_term}%")
                )
            )
        ).offset(skip).limit(limit).all()

    def get_products_by_category(
            self,
            db: Session,
            category_id: int,
            skip: int = 0,
            limit: int = 100
    ) -> List[Product]:
        """Получить товары по категории"""
        return db.query(self.model).filter(
            self.model.category_id == category_id,
            self.model.is_active == True
        ).offset(skip).limit(limit).all()

    def update_product_rating(
            self,
            db: Session,
            product_id: int,
            new_rating: float,
            review_count: int
    ) -> Product:
        """Обновить рейтинг товара"""
        product = self.get(db, product_id)
        if product:
            product.rating = new_rating
            product.review_count = review_count
            db.add(product)
            db.commit()
            db.refresh(product)
        return product


# Создаем экземпляр репозитория
product_repo = ProductRepository()


class CategoryRepository:
    """
    Репозиторий для работы с категориями
    """

    def __init__(self):
        self.model = Category

    def get(self, db: Session, category_id: int):
        return db.query(self.model).filter(self.model.id == category_id).first()

    def get_by_name(self, db: Session, name: str):
        return db.query(self.model).filter(self.model.name == name).first()

    def get_all(self, db: Session, skip: int = 0, limit: int = 100):
        return db.query(self.model).offset(skip).limit(limit).all()

    def create(self, db: Session, category_in: CategoryCreate):
        category = self.model(**category_in.model_dump())
        db.add(category)
        db.commit()
        db.refresh(category)
        return category

    def update(self, db: Session, category_id: int, category_in: CategoryUpdate):
        category = self.get(db, category_id)
        if category:
            for field, value in category_in.model_dump(exclude_unset=True).items():
                setattr(category, field, value)
            db.commit()
            db.refresh(category)
        return category

    def delete(self, db: Session, category_id: int):
        category = self.get(db, category_id)
        if category:
            db.delete(category)
            db.commit()
            return True
        return False

    def get_with_products(self, db: Session, category_id: int):
        """Получить категорию с товарами"""
        return db.query(self.model).filter(self.model.id == category_id).first()


# Создаем экземпляр репозитория категорий
category_repo = CategoryRepository()