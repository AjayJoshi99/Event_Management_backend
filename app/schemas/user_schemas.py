from datetime import datetime
from pydantic import BaseModel, Field


class CreateBookingRequest(BaseModel):
    event_id: str


class BookingDetails(BaseModel):
    id: str = Field(..., alias="_id")
    user_id: str
    event_id: str
    status: str
    created_at: datetime

    model_config = {
        "populate_by_name": True
    }


class CreateBookingResponse(BaseModel):
    message: str
    booking_details: BookingDetails


class EventSummary(BaseModel):
    Event_id: str
    Title: str
    Location: str
    Date: datetime


class UserEventsResponse(BaseModel):
    Current_Active_events: list[EventSummary]


class BookedEventSummary(BaseModel):
    event_id: str
    status: str
    event_details: str
    date: datetime
    location: str


class UserBookedEventsResponse(BaseModel):
    user_id: str
    Event_details: list[BookedEventSummary]