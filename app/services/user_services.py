from fastapi import HTTPException

from app.repositories.user_repo import UserRepository

class UserServices:
    def __init__(self, db):
        self.db = db
        self.repo = UserRepository(db)

    async def create_event_service(self, event_id, user_id):
        check_date = self.repo.check_event_availablity(event_id)

        if not check_date :
            raise HTTPException(status_code=403, details="Event is already completed")
        
        result = await self.repo.create_event_repo(event_id, user_id)
        
        if result :
            return result 