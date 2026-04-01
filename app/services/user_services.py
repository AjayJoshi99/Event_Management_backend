from fastapi import HTTPException

from app.repositories.user_repo import UserRepository
from app.utils.sendmail import send_notification_mail
from app.dependencies.connection import client
from app.utils.redis_helper import get_event, store_events_in_cache
from app.utils.redis_helper import delete_event_list, create_event_list, add_event, get_event_list

class UserServices:
    def __init__(self, db):
        self.db = db
        self.repo = UserRepository(db)

    async def create_event_service(self, event_id, user : dict):
        """
        This service function handles the logic for creating a new event booking for a user. It first checks if the event is still available by calling the check_event_availablity method from the repository. If the event is already completed, it raises an HTTPException with a 403 status code. If the event is available, it proceeds to create the booking by calling the create_event_repo method from the repository, passing the event_id, user_id, and session for transaction management. After successfully creating the booking, it sends a notification email to the user with the booking details using a background task (send_notification_mail). Finally, it returns the result of the booking creation.
        
        :param self: The instance of the UserServices class
        :param event_id: event id 
        :param user: The authenticated user information, which includes details such as the user's ID and email. This information is used to associate the booking with the user and to send a notification email after the booking is created.
        :type user: dict
        """
        async with await client.start_session() as session:
            async with session.start_transaction():
                check_date = await self.repo.check_event_availablity(event_id)
                if not check_date:
                    raise HTTPException(status_code=403, detail="Event is already completed")
                
                result =  await self.repo.create_event_repo(event_id, user["user_id"], session=session)
                send_notification_mail.delay(user['email'], result.get("booking_details"))
                return result

    async def get_all_events_services(self):
        """
        This service function retrieves all active events from the database. It first checks if there is a cached list of events available in Redis by calling the get_event_list function. If a cache is found, it iterates through the cached event IDs, retrieves the event details from Redis using the get_event function, and constructs a list of active events to return. If no cache is found, it queries the database for all active events using the get_all_events_repo method from the repository, stores the retrieved events in the Redis cache using the store_events_in_cache function, and then returns the result.
        
        :param self: The instance of the UserServices class
        """
        cache = get_event_list()
        if cache:
            events = []
            print(cache)
            for event_id in cache:
                print(event_id)
                data = get_event(f"event:{event_id}")

                if data:
                    events.append({
                        "Title": data.get("Title") or data.get("title"),
                        "Date": data.get("Date") or data.get("date"),
                        "Locaiton": data.get("Locaiton") or data.get("location"),
                        "Event_Id": event_id
                    })

            return {"Current_Active_events": events}
        result =  await self.repo.get_all_events_repo()
        store_events_in_cache(result['Current_Active_events'])
        return result 
    
    async def get_event_by_id_service(self, event_id):
        """
        This service function retrieves the details of a specific event by its ID. It first checks if the event details are available in the Redis cache by calling the get_event function with the event ID. If the event details are found in the cache, it returns them immediately. If not, it queries the database for the event details using the get_event_by_id_repo method from the repository, stores the retrieved event details in the Redis cache using the add_event function, and then returns the result.
        
        :param self: The instance of the UserServices class
        :param event_id: The ID of the event to retrieve
        """
        cached_event = get_event(f"event:{event_id}")
        if cached_event:
            return cached_event
        result = await self.repo.get_event_by_id_repo(event_id)
        add_event(f'event{event_id}', result)
        return result

    async def get_all_booked_event_service(self, user_id : str):
        """
        This service function retrieves all events that a specific user has booked. It takes the user's ID as a parameter and calls the get_all_booked_events_repo method from the repository to fetch the list of booked events for that user. The result is then returned to the caller.  
        
        :param self: The instance of the UserServices class
        :param user_id: The ID of the user whose booked events are to be retrieved
        :type user_id: str
        """
        return await self.repo.get_all_booked_events_repo(user_id)