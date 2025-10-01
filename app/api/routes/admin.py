from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
import os

router = APIRouter()


class DeleteProductsRequest(BaseModel):
    product_ids: List[int]


class DeleteUsersRequest(BaseModel):
    user_ids: List[int]


class ClearDataRequest(BaseModel):
    model_name: str


def get_db():
    """Ленивая загрузка зависимости БД"""
    from app.core import get_database
    db_components = get_database()
    return db_components["get_db"]


def get_security():
    """Ленивая загрузка security зависимостей"""
    from app.core import get_security
    return get_security()


def get_utils():
    """Ленивая загрузка утилит"""
    from app.utils import (
        initialize_database_from_csv,
        import_products_from_csv,
        import_users_from_csv,
        delete_products_by_ids,
        delete_users_by_ids,
        clear_all_data
    )
    return {
        "initialize_database_from_csv": initialize_database_from_csv,
        "import_products_from_csv": import_products_from_csv,
        "import_users_from_csv": import_users_from_csv,
        "delete_products_by_ids": delete_products_by_ids,
        "delete_users_by_ids": delete_users_by_ids,
        "clear_all_data": clear_all_data
    }


@router.post("/reinit-database")
async def reinitialize_database(
        background_tasks: BackgroundTasks,
        csv_file_path: str = "sample_products.csv",
        db: Session = Depends(get_db()),
        current_user=Depends(lambda: get_security()["get_current_admin_user"])
):
    """Переинициализация БД из CSV"""
    utils = get_utils()

    if not os.path.exists(csv_file_path):
        raise HTTPException(status_code=404, detail=f"CSV file not found: {csv_file_path}")

    background_tasks.add_task(utils["initialize_database_from_csv"], db, csv_file_path)

    return {
        "message": "Database reinitialization started in background",
        "csv_file": csv_file_path,
        "status": "processing"
    }


@router.post("/import/products")
async def import_products(
        csv_file_path: str,
        background_tasks: BackgroundTasks,
        db: Session = Depends(get_db()),
        current_user=Depends(lambda: get_security()["get_current_admin_user"])
):
    """Импорт товаров из CSV"""
    utils = get_utils()

    if not os.path.exists(csv_file_path):
        raise HTTPException(status_code=404, detail=f"CSV file not found: {csv_file_path}")

    background_tasks.add_task(utils["import_products_from_csv"], db, csv_file_path)

    return {
        "message": "Products import started in background",
        "file_path": csv_file_path,
        "status": "processing"
    }


@router.post("/import/users")
async def import_users(
        csv_file_path: str,
        background_tasks: BackgroundTasks,
        db: Session = Depends(get_db()),
        current_user=Depends(lambda: get_security()["get_current_admin_user"])
):
    """Импорт пользователей из CSV"""
    utils = get_utils()

    if not os.path.exists(csv_file_path):
        raise HTTPException(status_code=404, detail=f"CSV file not found: {csv_file_path}")

    background_tasks.add_task(utils["import_users_from_csv"], db, csv_file_path)

    return {
        "message": "Users import started in background",
        "file_path": csv_file_path,
        "status": "processing"
    }


@router.post("/delete/products")
async def delete_products(
        request: DeleteProductsRequest,
        background_tasks: BackgroundTasks,
        db: Session = Depends(get_db()),
        current_user=Depends(lambda: get_security()["get_current_admin_user"])
):
    """Удаление товаров по ID"""
    utils = get_utils()

    background_tasks.add_task(utils["delete_products_by_ids"], db, request.product_ids)

    return {
        "message": "Products deletion started in background",
        "product_ids": request.product_ids,
        "status": "processing"
    }


@router.post("/delete/users")
async def delete_users(
        request: DeleteUsersRequest,
        background_tasks: BackgroundTasks,
        db: Session = Depends(get_db()),
        current_user=Depends(lambda: get_security()["get_current_admin_user"])
):
    """Удаление пользователей по ID"""
    utils = get_utils()

    background_tasks.add_task(utils["delete_users_by_ids"], db, request.user_ids)

    return {
        "message": "Users deletion started in background",
        "user_ids": request.user_ids,
        "status": "processing"
    }


@router.post("/clear-data")
async def clear_data(
        request: ClearDataRequest,
        background_tasks: BackgroundTasks,
        db: Session = Depends(get_db()),
        current_user=Depends(lambda: get_security()["get_current_admin_user"])
):
    """Очистка данных модели"""
    utils = get_utils()

    background_tasks.add_task(utils["clear_all_data"], db, request.model_name)

    return {
        "message": f"Data clearance for {request.model_name} started in background",
        "model_name": request.model_name,
        "status": "processing"
    }