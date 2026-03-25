from fastapi import APIRouter, Depends
from typing import Annotated
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.services.user_services import UserServices
from app.dependencies.dependencies import get_current_user
from app.dependencies.connection import get_db

user_router = APIRouter()

@user_router.post("/")
async def create_event_booking(event_id : str, user : Annotated[dict , Depends(get_current_user)], db : Annotated[AsyncIOMotorDatabase, Depends(get_db)] ):
    return await UserServices(db).create_event_service(event_id, user['user_id'])