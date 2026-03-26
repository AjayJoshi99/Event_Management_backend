from app.dependencies.connection import get_db


async def store_notification_log_repo(details : dict):
    db = get_db()
    collection = db['notification']
    print("Storing data")
    await collection.insert_one(
        details
    )
