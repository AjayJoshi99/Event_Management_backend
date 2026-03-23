from motor.motor_asyncio import AsyncIOMotorClient

from app.core.config import settings

client = AsyncIOMotorClient(settings.MONGODB_URL)

database = client['development-db']

def get_db():
    print("Connection established")
    return database