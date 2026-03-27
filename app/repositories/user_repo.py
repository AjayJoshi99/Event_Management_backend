from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError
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

        if not event :
            raise HTTPException(status_code=403, detail="Event does not exists")
        
        
        return event['date'] > datetime.now()


    async def create_event_repo(self, event_id: str, user_id: str, session):
        collection = self.db["events"]

        result = await collection.find_one_and_update(
            {"_id": ObjectId(event_id), "total_slots": {"$gt": 0}},
            {"$inc": {"available_slots": -1}},
            return_document=ReturnDocument.AFTER,
            session=session 
        )

        if result is None:
            raise HTTPException(status_code=403, detail="No slots available or event not found!")

        collection = self.db["bookings"]

        try:
            bookings_coll = self.db["bookings"]
            new_booking = {
                "user_id": ObjectId(user_id),
                "event_id": ObjectId(event_id),
                "status": "success",
                "created_at": datetime.now(),
            }
            
            result = await bookings_coll.insert_one(new_booking, session=session)
            
            new_booking["_id"] = str(result.inserted_id)
            new_booking["user_id"] = str(new_booking["user_id"])
            new_booking["event_id"] = str(new_booking["event_id"])

            return {
                "message": "Booking successful", 
                "booking_details": new_booking
            }

        except DuplicateKeyError:
            raise HTTPException(
                status_code=400, 
                detail="You have already booked a slot for this event."
            )
        

    async def get_all_events_repo(self):
        collection = self.db["events"]

        result = collection.find(
            {"$expr": { "$gt": ["$date", "$$NOW"] }}
        )

        values  = await result.to_list(length=None)
        events = []
        for event in values:
            events.append(
                {
                   "Title" : event['title'],
                   "Date" : event['date'],
                   "Locaiton" : event['location'],
                   "Event_Id" : str(event['_id'] )
                }
            )

        return {"Current Active events" : events}

    async def get_event_by_id_repo(self, event_id : str):
        collection = self.db['events']

        event = await collection.find_one({
            "_id" : ObjectId(event_id)
        })

        if not event :
            raise HTTPException(status_code=403, detail="Event not available")
        
        return {"Title":event['title'], "Location": event["location"], "Date" : event["date"], "event_id" : str(event['_id'])}

    async def get_all_booked_events_repo(self, user_id : str):
        collection = self.db['bookings']

        cursor = collection.aggregate([
            {
                "$match" : {
                    "user_id" : ObjectId(user_id)
                }
            },
            {
                "$lookup": {
                    "from": "events",
                    "localField": "event_id",
                    "foreignField": "_id",
                    
                    "as": "event_details"
                }
            },
            {
                "$unwind": "$event_details"
            },
            
        ])

        result = await cursor.to_list(length=None)
        events = []
        for event in result :
            events.append({
                "event_id" : str(event["event_id"]),
                "status": event['status'],
                "event_details" : event['event_details']['title'],
                "date" : event["event_details"]['date'],
                "location" : event['event_details']['location']
            })

        return {"user_id" : str(user_id), "Event_details" : events}

