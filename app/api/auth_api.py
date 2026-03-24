from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Annotated

from app.schemas.auth_schemas import RegisterRequest
from app.services.auth_service import AuthService
from app.db.connection import get_db

auth_router = APIRouter()

@auth_router.post("/register")
async def register_route(user_data: RegisterRequest,  db: Annotated[AsyncIOMotorDatabase , Depends(get_db)]):
    
    return await AuthService(db).register_user(user_data)

@auth_router.get("/verify-email/{token}")
async def verify_user_email(token : str, db: Annotated[AsyncIOMotorDatabase , Depends(get_db)]):
    return await AuthService(db).verify_user_service(token)