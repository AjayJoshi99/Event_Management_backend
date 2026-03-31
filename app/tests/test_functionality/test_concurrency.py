import pytest
import asyncio
from fastapi import HTTPException
from bson import ObjectId
from datetime import date

from app.repositories.user_repo import UserRepository
from app.tests.test_repos.db_connection_for_test import db

@pytest.mark.asyncio
async def test_concurrent_booking_single_slot(db):

    repo = UserRepository(db)

    event_id = ObjectId()
    await db["events"].insert_one({
        "_id": event_id,
        "total_slots": 1,
        "available_slots": 1
    })

    user_ids = [ObjectId() for _ in range(5)]

    async def attempt_booking(user_id):
        try:
            await repo.create_event_repo(
                str(event_id),
                str(user_id),
                session=None  
            )
            return "success"
        except HTTPException:
            return "failed"

    results = await asyncio.gather(*[
        attempt_booking(user_id) for user_id in user_ids
    ])

    success_count = results.count("success")
    failure_count = results.count("failed")

    assert success_count == 1
    assert failure_count == 4

