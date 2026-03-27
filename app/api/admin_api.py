from fastapi import APIRouter, Depends
from typing import Annotated
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.dependencies.dependencies import get_current_user
from app.services.admin_services import AdminServices
from app.dependencies.connection import get_db
from app.schemas.event_schemas import AddEventRequest
from app.dependencies.permissions import PermissionChecker
from app.schemas.admin_schemas import (GetAllEventResponse, AddEventResponse, 
                                       GetEventByIdResponse, UpdateEventRequest,
                                       DeleteEventResponse
                                       )


admin_route = APIRouter(dependencies=[Depends(PermissionChecker(["Admin"]))])


@admin_route.get("/", response_model=GetAllEventResponse)
async def get_all_events(user : Annotated[dict, Depends(get_current_user)], db: Annotated[AsyncIOMotorDatabase , Depends(get_db)]):
    return await AdminServices(db).get_all_event_service(user['user_id'])


@admin_route.post("/", response_model=AddEventResponse)
async def add_event_route(event_data : AddEventRequest, user : Annotated[dict, Depends(get_current_user)], db: Annotated[AsyncIOMotorDatabase , Depends(get_db)]):
    return await AdminServices(db).add_event_service(event_data, user['user_id'])


@admin_route.get("/{event_id}", response_model=GetEventByIdResponse)
async def get_event_by_id(event_id : str, user : Annotated[dict, Depends(get_current_user)], db: Annotated[AsyncIOMotorDatabase , Depends(get_db)]):
    return await AdminServices(db).get_event_by_id_service(event_id, user['user_id'])


@admin_route.put("/{event_id}", response_model=UpdateEventRequest)
async def update_event_by_id(event_details : AddEventRequest , event_id : str, user : Annotated[dict, Depends(get_current_user)], db: Annotated[AsyncIOMotorDatabase , Depends(get_db)]):
    return await AdminServices(db).update_event_by_id_service(event_details, event_id, user['user_id'])


@admin_route.delete("/{event_id}", response_model=DeleteEventResponse)
async def delete_event_by_id(event_id : str, user : Annotated[dict, Depends(get_current_user)], db: Annotated[AsyncIOMotorDatabase , Depends(get_db)]):
    return await AdminServices(db).delete_event_by_id(event_id, user['user_id'])

