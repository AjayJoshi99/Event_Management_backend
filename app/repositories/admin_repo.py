from bson import ObjectId
from datetime import datetime
from bson import ObjectId
import json
from fastapi import HTTPException

class AdminRepository:
    def __init__(self, db):
        self.db = db

    async def check_event_exists(self, event_data : dict) -> bool:
        """
        This method checks if an event with the same title and location already exists in the database. It queries the 'events' collection for any document that matches the given title and location, and has a date that is greater than the current date (i.e., upcoming events). If such an event is found, it returns True, indicating that an event with the same title and location already exists. If no such event is found, it returns False.
        
        :param self: The instance of the AdminRepository class.
        :param event_data: The data for the event to check.
        :type event_data: dict
        :return: True if an event with the same title and location exists, False otherwise.
        :rtype: bool
        """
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
        """
        This method adds a new event to the database. It takes the event data and the user ID of the creator as parameters. The method constructs an event document with the provided data, including the title, date, location, total slots, available slots (initially set to total slots), created_by (the user ID), created_at (current timestamp), and updated_at (current timestamp). It then inserts this document into the 'events' collection in the database. After successfully adding the event, it returns the newly created event document with the created_by and _id fields converted to strings for easier handling in other parts of the application.
        
        :param self: The instance of the AdminRepository class.
        :param event_data: The data for the event to be added.
        :type event_data: dict
        :param user_id: The ID of the user adding the event.
        :type user_id: str
        """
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
        """
        This method retrieves an event from the database based on its ID. It takes the event ID and the user ID as parameters. The method queries the 'events' collection for a document that matches the given event ID. If no such event is found, it raises an HTTPException with a 403 status code, indicating that the event is not available. If the event is found but was not created by the user making the request (i.e., the created_by field does not match the user ID), it raises another HTTPException with a 403 status code, indicating that the event is not created by the current user. If the event is found and was created by the user, it returns a dictionary containing the title, location, and date of the event.
        
        :param self: The instance of the AdminRepository class.
        :param event_id: The ID of the event to retrieve.
        :type event_id: str
        :param user_id: The ID of the user requesting the event.
        :type user_id: str
        """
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
        """
        This method retrieves all events from the database that were created by a specific user. It takes the user ID as a parameter and queries the 'events' collection for documents where the created_by field matches the given user ID. The method then constructs a list of events, where each event is represented as a dictionary containing the title, location, date, and event ID. Finally, it returns a dictionary with a single key "Events" that maps to the list of event dictionaries.
        
        :param self: Object reference to the instance of the AdminRepository class.
        :param user_id: The ID of the user whose events are to be retrieved.
        :type user_id: str
        :return: A dictionary containing a list of events created by the specified user.
        :rtype: dict
        """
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
        """
        This method updates an existing event in the database based on its ID. It takes the updated event data, the event ID, and the user ID as parameters. The method first checks if the event exists and is created by the user using the get_event_by_id_repo method. If the event does not exist or is not created by the user, it raises an HTTPException. If the event exists and is created by the user, it constructs an updated event document with the new details (title, date, location, total slots) and updates the updated_at timestamp. It then performs an update operation on the 'events' collection to modify the existing event document with the new details. Finally, it returns a dictionary containing the updated title, location, date, and event ID.
        
        :param self: Object reference to the instance of the AdminRepository class.
        :param event_data: The updated event data.
        :type event_data: dict
        :param event_id: The ID of the event to be updated.
        :type event_id: str
        :param user_id: The ID of the user who created the event.
        :type user_id: str
        """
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
        """
        This method deletes an event from the database based on its ID. It takes the event ID and the user ID as parameters. The method first checks if the event exists and is created by the user using the get_event_by_id_repo method. If the event does not exist or is not created by the user, it raises an HTTPException. If the event exists and is created by the user, it performs a delete operation on the 'events' collection to remove the event document that matches the given event ID and was created by the specified user. Finally, it returns a dictionary indicating whether the deletion was successful or if no document matched the event ID.
        
        :param self: Object reference to the instance of the AdminRepository class.
        :param event_id: The ID of the event to be deleted.
        :type event_id: str
        :param user_id: The ID of the user who created the event.
        :type user_id: str
        """
        collection = self.db['events']

        result = await collection.delete_one(
            {"_id": ObjectId(event_id), "created_id" : ObjectId(user_id) }
        )

        if result.deleted_count == 1:
            return {"message" : "Event with id : {event_id} is deleted"}
        else:
            return {"message" : "No document matched with event id."}
    