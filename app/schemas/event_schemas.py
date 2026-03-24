from pydantic import BaseModel, Field
from datetime import datetime, timedelta


class AddEventRequest(BaseModel):
    title : str
    date : datetime = Field(default_factory= datetime.now() + timedelta(days=10)) 
    location : str
    total_slots : int
