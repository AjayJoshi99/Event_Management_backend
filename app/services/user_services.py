from fastapi import HTTPException

from app.repositories.user_repo import UserRepository
from app.utils.sendmail import send_notification_mail
from app.dependencies.connection import client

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
        return await self.repo.get_all_events_repo()
    
    async def get_event_by_id_service(self, event_id):
        return await self.repo.get_event_by_id_repo(event_id)

    async def get_all_booked_event_service(self, user_id : str):
        return await self.repo.get_all_booked_events_repo(user_id)