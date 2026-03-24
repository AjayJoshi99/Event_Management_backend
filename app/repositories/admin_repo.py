from bson import ObjectId
from datetime import datetime

class AdminRepository:
    def __init__(self, db):
        self.db = db

    async def check_event_exists(self, event_data):
        collection = self.db['events']

        events = await collection.find_one({
            "$and" : [
                {"title" : event_data.title},
                {"location" : event_data.location},
                {"$expr": { "$gt": ["$date", "$$NOW"] }}
            ]
        })
        print(events)
        return events is not None

    async def add_event_repo(self, event_data, user_id):
        collection = self.db['events']

        event_id = await collection.insert_one({
            "title":  event_data.title,
            "date": event_data.date,
            "location": event_data.location,
            "total_slots": event_data.total_slots,
            "available_slots": event_data.total_slots,
            "created_by": ObjectId(user_id),
            "created_at": datetime.datetime.now(),
            "updated_at": datetime.datetime.now()
        })

        return {"Message" : f"Event is registed with event id {event_id}"}

