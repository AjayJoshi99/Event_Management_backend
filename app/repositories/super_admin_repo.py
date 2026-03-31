
from app.core.security import get_hashed_password

class SuperAdminRepo():
    def __init__(self, db):
        self.db = db

    async def register_admin(self, user_data : dict):
        """ 
        This method registers user as admin
        """
        collection = self.db["user_details"]

        hashed_pass = get_hashed_password(user_data.password)

        user_id = await collection.insert_one(
            {
                "username": user_data.user_name,
                "email": user_data.email,
                "password": hashed_pass,
                "role" : "Admin",
                "verified": 0,
                "created_at": user_data.created_at,
            }
        )

        return {"message": f"User registered with id {user_id}"}