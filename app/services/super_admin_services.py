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

    async def add_admin_services(self, admin_data: dict, username: str, password: str):
        """
        Validate super admin credentials from env.
        Then register admin and send mail.
        """
        if ( username != settings.SUPER_ADMIN_USERNAME or password != settings.SUPER_ADMIN_PASSWORD ):
            raise HTTPException(
                status_code=403,
                detail="Invalid super admin credentials"
            )

        if await self.auth_repo.check_user(admin_data):
            raise HTTPException(
                status_code=401,
                detail="User already exists"
            )

        result = await self.repo.register_admin(admin_data)

        send_mail.delay(admin_data.email)

        return result