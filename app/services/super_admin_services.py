from fastapi import HTTPException

from app.core.config import settings
from app.utils.sendmail import send_mail
from app.repositories.super_admin_repo import SuperAdminRepo

class SuperAdminServices:
    def __init__(self, db):
        self.db = db
        self.repo = SuperAdminRepo(db)

    async def add_admin_services(self, admin_data : dict, user_name : str):

        if user_name != settings.SUPER_ADMIN_USERNAME :
            raise HTTPException(status_code=403, detail= "Only super admin can access this functionality")
        

        result = await self.repo.register_admin(admin_data)
        
        send_mail.delay(admin_data.email)

        return result