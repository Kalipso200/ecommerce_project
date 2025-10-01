# app/api/routes/users.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app import get_db, User
from app.schemas import UserResponse
from app.services import create_user_service

router = APIRouter()

@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    db: Session = Depends(get_db())
):
    user_service = create_user_service(db)
    return user_service.get_user(user_id)