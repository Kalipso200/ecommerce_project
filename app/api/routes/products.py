from fastapi import APIRouter, Depends, Query, HTTPException, Request
from sqlalchemy.orm import Session
from typing import Optional

router = APIRouter()

# Схемы оставляем здесь для простоты (можно вынести в отдельный файл если нужно)
from pydantic import BaseModel
from datetime import datetime


class CategoryBase(BaseModel):
    name: str
    description: Optional[str] = None


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class CategoryResponse(CategoryBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    category_id: int
    image_url: Optional[str] = None
    stock_quantity: int = 0


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    category_id: Optional[int] = None
    stock_quantity: Optional[int] = None


class ProductResponse(ProductBase):
    id: int
    rating: float = 0.0
    review_count: int = 0
    is_active: bool = True
    created_at: datetime

    class Config:
        from_attributes = True


class ProductListResponse(BaseModel):
    products: list[ProductResponse]
    total: int
    skip: int
    limit: int

    class Config:
        from_attributes = True


# Ленивые загрузчики
def get_db():
    """Ленивая загрузка зависимости БД"""
    from app.core import get_database
    db_components = get_database()
    return db_components["get_db"]


def get_cache_decorator():
    """Ленивая загрузка декоратора кеширования"""
    from app.core import get_redis
    redis_components = get_redis()
    return redis_components["cache"]


def get_invalidate_cache():
    """Ленивая загрузка функции инвалидации кеша"""
    from app.core import get_redis
    redis_components = get_redis()
    return redis_components["invalidate_cache"]


def get_security():
    """Ленивая загрузка security зависимостей"""
    from app.core import get_security
    return get_security()


def get_models():
    """Ленивая загрузка моделей"""
    from app.models import get_product_models, get_user_model
    return {
        "Product": get_product_models()["Product"],
        "Category": get_product_models()["Category"],
        "User": get_user_model()
    }


@router.get("/", response_model=ProductListResponse)
@get_cache_decorator()(expire=300)  # Кеш на 5 минут
async def get_products(
        request: Request,
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=1000),
        category_id: Optional[int] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        db: Session = Depends(get_db())
):
    """Получить товары с фильтрацией"""
    models = get_models()

    Product = models["Product"]

    query = db.query(Product).filter(Product.is_active == True)

    # Применяем фильтры
    if category_id:
        query = query.filter(Product.category_id == category_id)
    if min_price is not None:
        query = query.filter(Product.price >= min_price)
    if max_price is not None:
        query = query.filter(Product.price <= max_price)

    # Получаем данные
    total = query.count()
    products = query.offset(skip).limit(limit).all()

    return ProductListResponse(
        products=products,
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/{product_id}", response_model=ProductResponse)
@get_cache_decorator()(expire=600)  # Кеш на 10 минут для отдельных товаров
async def get_product(
        request: Request,
        product_id: int,
        db: Session = Depends(get_db())
):
    """Получить товар по ID"""
    models = get_models()

    Product = models["Product"]

    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return product


@router.get("/categories/")
@get_cache_decorator()(expire=3600)  # Кеш на 1 час для категорий
async def get_categories(
        request: Request,
        db: Session = Depends(get_db())
):
    """Получить все категории"""
    models = get_models()

    Category = models["Category"]

    categories = db.query(Category).all()
    return categories


@router.post("/", response_model=ProductResponse)
async def create_product(
        product_data: ProductCreate,
        db: Session = Depends(get_db()),
        current_user=Depends(lambda: get_security()["get_current_admin_user"])
):
    """Создать новый товар (только для админов)"""
    models = get_models()
    invalidate_cache = get_invalidate_cache()

    Product = models["Product"]
    Category = models["Category"]

    # Проверяем существование категории
    category = db.query(Category).filter(Category.id == product_data.category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    # Создаем товар
    product = Product(**product_data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)

    # Инвалидируем кеш товаров
    invalidate_cache("cache:/api/products*")

    return product


@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
        product_id: int,
        product_data: ProductUpdate,
        db: Session = Depends(get_db()),
        current_user=Depends(lambda: get_security()["get_current_admin_user"])
):
    """Обновить товар (только для админов)"""
    models = get_models()
    invalidate_cache = get_invalidate_cache()

    Product = models["Product"]

    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Обновляем поля
    update_data = product_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)

    # Инвалидируем кеш этого товара и списка товаров
    invalidate_cache(f"cache:/api/products/{product_id}*")
    invalidate_cache("cache:/api/products*")

    return product


@router.delete("/{product_id}")
async def delete_product(
        product_id: int,
        db: Session = Depends(get_db()),
        current_user=Depends(lambda: get_security()["get_current_admin_user"])
):
    """Удалить товар (только для админов)"""
    models = get_models()
    invalidate_cache = get_invalidate_cache()

    Product = models["Product"]

    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(product)
    db.commit()

    # Инвалидируем кеш
    invalidate_cache(f"cache:/api/products/{product_id}*")
    invalidate_cache("cache:/api/products*")

    return {"message": "Product deleted successfully"}


@router.get("/search/")
@get_cache_decorator()(expire=300)
async def search_products(
        request: Request,
        query: str = Query(..., min_length=2, description="Search term"),
        skip: int = Query(0, ge=0),
        limit: int = Query(50, ge=1, le=100),
        db: Session = Depends(get_db())
):
    """Поиск товаров по названию и описанию"""
    models = get_models()

    Product = models["Product"]

    # Поиск с использованием ILIKE для case-insensitive поиска
    search_query = db.query(Product).filter(
        Product.is_active == True
    ).filter(
        (Product.name.ilike(f"%{query}%")) |
        (Product.description.ilike(f"%{query}%"))
    )

    total = search_query.count()
    products = search_query.offset(skip).limit(limit).all()

    return ProductListResponse(
        products=products,
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/category/{category_id}/products")
@get_cache_decorator()(expire=300)
async def get_products_by_category(
        request: Request,
        category_id: int,
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=1000),
        db: Session = Depends(get_db())
):
    """Получить товары по категории"""
    models = get_models()

    Product = models["Product"]
    Category = models["Category"]

    # Проверяем существование категории
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    query = db.query(Product).filter(
        Product.category_id == category_id,
        Product.is_active == True
    )

    total = query.count()
    products = query.offset(skip).limit(limit).all()

    return ProductListResponse(
        products=products,
        total=total,
        skip=skip,
        limit=limit
    )