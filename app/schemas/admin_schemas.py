from pydantic import BaseModel, Field
from datetime import datetime


class AllEvents(BaseModel):
    Title : str
    Location : str
    Date : datetime
    Event_id : str

class GetAllEventResponse(BaseModel):
    Events : list[AllEvents]

class AddEventResponse(BaseModel):
    title : str
    date : datetime
    location : str
    total_slots : int
    available_slots : int
    created_by : str
    created_at : datetime
    updated_at : datetime
    id : str = Field(..., alias="_id")

    model_config = {
        "populate_by_name": True
    }


class GetEventByIdResponse(BaseModel):
    Title : str
    Location : str
    Date : datetime


class UpdateEventRequest(BaseModel):
    title : str
    date : datetime
    location : str
    total_slots : int
    updated_at : datetime
    id : str = Field(..., alias="_id")

    model_config = {
        "populate_by_name": True
    }


class DeleteEventResponse(BaseModel):
    message : str