from bson import ObjectId
from datetime import datetime
from bson import ObjectId
import json
from fastapi import HTTPException

class AdminRepository:
    def __init__(self, db):
        self.db = db

    async def check_event_exists(self, event_data : dict) -> bool:
        collection = self.db['events']

        events = await collection.find_one({
            "$and" : [
                {"title" : event_data.title},
                {"location" : event_data.location},
                {"$expr": { "$gt": ["$date", "$$NOW"] }}
            ]
        })
        # print(events)
        return events is not None

    async def add_event_repo(self, event_data : dict, user_id : str):
        collection = self.db['events']

        event = {
            "title":  event_data.title,
            "date": event_data.date,
            "location": event_data.location,
            "total_slots": event_data.total_slots,
            "available_slots": event_data.total_slots,
            "created_by": ObjectId(user_id),
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }

        await collection.insert_one(event)

        event['created_by'] = str(event['created_by'])
        event['_id'] = str(event["_id"])

        return event

    async def get_event_by_id_repo(self, event_id : str, user_id : str):
        collection = self.db['events']

        event = await collection.find_one({
            "_id" : ObjectId(event_id)
        })

        if not event :
            raise HTTPException(status_code=403, detail="Event not available")
        
        if ObjectId(user_id) != event["created_by"] : 
            raise HTTPException(status_code=403, detail="Event is not created by current user")
        
        return {"Title":event['title'], "Location": event["location"], "Date" : event["date"]}
    
    async def get_all_events_repo(self, user_id : str):
        collection = self.db['events']

        cursor = collection.find({
            "created_by" : ObjectId(user_id)
        })

        events = await cursor.to_list(length=None) 

        return {
            "Events": [
                {"Title": e.get('title'), "Location": e.get('location'), "Date":e.get('date'), "Event_id" : str(e.get("_id"))} 
                for e in events
            ]
        }
    
    async def upadte_event_by_id_repo(self, event_data : dict, event_id : str, user_id : str):
        collection = self.db['events']
        event = {
                        "title": event_data.title, 
                        "date": event_data.date, 
                        "location": event_data.location, 
                        "total_slots": event_data.total_slots,
                        "updated_at": datetime.now()
                    }

        await collection.update_one(
            {"$and" : [{"_id" : ObjectId(event_id)},{"created_by":ObjectId(user_id)}]},
            {
                "$set": event
            }
        )
        event['_id'] = event_id
        return event
    
    async def delete_event_by_id_repo(self, event_id : str, user_id : str):
        collection = self.db['events']

        result = await collection.delete_one(
            {"_id": ObjectId(event_id), "created_id" : ObjectId(user_id) }
        )

        if result.deleted_count == 1:
            return {"message" : "Event with id : {event_id} is deleted"}
        else:
            return {"message" : "No document matched with event id."}
    