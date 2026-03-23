from motor.motor_asyncio import AsyncIOMotorDatabase


class AuthRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db

    async def check_user(self, user_data):
        """
        check either user with same email and username exists or not
        
        :param self: Description
        :param user_data: Description
        """
        pass


    async def register_user_repo(self, user_data):
        collection = self.db["user_details"]
        user_id = await collection.insert_one(
            {
                "username": user_data.user_name,
                "email": user_data.email,
                "password": user_data.password,
                "verified" : 0,
                "created_at": user_data.created_at,
            }
        )
        return {"message": f"User registered with id {user_id}"}
