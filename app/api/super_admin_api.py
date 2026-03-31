from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Annotated

from app.dependencies.dependencies import get_current_user
from app.schemas.admin_schemas import AdminRegisterRequest
from app.services.super_admin_services import SuperAdminServices
from app.dependencies.connection import get_db

admin_register = APIRouter()

@admin_register.post("/register/admin")
async def register_admin(admin_data : AdminRegisterRequest, user : Annotated[dict, Depends(get_current_user)], db : Annotated[AsyncIOMotorDatabase , Depends(get_db)]):
    return await SuperAdminServices(db).add_admin_services(admin_data, user['username'])