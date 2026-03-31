from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError
from fastapi import HTTPException
from bson import ObjectId
from datetime import datetime


class UserRepository:
    def __init__(self, db):
        self.db = db

    async def check_event_availablity(self, event_id):
        """
        This repository function checks the availability of an event by its ID. It queries the "events" collection in the database to find the event with the specified ID. If the event is not found, it raises an HTTPException with a 403 status code indicating that the event does not exist. If the event is found, it compares the event's date with the current date and time to determine if the event is still available (i.e., if the event date is in the future). The function returns True if the event is available and False if it has already been completed.
        
        :param self: The instance of the UserRepository class
        :param event_id: The ID of the event to check
        """
        collection = self.db["events"]

        event = await collection.find_one({
            "_id" : ObjectId(event_id)
        })

        if not event :
            raise HTTPException(status_code=403, detail="Event does not exists")
        
        
        return event['date'] > datetime.now()


    async def create_event_repo(self, event_id: str, user_id: str, session):
        """
        This repository function creates a new booking for a specified event and user. It first attempts to decrement the available slots for the event in the "events" collection, ensuring that there are still slots available. If the event is not found or there are no slots available, it raises an HTTPException with a 403 status code. If the event is successfully updated, it proceeds to create a new booking document in the "bookings" collection with the user ID, event ID, booking status, and creation timestamp. The function also handles potential duplicate bookings by catching the DuplicateKeyError and raising an appropriate HTTPException. Finally, it returns a success message along with the details of the created booking.
        
        :param self: The instance of the UserRepository class
        :param event_id: The ID of the event for which to create a booking
        :type event_id: str
        :param user_id: The ID of the user who is creating the booking
        :type user_id: str
        :param session: The database session to use for the transaction
        """
        collection = self.db["events"]

        result = await collection.find_one_and_update(
            {"_id": ObjectId(event_id), "available_slots": {"$gt": 0}},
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
        """
        This repository function retrieves all active events from the database. It queries the "events" collection to find all events where the event date is greater than the current date and time, indicating that the events are still upcoming. The function constructs a list of active events with their title, date, location, and event ID, and returns this list in a structured format.
        
        :param self: The instance of the UserRepository class
        """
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

        return {"Current_Active_events" : events}

    async def get_event_by_id_repo(self, event_id : str):
        """
        This repository function retrieves the details of a specific event by its ID. It queries the "events" collection in the database to find the event with the specified ID. If the event is not found, it raises an HTTPException with a 403 status code indicating that the event is not available. If the event is found, it returns a structured response containing the event's title, location, date, and event ID.
        
        :param self: The instance of the UserRepository class
        :param event_id: The ID of the event to retrieve
        :type event_id: str
        """
        collection = self.db['events']

        event = await collection.find_one({
            "_id" : ObjectId(event_id)
        })

        if not event :
            raise HTTPException(status_code=403, detail="Event not available")
        
        return {"Title":event['title'], "Location": event["location"], "Date" : event["date"], "event_id" : str(event['_id'])}

    async def get_all_booked_events_repo(self, user_id : str):
        """
        This repository function retrieves all events that a specific user has booked. It takes the user's ID as a parameter and performs an aggregation query on the "bookings" collection to find all bookings made by the user. The aggregation includes a lookup stage to join the "events" collection and retrieve the details of each booked event. The function then constructs a list of booked events with their status, event details, date, and location, and returns this list in a structured format.
        
        :param self: The instance of the UserRepository class
        :param user_id: The ID of the user whose booked events are to be retrieved
        :type user_id: str
        """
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

