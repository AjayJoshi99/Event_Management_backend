from pydantic import BaseModel, Field, model_validator, EmailStr
from datetime import datetime, timezone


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


class AdminRegisterRequest(BaseModel):
    user_name : str 
    email : EmailStr
    password : str = Field(..., min_length=8)
    confirm_password : str = Field(..., min_length=8)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    @model_validator(mode='after')
    def check_passwords_match(self):
        if self.password != self.confirm_password:
            raise ValueError('Passwords do not match')
        return self
    