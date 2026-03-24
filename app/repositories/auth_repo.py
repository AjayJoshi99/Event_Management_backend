from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.security import get_hashed_password


class AuthRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db

    async def check_user(self, user_data):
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

    async def register_user_repo(self, user_data):

        collection = self.db["user_details"]

        hashed_pass = get_hashed_password(user_data.password)

        user_id = await collection.insert_one(
            {
                "username": user_data.user_name,
                "email": user_data.email,
                "password": hashed_pass,
                "verified": 0,
                "created_at": user_data.created_at,
            }
        )

        return {"message": f"User registered with id {user_id}"}
        
    async def verify_user_repo(self, email : str):
        collection = self.db["user_details"]

        await collection.update_one(
            {"email": email},
            { "$set": {"verified": 1}}
        )

        return {"message" : "Email verified successfully"}
