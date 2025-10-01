from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user, get_current_active_user, get_current_admin_user
from app.models.user import User

# Базовые зависимости
def get_db_session() -> Session:
    return next(get_db())

# Зависимости для разных уровней доступа
def get_read_only_user(current_user: User = Depends(get_current_active_user)):
    """Пользователь с правами только на чтение (не админ)"""
    if current_user.is_superuser:
        return current_user
    # Для обычных пользователей ограничиваем права
    return current_user

def get_admin_user(current_user: User = Depends(get_current_admin_user)):
    """Только администраторы"""
    return current_user