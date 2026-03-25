from fastapi import APIRouter, Depends
from typing import Annotated
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.dependencies.dependencies import get_current_user
from app.services.admin_services import AdminServices
from app.dependencies.connection import get_db
from app.schemas.event_schemas import AddEventRequest
from app.dependencies.permissions import PermissionChecker

admin_route = APIRouter()


@admin_route.post("/", dependencies=[Depends(PermissionChecker(["Admin"]))])
async def add_event_route(event_data : AddEventRequest, user : Annotated[dict, Depends(get_current_user)], db: Annotated[AsyncIOMotorDatabase , Depends(get_db)]):
    return await AdminServices(db).add_event_service(event_data, user['user_id'])