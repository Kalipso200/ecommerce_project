from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate


class UserRepository:
    """Репозиторий для работы с пользователями"""

    def __init__(self):
        self.model = User

    def get(self, db: Session, user_id: int) -> Optional[User]:
        return db.query(self.model).filter(self.model.id == user_id).first()

    def get_by_email(self, db: Session, email: str) -> Optional[User]:
        return db.query(self.model).filter(self.model.email == email).first()

    def get_by_username(self, db: Session, username: str) -> Optional[User]:
        return db.query(self.model).filter(self.model.username == username).first()

    def get_multi(self, db: Session, skip: int = 0, limit: int = 100) -> List[User]:
        return db.query(self.model).offset(skip).limit(limit).all()

    def create(self, db: Session, user_in: UserCreate) -> User:
        from app.core.security import get_password_hash

        user_data = user_in.model_dump()
        user_data["hashed_password"] = get_password_hash(user_data.pop("password"))

        user = self.model(**user_data)
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def update(self, db: Session, user_id: int, user_in: UserUpdate) -> Optional[User]:
        user = self.get(db, user_id)
        if user:
            update_data = user_in.model_dump(exclude_unset=True)

            # Если обновляется пароль, хешируем его
            if "password" in update_data:
                from app.core.security import get_password_hash
                update_data["hashed_password"] = get_password_hash(update_data.pop("password"))

            for field, value in update_data.items():
                setattr(user, field, value)

            db.commit()
            db.refresh(user)
        return user

    def delete(self, db: Session, user_id: int) -> bool:
        user = self.get(db, user_id)
        if user:
            db.delete(user)
            db.commit()
            return True
        return False

    def authenticate(self, db: Session, username: str, password: str) -> Optional[User]:
        from app.core.security import verify_password

        user = self.get_by_username(db, username)
        if not user:
            user = self.get_by_email(db, username)

        if not user or not verify_password(password, user.hashed_password):
            return None

        return user


# Создаем экземпляр репозитория
user_repo = UserRepository()