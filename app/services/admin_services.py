from fastapi import HTTPException

from app.repositories.admin_repo import AdminRepository


class AdminServices:
    def __init__(self, db):
        self.db = db
        self.repo = AdminRepository(db)

    async def add_event_service(self, event_data : dict, user_id : str):
        if await self.repo.check_event_exists(event_data):
            raise HTTPException(status_code=403, detail="Event with same and location avaiable")
        
        return await self.repo.add_event_repo(event_data, user_id)
    
    async def get_event_by_id_service(self, event_id : str, user_id : str): 
        return await self.repo.get_event_by_id_repo(event_id, user_id)
    
    async def get_all_event_service(self, user_id : str):
        return await self.repo.get_all_events_repo(user_id)
    
    async def update_event_by_id_service(self, event_data, event_id : str, user_id : str):
        events = await self.repo.get_event_by_id_repo(event_id, user_id)
        print(events)
        return await self.repo.upadte_event_by_id_repo(event_data, event_id, user_id)

    async def delete_event_by_id(self, event_id : str, user_id : str):
        events = await self.repo.get_event_by_id_repo(event_id, user_id)
        print(events)
        return await self.repo.delete_event_by_id_repo(event_id, user_id)