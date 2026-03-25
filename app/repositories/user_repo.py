from pymongo import ReturnDocument
from fastapi import HTTPException
from bson import ObjectId
from datetime import datetime


class UserRepository:
    def __init__(self, db):
        self.db = db

    async def check_event_availablity(self, event_id):
        collection = self.db["events"]

        event = await collection.find_one({
            "_id" : ObjectId(event_id)
        })

        return event['date'] > datetime.now()


    async def create_event_repo(self, event_id: str, user_id: str):
        collection = self.db["events"]

        result = await collection.find_one_with_update(
            {"_id": event_id, "total_slots": {"$gt": 0}},
            {"$inc": {"total_slots": -1}},
            return_document=ReturnDocument.AFTER,
        )

        if result is None:
            raise HTTPException("No slots available or event not found!")

        collection = self.db["bookings"]

        await collection.insert_one(
            {
                "user_id": ObjectId(user_id),
                "event_id": ObjectId(event_id),
                "status": "success",
                "created_at": datetime.now(),
            }
        )
        
        return {"message": "Event is booked !!!!"}
