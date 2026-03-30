from motor.motor_asyncio import AsyncIOMotorDatabase
from fastapi import Response
from fastapi import HTTPException

from app.repositories.auth_repo import AuthRepository
from app.utils.sendmail import send_mail
from app.core.security import decode_refresh_token, create_access_token, create_refresh_token
from app.utils.redis_helper import check_email_token


class AuthService:
    def __init__(self, db : AsyncIOMotorDatabase):
        self.db = db 
        self.repo = AuthRepository(db)

    async def register_user(self, user_data : dict):
        """
        This method is used to register User
        
        :param self: Object instance
        :param user_data: User information
        """
        if await self.repo.check_user(user_data):
            raise HTTPException(status_code=401, detail="User already exists")

        send_mail.delay(user_data.email)

        return await self.repo.register_user_repo(user_data)
    
    async def verify_user_service(self, token : str):
        """
        This method is used to verify user email, it will be called when user click on the link sent to their email
        
        :param self: Object instance
        :param token: Email verification token
        :type token: str
        """

        cache = check_email_token(token)
        # print(cache)
        if not cache :
            raise HTTPException(status_code=401, detail="Token is expired")
        
        return await self.repo.verify_user_repo(cache)

    async def login_service(self, response : Response, user_data : dict):
        """
        This method is used to login user, it will be called when user submit their login form
        
        :param self: Object instance
        :param response: Response object
        :param user_data: User login information
        """
        
        return await self.repo.login_repo(response, user_data )
    
    def refresh_token_service(self, token : str, response : Response) -> dict:
        """This method is used to refresh access token, it will be called when user access token is expired and they have a valid refresh token
        :param self: Object instance
        :param token: Refresh token
        :type token: str
        :param response: Response object
        :type response: Response
        :return: Dictionary containing new access and refresh tokens
        :rtype: dict
        """
        payload = decode_refresh_token(token)
        access_token = create_access_token(payload)
        refresh_token = create_refresh_token(payload)

        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=604800 ,
            path="/"
        )

        return {
            "access_token" : access_token,
            "refresh_token" : refresh_token,
            "token_type": "bearer"
        }