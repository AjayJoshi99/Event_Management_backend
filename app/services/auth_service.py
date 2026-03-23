from motor.motor_asyncio import AsyncIOMotorDatabase

from app.repositories.auth_repo import AuthRepository

class AuthService:
    def __init__(self, db : AsyncIOMotorDatabase):
        self.db = db 
        self.repo = AuthRepository(db)

    async def register_user(self, user_data):
        """
        Docstring for register_user
        
        :param self: Object instance
        :param user_data: User information
        """
        return await self.repo.register_user_repo(user_data)