from fastapi import HTTPException

from app.core.config import settings
from app.utils.sendmail import send_mail
from app.repositories.super_admin_repo import SuperAdminRepo
from app.repositories.auth_repo import AuthRepository

class SuperAdminServices:
    def __init__(self, db):
        self.db = db
        self.repo = SuperAdminRepo(db)
        self.auth_repo = AuthRepository(db)

    async def add_admin_services(self, admin_data : dict, user_name : str):
        """
        This services first checks usermaneif it does not match with super admin raise error else register as admin and send verification email.
        
        :param self: Object
        :param admin_data: registration data
        :type admin_data: dict
        :param user_name: currect logged in username
        :type user_name: str
        """

        if user_name != settings.SUPER_ADMIN_USERNAME :
            raise HTTPException(status_code=403, detail= "Only super admin can access this functionality")
        
        if await self.auth_repo.check_user(admin_data):
            raise HTTPException(status_code=401, detail="User already exists")

        result = await self.repo.register_admin(admin_data)
        
        send_mail.delay(admin_data.email)

        return result