from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from typing import Optional

router = APIRouter()
security = HTTPBearer()


class UserLogin(BaseModel):
    username: str
    password: str


class UserRegister(BaseModel):
    username: str
    email: EmailStr
    password: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    first_name: Optional[str]
    last_name: Optional[str]
    is_active: bool
    is_superuser: bool

    class Config:
        from_attributes = True


def get_db():
    """Ленивая загрузка зависимости БД"""
    from app.core import get_database
    db_components = get_database()
    return db_components["get_db"]


def get_security():
    """Ленивая загрузка security компонентов"""
    from app.core import get_security
    return get_security()


def get_models():
    """Ленивая загрузка моделей"""
    from app.models import get_user_model
    return {
        "User": get_user_model()
    }


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegister, db: Session = Depends(get_db())):
    """Регистрация нового пользователя"""
    security_components = get_security()
    models = get_models()

    User = models["User"]
    get_password_hash = security_components["get_password_hash"]

    # Проверяем, существует ли пользователь
    existing_user = db.query(User).filter(
        (User.username == user_data.username) | (User.email == user_data.email)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already registered"
        )

    # Создаем нового пользователя
    hashed_password = get_password_hash(user_data.password)
    user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hashed_password,
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        is_superuser=False
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


@router.post("/login", response_model=Token)
async def login(user_data: UserLogin, db: Session = Depends(get_db())):
    """Аутентификация пользователя"""
    security_components = get_security()
    models = get_models()

    User = models["User"]
    verify_password = security_components["verify_password"]
    create_access_token = security_components["create_access_token"]
    create_refresh_token = security_components["create_refresh_token"]

    # Ищем пользователя
    user = db.query(User).filter(User.username == user_data.username).first()
    if not user:
        user = db.query(User).filter(User.email == user_data.username).first()

    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )

    # Создаем токены
    access_token = create_access_token(data={"sub": user.username})
    refresh_token = create_refresh_token(data={"sub": user.username})

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


@router.post("/refresh", response_model=Token)
async def refresh_token(
        refresh_token: str,
        db: Session = Depends(get_db())
):
    """Обновление access token"""
    security_components = get_security()
    models = get_models()

    User = models["User"]
    verify_token = security_components["verify_token"]
    create_access_token = security_components["create_access_token"]
    create_refresh_token = security_components["create_refresh_token"]

    payload = verify_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    username = payload.get("sub")
    user = db.query(User).filter(User.username == username).first()

    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )

    # Создаем новые токены
    new_access_token = create_access_token(data={"sub": user.username})
    new_refresh_token = create_refresh_token(data={"sub": user.username})

    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }


@router.post("/logout")
async def logout():
    """Выход из системы"""
    return {"message": "Successfully logged out"}


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user = Depends(lambda: get_security()["get_current_user"])):
    return current_user