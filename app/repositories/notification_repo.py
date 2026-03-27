from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

async def store_notification_log_repo(details):
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    print("storing data")
    db = client["development-db"]
    collection = db["notification"]
    
    await collection.insert_one(details)

