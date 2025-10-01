from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel, Field

router = APIRouter()


class ReviewBase(BaseModel):
    product_id: int
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None


class ReviewCreate(ReviewBase):
    pass


class ReviewUpdate(BaseModel):
    rating: Optional[int] = Field(None, ge=1, le=5)
    comment: Optional[str] = None


class ReviewResponse(ReviewBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True


class ReviewListResponse(BaseModel):
    reviews: list[ReviewResponse]
    total: int
    average_rating: float

    class Config:
        from_attributes = True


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
        "Review": get_product_models()["Review"],
        "User": get_user_model()
    }


def get_current_user_dependency():
    """Ленивая загрузка зависимости текущего пользователя"""
    security_components = get_security()
    return security_components["get_current_active_user"]


@router.get("/products/{product_id}/reviews", response_model=ReviewListResponse)
@get_cache_decorator()(expire=300)
async def get_product_reviews(
        request: Request,
        product_id: int,
        db: Session = Depends(get_db())
):
    """Получить отзывы для товара"""
    models = get_models()

    Product = models["Product"]
    Review = models["Review"]

    # Проверяем существование товара
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Получаем отзывы
    reviews = db.query(Review).filter(Review.product_id == product_id).all()

    # Вычисляем средний рейтинг
    from sqlalchemy import func
    avg_rating = db.query(func.avg(Review.rating)).filter(
        Review.product_id == product_id
    ).scalar() or 0.0

    return ReviewListResponse(
        reviews=reviews,
        total=len(reviews),
        average_rating=round(avg_rating, 2)
    )


@router.post("/", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
async def create_review(
        review_data: ReviewCreate,
        db: Session = Depends(get_db()),
        current_user=Depends(get_current_user_dependency)
):
    """Создать отзыв"""
    models = get_models()
    invalidate_cache = get_invalidate_cache()

    Product = models["Product"]
    Review = models["Review"]

    # Проверяем существование товара
    product = db.query(Product).filter(Product.id == review_data.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Проверяем, не оставлял ли пользователь уже отзыв
    existing_review = db.query(Review).filter(
        Review.product_id == review_data.product_id,
        Review.user_id == current_user.id
    ).first()

    if existing_review:
        raise HTTPException(
            status_code=400,
            detail="You have already reviewed this product"
        )

    review = Review(
        product_id=review_data.product_id,
        user_id=current_user.id,
        rating=review_data.rating,
        comment=review_data.comment
    )

    db.add(review)
    db.commit()
    db.refresh(review)

    # Инвалидируем кеш отзывов для этого товара
    invalidate_cache(f"cache:/api/reviews/products/{review_data.product_id}*")

    return review


@router.put("/{review_id}", response_model=ReviewResponse)
async def update_review(
        review_id: int,
        review_data: ReviewUpdate,
        db: Session = Depends(get_db()),
        current_user=Depends(get_current_user_dependency)
):
    """Обновить отзыв"""
    models = get_models()
    invalidate_cache = get_invalidate_cache()

    Review = models["Review"]

    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")

    # Проверяем права доступа
    if review.user_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions to update this review"
        )

    for field, value in review_data.model_dump(exclude_unset=True).items():
        setattr(review, field, value)

    db.commit()
    db.refresh(review)

    # Инвалидируем кеш
    invalidate_cache(f"cache:/api/reviews/products/{review.product_id}*")

    return review


@router.delete("/{review_id}")
async def delete_review(
        review_id: int,
        db: Session = Depends(get_db()),
        current_user=Depends(get_current_user_dependency)
):
    """Удалить отзыв"""
    models = get_models()
    invalidate_cache = get_invalidate_cache()

    Review = models["Review"]

    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")

    # Проверяем права доступа
    if review.user_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions to delete this review"
        )

    product_id = review.product_id
    db.delete(review)
    db.commit()

    # Инвалидируем кеш
    invalidate_cache(f"cache:/api/reviews/products/{product_id}*")

    return {"message": "Review deleted successfully"}