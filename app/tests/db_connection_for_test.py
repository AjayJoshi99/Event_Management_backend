import pytest
from motor.motor_asyncio import AsyncIOMotorClient

from app.core.config import settings

TEST_DB = "test_db"
MONGO_URL = settings.MONGODB_URL


@pytest.fixture(autouse=True)
async def db():
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[TEST_DB]

    yield db

    await client.drop_database(TEST_DB)