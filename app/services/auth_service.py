from motor.motor_asyncio import AsyncIOMotorDatabase
from fastapi import Response
from fastapi import HTTPException

from app.repositories.auth_repo import AuthRepository
from app.utils.sendmail import send_mail
from app.core.redis_setup import redis_server
from app.utils.redis_helper import check_email_token


class AuthService:
    def __init__(self, db : AsyncIOMotorDatabase):
        self.db = db 
        self.repo = AuthRepository(db)

    async def register_user(self, user_data : dict):
        """
        Docstring for register_user
        
        :param self: Object instance
        :param user_data: User information
        """
        if await self.repo.check_user(user_data):
            raise HTTPException(status_code=401, detail="User already exists")

        send_mail.delay(user_data.email)

        return await self.repo.register_user_repo(user_data)
    
    async def verify_user_service(self, token : str):

        cache = check_email_token(token)
        # print(cache)
        if not cache :
            raise HTTPException(status_code=401, detail="Token is expired")
        
        return await self.repo.verify_user_repo(cache)

    async def login_service(self, response : Response, user_data : dict):
        
        return await self.repo.login_repo(response, user_data )
    