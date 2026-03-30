from fastapi import HTTPException

from app.repositories.admin_repo import AdminRepository
from app.utils.redis_helper import (add_event_to_list, add_event, 
                                    update_event, delete_event, 
                                    get_event_list, delete_event_list, 
                                    create_event_list
                                    )
class AdminServices:
    def __init__(self, db):
        self.db = db
        self.repo = AdminRepository(db)

    async def add_event_service(self, event_data : dict, user_id : str):
        """
        This service function handles the logic for adding a new event to the database. It first checks if an event with the same name and location already exists using the repository's check_event_exists method. If such an event exists, it raises an HTTPException with a 403 status code. If the event does not exist, it proceeds to add the event to the database using the add_event_repo method of the repository. After successfully adding the event, it updates the Redis cache by adding the new event to the list of events and creating a cache entry for the event itself.
        
        :param self: The instance of the AdminServices class.
        :param event_data: The data for the event to be added.
        :param user_id: The ID of the user adding the event.
        """
        if await self.repo.check_event_exists(event_data):
            raise HTTPException(status_code=403, detail="Event with same and location avaiable")
        
        result = await self.repo.add_event_repo(event_data, user_id)
        add_event_to_list(result['_id'])
        add_event(f"event:{result['_id']}", result)
        return result
    
    async def get_event_by_id_service(self, event_id : str, user_id : str): 
        """
        This service function retrieves an event by its ID from the database. It uses the get_event_by_id_repo method of the AdminRepository to fetch the event details. The function takes the event ID and user ID as parameters, which are used to identify the specific event and ensure that the user has the necessary permissions to access it. The retrieved event details are then returned to the caller.
        
        :param self: The instance of the AdminServices class.
        :param event_id: The ID of the event to retrieve.
        :type event_id: str
        :param user_id: The ID of the user requesting the event.
        :type user_id: str
        """
        return await self.repo.get_event_by_id_repo(event_id, user_id)
    
    async def get_all_event_service(self, user_id : str):
        """
        This service function retrieves all events from the database for a given user. It uses the get_all_events_repo method of the AdminRepository to fetch the list of events. The function takes the user ID as a parameter to ensure that the events returned are relevant to the user's permissions and access rights. The retrieved list of events is then returned to the caller.
        
        :param self: The instance of the AdminServices class.
        :param user_id: The ID of the user for whom to retrieve events.
        :type user_id: str
        """
        return await self.repo.get_all_events_repo(user_id)
    
    async def update_event_by_id_service(self, event_data : dict, event_id : str, user_id : str):
        """
        This service function updates an existing event in the database based on its ID. It first checks if the event exists using the get_event_by_id_repo method of the AdminRepository. If the event does not exist, it raises an HTTPException. If the event exists, it proceeds to update the event details using the upadte_event_by_id_repo method of the repository. After successfully updating the event, it updates the Redis cache by modifying the cache entry for the updated event.
        
        :param self: The instance of the AdminServices class.
        :param event_data: The updated event data.
        :type event_data: dict
        :param event_id: The ID of the event to update.
        :type event_id: str
        :param user_id: The ID of the user updating the event.
        :type user_id: str
        """
        await self.repo.get_event_by_id_repo(event_id, user_id)
        result = await self.repo.upadte_event_by_id_repo(event_data, event_id, user_id)
        update_event(f"event:{event_id}", result)
        return result

    async def delete_event_by_id(self, event_id : str, user_id : str):
        """
        This service function deletes an event from the database based on its ID. It first checks if the event exists using the get_event_by_id_repo method of the AdminRepository. If the event does not exist, it raises an HTTPException. If the event exists, it proceeds to delete the event using the delete_event_by_id_repo method of the repository. After successfully deleting the event, it updates the Redis cache by removing the cache entry for the deleted event and updating the list of events in the cache.
        
        :param self: The instance of the AdminServices class.
        :param event_id: The ID of the event to delete.
        :type event_id: str
        :param user_id: The ID of the user deleting the event.
        :type user_id: str
        """
        await self.repo.get_event_by_id_repo(event_id, user_id)
        result =  await self.repo.delete_event_by_id_repo(event_id, user_id)

        delete_event(f"event:{event_id}")
        event_ids = get_event_list()
        events= []

        for _id in event_ids:
            if _id == event_id : continue
            events.append(_id)

        delete_event_list()
        create_event_list(events)
        return result 