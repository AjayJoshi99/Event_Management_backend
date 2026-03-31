import pytest
from bson import ObjectId
from datetime import datetime, timedelta
from fastapi import HTTPException

from app.repositories.user_repo import UserRepository
from app.tests.test_repos.db_connection_for_test import db


@pytest.mark.asyncio
async def test_check_event_available_true(db):
    repo = UserRepository(db)

    future_date = datetime.now() + timedelta(days=1)

    inserted = await db["events"].insert_one({
        "title": "Event1",
        "date": future_date
    })

    result = await repo.check_event_availablity(str(inserted.inserted_id))

    assert result is True


@pytest.mark.asyncio
async def test_check_event_available_false(db):
    repo = UserRepository(db)

    past_date = datetime.now() - timedelta(days=1)

    inserted = await db["events"].insert_one({
        "title": "Event1",
        "date": past_date
    })

    result = await repo.check_event_availablity(str(inserted.inserted_id))

    assert result is False


@pytest.mark.asyncio
async def test_check_event_not_found(db):
    repo = UserRepository(db)

    with pytest.raises(HTTPException):
        await repo.check_event_availablity(str(ObjectId()))


@pytest.mark.asyncio
async def test_create_event_repo_success(db):
    repo = UserRepository(db)

    user_id = ObjectId()

    event = {
        "title": "Event1",
        "date": datetime.now() + timedelta(days=1),
        "total_slots": 10,
        "available_slots": 10
    }

    inserted_event = await db["events"].insert_one(event)

    async with await db.client.start_session() as session:
        async with session.start_transaction():

            result = await repo.create_event_repo(
                str(inserted_event.inserted_id),
                str(user_id),
                session
            )

    assert result["message"] == "Booking successful"

    booking = await db["bookings"].find_one({"user_id": user_id})
    assert booking is not None


@pytest.mark.asyncio
async def test_create_event_no_slots(db):
    repo = UserRepository(db)

    user_id = ObjectId()

    event = {
        "title": "Event1",
        "date": datetime.now() + timedelta(days=1),
        "total_slots": 0,
        "available_slots": 0
    }

    inserted_event = await db["events"].insert_one(event)

    async with await db.client.start_session() as session:
        async with session.start_transaction():

            with pytest.raises(HTTPException):
                await repo.create_event_repo(
                    str(inserted_event.inserted_id),
                    str(user_id),
                    session
                )


@pytest.mark.asyncio
async def test_get_all_events_repo(db):
    repo = UserRepository(db)

    await db["events"].insert_many([
        {
            "title": "Event1",
            "date": datetime.now() + timedelta(days=1),
            "location": "Ahmedabad"
        },
        {
            "title": "Event2",
            "date": datetime.now() + timedelta(days=2),
            "location": "Surat"
        }
    ])

    result = await repo.get_all_events_repo()

    assert len(result["Current_Active_events"]) == 2


@pytest.mark.asyncio
async def test_get_event_by_id_success(db):
    repo = UserRepository(db)

    event = {
        "title": "Event1",
        "location": "Ahmedabad",
        "date": datetime.now()
    }

    inserted = await db["events"].insert_one(event)

    result = await repo.get_event_by_id_repo(str(inserted.inserted_id))

    assert result["Title"] == "Event1"


@pytest.mark.asyncio
async def test_get_event_by_id_not_found(db):
    repo = UserRepository(db)

    with pytest.raises(HTTPException):
        await repo.get_event_by_id_repo(str(ObjectId()))


@pytest.mark.asyncio
async def test_get_all_booked_events_repo(db):
    repo = UserRepository(db)

    user_id = ObjectId()

    event = {
        "title": "Event1",
        "location": "Ahmedabad",
        "date": datetime.now()
    }

    inserted_event = await db["events"].insert_one(event)

    await db["bookings"].insert_one({
        "user_id": user_id,
        "event_id": inserted_event.inserted_id,
        "status": "success"
    })

    result = await repo.get_all_booked_events_repo(str(user_id))

    assert len(result["Event_details"]) == 1
    assert result["Event_details"][0]["event_details"] == "Event1"