from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

async def store_notification_log_repo(details):
    """
    This function is responsible for storing notification logs in the MongoDB database. It establishes a connection to the database using the AsyncIOMotorClient, accesses the "development-db" database and the "notification" collection, and inserts the provided details as a new document in the collection.
    
    :param details: The details of the notification log to be stored
    """
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    print("storing data")
    db = client["development-db"]
    collection = db["notification"]
    
    await collection.insert_one(details)

