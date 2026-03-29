from fastapi import APIRouter, Depends
from typing import Annotated
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.services.user_services import UserServices
from app.dependencies.dependencies import get_current_user
from app.dependencies.connection import get_db
from app.schemas.user_schemas import CreateBookingRequest, CreateBookingResponse, UserEventsResponse, UserBookedEventsResponse

user_router = APIRouter()


@user_router.post("/", response_model=CreateBookingResponse)
async def create_event_booking(
    payload: CreateBookingRequest,
    user: Annotated[dict, Depends(get_current_user)],
    db: Annotated[AsyncIOMotorDatabase, Depends(get_db)],
):
    return await UserServices(db).create_event_service(payload.event_id, user)


@user_router.get("/")
async def get_all_events(db : Annotated[AsyncIOMotorDatabase, Depends(get_db)]):
    return await UserServices(db).get_all_events_services()


@user_router.get("/me")
async def get_all_booked_events( user : Annotated[dict , Depends(get_current_user)], db : Annotated[AsyncIOMotorDatabase, Depends(get_db)]):
    return await UserServices(db).get_all_booked_event_service(user["user_id"])


@user_router.get("/{event_id}")
async def get_event_by_id(event_id : str ,db : Annotated[AsyncIOMotorDatabase, Depends(get_db)]):
    return await UserServices(db).get_event_by_id_service(event_id)