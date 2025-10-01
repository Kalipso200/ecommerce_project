from typing import List, Optional
from sqlalchemy.orm import Session


class ProductService:
    def __init__(self, db: Session):
        self.db = db

    def get_products_with_filters(
            self,
            skip: int = 0,
            limit: int = 100,
            category_id: Optional[int] = None,
            min_price: Optional[float] = None,
            max_price: Optional[float] = None,
            sort_by: str = "id",
            sort_order: str = "asc"
    ) -> List:
        """Получить товары с фильтрацией и сортировкой через репозиторий"""
        from app.db.repositories.product import product_repo

        return product_repo.get_multi_with_filters(
            db=self.db,
            skip=skip,
            limit=limit,
            category_id=category_id,
            min_price=min_price,
            max_price=max_price,
            sort_by=sort_by,
            sort_order=sort_order
        )