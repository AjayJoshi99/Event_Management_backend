from datetime import datetime, timedelta, timezone
from pydantic import BaseModel, Field, field_validator

class AddEventRequest(BaseModel):
    title: str
    date: datetime = Field(
        default_factory=lambda: datetime.now() + timedelta(days=10)
    )
    location: str
    total_slots: int

    @field_validator('date')
    @classmethod
    def date_must_be_in_future(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
            
        if value < datetime.now(timezone.utc):
            raise ValueError('The event date must be in the future')
        return value

class EventId(BaseModel):
    event_id : str