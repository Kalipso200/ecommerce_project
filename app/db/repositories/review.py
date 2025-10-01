from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.product import Review
from app.schemas.review import ReviewCreate, ReviewUpdate


class ReviewRepository:
    """Репозиторий для работы с отзывами"""

    def __init__(self):
        self.model = Review

    def get(self, db: Session, review_id: int) -> Optional[Review]:
        return db.query(self.model).filter(self.model.id == review_id).first()

    def get_by_product(self, db: Session, product_id: int, skip: int = 0, limit: int = 100) -> List[Review]:
        return db.query(self.model).filter(
            self.model.product_id == product_id
        ).offset(skip).limit(limit).all()

    def get_by_user(self, db: Session, user_id: int, skip: int = 0, limit: int = 100) -> List[Review]:
        return db.query(self.model).filter(
            self.model.user_id == user_id
        ).offset(skip).limit(limit).all()

    def create(self, db: Session, review_in: ReviewCreate, user_id: int) -> Review:
        review = self.model(**review_in.model_dump(), user_id=user_id)
        db.add(review)
        db.commit()
        db.refresh(review)

        # Обновляем рейтинг товара
        self._update_product_rating(db, review.product_id)

        return review

    def update(self, db: Session, review_id: int, review_in: ReviewUpdate) -> Optional[Review]:
        review = self.get(db, review_id)
        if review:
            for field, value in review_in.model_dump(exclude_unset=True).items():
                setattr(review, field, value)
            db.commit()
            db.refresh(review)

            # Обновляем рейтинг товара
            self._update_product_rating(db, review.product_id)

        return review

    def delete(self, db: Session, review_id: int) -> bool:
        review = self.get(db, review_id)
        if review:
            product_id = review.product_id
            db.delete(review)
            db.commit()

            # Обновляем рейтинг товара
            self._update_product_rating(db, product_id)
            return True
        return False

    def get_product_stats(self, db: Session, product_id: int) -> Tuple[float, int]:
        """Получить средний рейтинг и количество отзывов для товара"""
        result = db.query(
            func.avg(self.model.rating).label('average_rating'),
            func.count(self.model.id).label('review_count')
        ).filter(
            self.model.product_id == product_id
        ).first()

        return result.average_rating or 0.0, result.review_count or 0

    def _update_product_rating(self, db: Session, product_id: int):
        """Обновить рейтинг товара"""
        from app.db.repositories.product import product_repo

        average_rating, review_count = self.get_product_stats(db, product_id)

        product = product_repo.get(db, product_id)
        if product:
            product.rating = round(average_rating, 2)
            product.review_count = review_count
            db.commit()


review_repo = ReviewRepository()