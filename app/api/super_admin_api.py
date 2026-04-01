from fastapi import APIRouter, Depends
from app.schemas.admin_schemas import AdminRegisterRequest
from app.dependencies.connection import get_db
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Annotated

from app.services.super_admin_services import SuperAdminServices

admin_register = APIRouter()

@admin_register.post("/register/admin/{username}/{password}")
async def register_admin(
    username: str,
    password: str,
    admin_data: AdminRegisterRequest,
    db: Annotated[AsyncIOMotorDatabase, Depends(get_db)]
):
    return await SuperAdminServices(db).add_admin_services(
        admin_data, username, password
    )