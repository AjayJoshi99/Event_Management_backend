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
        async with await client.start_session() as session:
            async with session.start_transaction():
                check_date = await self.repo.check_event_availablity(event_id)
                if not check_date:
                    raise HTTPException(status_code=403, detail="Event is already completed")
                
                result =  await self.repo.create_event_repo(event_id, user["user_id"], session=session)
                send_notification_mail.delay(user['email'], result.get("booking_details"))
                return result

    async def get_all_events_services(self):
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
        cached_event = get_event(f"event:{event_id}")
        if cached_event:
            return cached_event
        result = await self.repo.get_event_by_id_repo(event_id)
        add_event(f'event{event_id}', result)
        return result

    async def get_all_booked_event_service(self, user_id : str):
        return await self.repo.get_all_booked_events_repo(user_id)