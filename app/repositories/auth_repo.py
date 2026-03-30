from motor.motor_asyncio import AsyncIOMotorDatabase
from fastapi import HTTPException, Response

from app.core.security import (get_hashed_password, verify_password,
                               create_access_token, create_refresh_token
                               )


class AuthRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db

    async def check_user(self, user_data : dict) -> bool:
        """
        This method is used to check if user already exists in the database, it will be called when user try to register
        
        :param self: Object instance
        :param user_data: User information
        :type user_data: dict
        :return: True if user already exists, False otherwise
        :rtype: bool
        """
        collection = self.db["user_details"]

        user = await collection.find_one(
            {
                "$or": [
                    {"$and": [{"username": user_data.user_name}, {"verified": 1}]},
                    {"$and": [{"email": user_data.email}, {"verified": 1}]},
                ]
            }
        )

        await collection.delete_one({
            "$or": [
                    {"$and": [{"username": user_data.user_name}, {"verified": 0}]},
                    {"$and": [{"email": user_data.email}, {"verified": 0}]},
                ]}
        )

        return user != None

    async def register_user_repo(self, user_data : dict) -> dict:
        """
        This method is used to register user in the database, it will be called when user try to register
        
        :param self: Object instance
        :param user_data: User information
        :type user_data: dict
        :return: Registration message
        :rtype: dict
        """

        collection = self.db["user_details"]

        hashed_pass = get_hashed_password(user_data.password)

        user_id = await collection.insert_one(
            {
                "username": user_data.user_name,
                "email": user_data.email,
                "password": hashed_pass,
                "role" : "User",
                "verified": 0,
                "created_at": user_data.created_at,
            }
        )

        return {"message": f"User registered with id {user_id}"}
        
    async def verify_user_repo(self, email : str) -> dict:
        """
        This method is used to verify user email, it will be called when user click on the link sent to their email
        
        :param self: Object instance
        :param email: User email
        :type email: str
        :return: Verification message
        :rtype: dict
        """
        collection = self.db["user_details"]

        await collection.update_one(
            {"email": email},
            { "$set": {"verified": 1}}
        )

        return {"message" : "Email verified successfully"}

    async def login_repo(self, response : Response, user_data) -> dict:
        """
        This method is used to login user, it will be called when user submit their login form
        
        :param self: Object instance
        :param response: Response object
        :type response: Response
        :param user_data: User login information
        :return: Login tokens
        :rtype: dict
        """

        collection = self.db["user_details"]

        user = await collection.find_one(
            {
                "username" : user_data.username
            }
        )

        match_pass = verify_password(user_data.password, user['password'])

        if not match_pass:
            raise HTTPException(status_code=401, detail="Invalid username or password")
        
        if user["verified"] == 0:
            raise HTTPException(status_code=401, detail="Email is not verified")
        
        access_token = create_access_token({"username":user_data.username, "role":user["role"], "user_id": str(user["_id"]), "email" : user["email"]})
        refresh_token = create_refresh_token({"username":user_data.username, "role":user["role"], "user_id": str(user["_id"]), "email" : user["email"]})

        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=604800,
            path="/"
        )

        return {
            "access_token" : access_token,
            "refresh_token" : refresh_token,
            "token_type": "bearer"
        }
